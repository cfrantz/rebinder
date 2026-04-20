import sys
from typing import Optional, List, Set, Any
from ..ir import IRDatabase, Function, Struct, Enum, Constant, Typedef
from ..config import Config
from ..mapper import Mapper

class Generator:
    """Base class for all language-specific generators."""

    def __init__(self, db: IRDatabase, config: Config, mapper: Optional[Mapper] = None):
        self.db = db
        self.config = config
        self.mapper = mapper or Mapper(config, db)
        self.output = []
        self.indent_level = 0
        self.seen_items: Set[str] = set()

    # --- Emitter Utilities ---

    def emit(self, line: str = ""):
        """Emits a single line of code with current indentation."""
        if not line:
            self.output.append("")
        else:
            self.output.append("    " * self.indent_level + line)

    def indent(self):
        """Increases indentation level."""
        self.indent_level += 1

    def dedent(self):
        """Decreases indentation level."""
        self.indent_level = max(0, self.indent_level - 1)

    class Block:
        """Helper for scoped indentation (with statement)."""
        def __init__(self, gen: 'Generator', open_str: str, close_str: str):
            self.gen = gen
            self.open_str = open_str
            self.close_str = close_str

        def __enter__(self):
            self.gen.emit(self.open_str)
            self.gen.indent()
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            self.gen.dedent()
            self.gen.emit(self.close_str)

    def block(self, open_str: str, close_str: str) -> Block:
        """Returns a context manager for a code block."""
        return self.Block(self, open_str, close_str)

    # --- Generation Entry Point ---

    def generate(self) -> str:
        """Main entry point for code generation."""
        self.output = []
        self.seen_items = set()

        self._generate_header()
        
        # Sort and emit items to ensure stability
        for name in sorted(self.db.constants.keys()):
            self._dispatch("constant", name, self.db.constants[name])

        for name in sorted(self.db.typedefs.keys()):
            self._dispatch("typedef", name, self.db.typedefs[name])

        for name in sorted(self.db.enums.keys()):
            self._dispatch("enum", name, self.db.enums[name])

        for name in sorted(self.db.structs.keys()):
            self._dispatch("struct", name, self.db.structs[name])

        for name in sorted(self.db.functions.keys()):
            self._dispatch("function", name, self.db.functions[name])

        self._generate_footer()

        return "\n".join(self.output)

    def _generate_header(self):
        """Override to emit file-level headers/attributes."""
        pass

    def _generate_footer(self):
        """Override to emit file-level footers."""
        pass

    # --- Dynamic Dispatch Mechanism ---

    def _dispatch(self, category: str, raw_name: str, item: Any):
        """Dispatches to specific or category-level handlers."""
        if raw_name in self.seen_items:
            return
        self.seen_items.add(raw_name)

        # 1. Check for item-specific handler: handle_<raw_name>
        # C names might have characters invalid for Python methods, but we'll try
        safe_name = raw_name.replace("::", "_")
        item_handler = getattr(self, f"handle_{safe_name}", None)
        if item_handler and callable(item_handler):
            item_handler(item)
            return

        # 2. Check for category-level handler: handle_<category>
        cat_handler = getattr(self, f"handle_{category}", None)
        if cat_handler and callable(cat_handler):
            cat_handler(item)
        else:
            # Fallback for unimplemented categories
            self.emit(f"// TODO: Unhandled {category}: {raw_name}")

    # --- Default Handlers (to be overridden by subclasses) ---

    def handle_constant(self, item: Constant):
        pass

    def handle_typedef(self, item: Typedef):
        pass

    def handle_enum(self, item: Enum):
        pass

    def handle_struct(self, item: Struct):
        pass

    def handle_function(self, item: Function):
        pass
