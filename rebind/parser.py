import clang.cindex
from typing import List, Dict, Optional, Any, Set
from .ir import IRDatabase, Type, Argument, Function, Struct, Enum, EnumMember, Constant, Typedef
from .config import Config, Rule
import re
import os

class Parser:
    """Uses libclang to parse C/C++ headers and build an IRDatabase."""
    
    def __init__(self, config: Config):
        self.config = config
        self.db = IRDatabase()
        self.seen_types: Set[str] = set()
        self.loc_to_name: Dict[str, str] = {} # Mapping for anonymous types based on location
        self.constants_to_eval: List[tuple[str, clang.cindex.Cursor]] = []
        
        # Dependency resolution state
        self.all_definitions: Dict[str, clang.cindex.Cursor] = {}
        self.referenced_types: Set[str] = set()
        self.resolved_types: Set[str] = set()
        
        # Find and set libclang path if not already set
        if not clang.cindex.Config.library_path:
            potential_paths = ["/usr/lib", "/usr/lib/llvm-18/lib", "/usr/lib/llvm-14/lib", "/usr/local/lib"]
            for path in potential_paths:
                if os.path.exists(os.path.join(path, "libclang.so")):
                    clang.cindex.Config.set_library_path(path)
                    break
        self.index = clang.cindex.Index.create()

    def parse(self, headers: List[str], cflags: List[str]):
        """Parses the provided headers and builds the IR."""
        for header in headers:
            tu = self.index.parse(header, args=cflags, options=clang.cindex.TranslationUnit.PARSE_DETAILED_PROCESSING_RECORD)
            self._traverse(tu.cursor)
            
        # After initial traversal, evaluate collected macros and constants
        self._evaluate_constants(headers, cflags)

        # After initial traversal, perform dependency analysis for included items
        self._resolve_dependencies()

    def _traverse(self, cursor: clang.cindex.Cursor):
        """Walks the AST and extracts relevant items."""
        for child in cursor.get_children():
            # Fully qualified name (for C++ support)
            fq_name = self._get_fq_name(child)

            # Index all definitions for dependency resolution
            if child.is_definition() and fq_name:
                self.all_definitions[fq_name] = child
            elif child.kind == clang.cindex.CursorKind.TYPEDEF_DECL and fq_name:
                self.all_definitions[fq_name] = child

            # Filter by location (only parse the input headers, not system headers, unless viral)
            if not child.location.file or not child.location.file.name:
                continue

            kind = child.kind
            
            if kind == clang.cindex.CursorKind.FUNCTION_DECL:
                if fq_name: self._handle_function(child, fq_name)
            elif kind in (clang.cindex.CursorKind.STRUCT_DECL, clang.cindex.CursorKind.UNION_DECL):
                if fq_name: self._handle_struct(child, fq_name)
            elif kind == clang.cindex.CursorKind.ENUM_DECL:
                if fq_name: self._handle_enum(child, fq_name)
            elif kind == clang.cindex.CursorKind.TYPEDEF_DECL:
                if fq_name: self._handle_typedef(child, fq_name)
            elif kind == clang.cindex.CursorKind.VAR_DECL:
                if fq_name: self._handle_constant(child, fq_name)
            elif kind == clang.cindex.CursorKind.MACRO_DEFINITION:
                if fq_name: self._handle_macro(child, fq_name)

            # Recurse for namespaces or nested types that Clang might expose
            if kind == clang.cindex.CursorKind.NAMESPACE:
                self._traverse(child)

    def _get_fq_name(self, cursor: clang.cindex.Cursor) -> str:
        """Constructs the fully qualified name (e.g., ns::ClassName)."""
        # If it has no spelling, it's anonymous
        if not cursor.spelling:
            return ""
            
        parts = []
        curr = cursor
        while curr and curr.kind != clang.cindex.CursorKind.TRANSLATION_UNIT:
            if curr.spelling:
                # Clang sometimes provides (unnamed at ...) as spelling for anonymous types
                if "(unnamed at " in curr.spelling:
                    return ""
                parts.insert(0, curr.spelling)
            curr = curr.semantic_parent
        return "::".join(parts)

    def _get_loc_key(self, cursor: clang.cindex.Cursor) -> str:
        """Constructs a stable location-based key for anonymous types."""
        if not cursor.location.file:
            return ""
        # Use basename to be stable across different build environments
        return f"{os.path.basename(cursor.location.file.name)}:{cursor.location.line}:{cursor.location.column}"

    def _get_rule(self, category: str, name: str) -> Optional[Rule]:
        """Returns the first matching rule for a symbol name."""
        cat_rules = getattr(self.config, category, None)
        if cat_rules:
            for rule in cat_rules.rules:
                if re.fullmatch(rule.name, name):
                    return rule
        
        # Fall back to global rules
        for rule in self.config.global_rules:
            if re.fullmatch(rule.name, name):
                return rule

        return None

    def _is_allowed(self, category: str, name: str) -> bool:
        """Checks the Config's category-specific rules for allow/deny."""
        rule = self._get_rule(category, name)
        if rule:
            return rule.action == "allow"
        return False # Default: Deny

    def _handle_function(self, cursor: clang.cindex.Cursor, fq_name: str):
        if not self._is_allowed("functions", fq_name):
            return
        
        ret_type = self._convert_type(cursor.result_type)
        args = []
        for arg_cursor in cursor.get_arguments():
            args.append(Argument(
                name=arg_cursor.spelling,
                type=self._convert_type(arg_cursor.type)
            ))
            
        self.db.functions[fq_name] = Function(
            name=fq_name,
            return_type=ret_type,
            arguments=args
        )

    def _handle_struct(self, cursor: clang.cindex.Cursor, fq_name: str, force_allow: bool = False):
        # Register the name for this cursor's location
        loc = self._get_loc_key(cursor)
        if loc:
            self.loc_to_name[loc] = fq_name
            
        if not force_allow and not self._is_allowed("structs", fq_name) and not self._is_allowed("unions", fq_name):
            return
            
        # Only process definitions, not just declarations
        if not cursor.is_definition():
            return

        members = []
        member_idx = 0
        for child in cursor.get_children():
            if child.kind == clang.cindex.CursorKind.FIELD_DECL:
                decl = child.type.get_declaration()
                
                # If it's an anonymous record, handle it
                child_fq_name = self._get_fq_name(decl)
                if not child_fq_name and decl.kind in (clang.cindex.CursorKind.STRUCT_DECL, clang.cindex.CursorKind.UNION_DECL):
                    inner_name = f"{fq_name}_{member_idx}_inner"
                    self._handle_struct(decl, inner_name, force_allow=True)
                
                members.append(Argument(
                    name=child.spelling,
                    type=self._convert_type(child.type),
                    bit_width=child.get_bitfield_width() if child.is_bitfield() else None
                ))
                member_idx += 1
            elif child.kind in (clang.cindex.CursorKind.STRUCT_DECL, clang.cindex.CursorKind.UNION_DECL):
                # Handle nested types that are NOT fields
                child_fq_name = self._get_fq_name(child)
                if not child_fq_name:
                    inner_name = f"{fq_name}_{member_idx}_inner"
                    self._handle_struct(child, inner_name, force_allow=True)
                    member_idx += 1
                else:
                    self._handle_struct(child, child_fq_name)

        self.db.structs[fq_name] = Struct(
            name=fq_name,
            members=members,
            is_union=(cursor.kind == clang.cindex.CursorKind.UNION_DECL),
            size_bytes=cursor.type.get_size(),
            alignment=cursor.type.get_align()
        )

    def _handle_enum(self, cursor: clang.cindex.Cursor, fq_name: str, force_allow: bool = False):
        if not force_allow and not self._is_allowed("enums", fq_name):
            return
            
        if not cursor.is_definition():
            return

        enum_rule = self._get_rule("enums", fq_name)
        members = []
        for member in cursor.get_children():
            if member.kind == clang.cindex.CursorKind.ENUM_CONSTANT_DECL:
                m_base = enum_rule.preferred_base if enum_rule else None
                if enum_rule:
                    for m_rule in enum_rule.member_rules:
                        if re.fullmatch(m_rule.name, member.spelling):
                            if m_rule.preferred_base is not None:
                                m_base = m_rule.preferred_base
                            break
                
                # Try to detect the base from source if not already specified in config
                if m_base is None:
                    try:
                        tokens = list(member.get_tokens())
                        found_eq = False
                        for tok in tokens:
                            if tok.spelling == "=":
                                found_eq = True
                                continue
                            if found_eq:
                                s = tok.spelling.lower()
                                if s.startswith("0x"):
                                    m_base = 16
                                    break
                                elif s.startswith("0") and len(s) > 1 and all(c in "01234567" for c in s[1:]):
                                    m_base = 8
                                    break
                    except:
                        pass

                members.append(EnumMember(
                    name=member.spelling,
                    value=member.enum_value,
                    preferred_base=m_base
                ))
                
        self.db.enums[fq_name] = Enum(
            name=fq_name,
            underlying_type=self._convert_type(cursor.enum_type),
            members=members
        )

    def _handle_typedef(self, cursor: clang.cindex.Cursor, fq_name: str, force_allow: bool = False):
        if not force_allow and not self._is_allowed("typedefs", fq_name):
            return
            
        self.db.typedefs[fq_name] = Typedef(
            name=fq_name,
            underlying_type=self._convert_type(cursor.underlying_typedef_type)
        )

    def _handle_constant(self, cursor: clang.cindex.Cursor, fq_name: str):
        if not self._is_allowed("constants", fq_name):
            return
            
        # Collect for later evaluation
        self.constants_to_eval.append((fq_name, cursor))

    def _handle_macro(self, cursor: clang.cindex.Cursor, fq_name: str):
        if not self._is_allowed("constants", fq_name):
            return
            
        # Collect for later evaluation
        self.constants_to_eval.append((fq_name, cursor))

    def _evaluate_constants(self, headers: List[str], cflags: List[str]):
        """Evaluates collected macros and constants using the preprocessor."""
        if not self.constants_to_eval:
            return

        import subprocess
        import tempfile

        # 1. Create a temporary C file to expand macros and get types
        with tempfile.NamedTemporaryFile(suffix=".c", mode="w", delete=False) as f:
            temp_c = f.name
            for h in headers:
                f.write(f'#include "{os.path.abspath(h)}"\n')
            
            f.write("\n// Integer evaluation via individual enums\n")
            for name, cursor in self.constants_to_eval:
                f.write(f"enum _rebind_eval_enum_{name} {{ _REBIND_INT_{name} = ({name}) }};\n")

            f.write("// Type and Value evaluation via __auto_type and marker lines\n")
            for name, cursor in self.constants_to_eval:
                f.write(f"__auto_type _REBIND_VAL_{name} = ({name});\n")
            
            f.write("\n__REBIND_EVAL_START\n")
            for name, cursor in self.constants_to_eval:
                f.write(f"__REBIND_MARKER_{name}: ({name})\n")
            f.write("__REBIND_EVAL_END\n")

        try:
            # 2. Parse the temp file with libclang to get types and integer values
            tu = self.index.parse(temp_c, args=cflags)
            int_vals = {}
            types = {}
            for child in tu.cursor.get_children():
                if child.kind == clang.cindex.CursorKind.ENUM_DECL:
                    for member in child.get_children():
                        if member.spelling.startswith("_REBIND_INT_"):
                            name = member.spelling[len("_REBIND_INT_"):]
                            try:
                                # We'll trust this only if it matches an integer type later
                                int_vals[name] = member.enum_value
                            except:
                                pass
                elif child.kind == clang.cindex.CursorKind.VAR_DECL:
                    if child.spelling.startswith("_REBIND_VAL_"):
                        name = child.spelling[len("_REBIND_VAL_"):]
                        # Resolve __auto_type to its canonical type
                        ctype = child.type.get_canonical()
                        types[name] = (self._convert_type(ctype), ctype.kind)

            # 3. Use clang -E to get expanded strings for non-integers
            cmd = ["clang", "-E"] + cflags + [temp_c]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
            expanded = proc.stdout
            
            # Extract values between START and END
            marker_pattern = re.compile(r"__REBIND_MARKER_(.*?):\s*(.*)")
            capture = False
            expanded_vals = {}
            for line in expanded.splitlines():
                if "__REBIND_EVAL_START" in line:
                    capture = True
                    continue
                if "__REBIND_EVAL_END" in line:
                    capture = False
                    continue
                if capture:
                    match = marker_pattern.search(line)
                    if match:
                        name = match.group(1)
                        val_str = match.group(2).strip()
                        # If it's wrapped in extra parens from our temp file, unwrap them
                        if val_str.startswith("(") and val_str.endswith(")"):
                            val_str = val_str[1:-1].strip()
                        expanded_vals[name] = val_str

            # 4. Consolidate results into the database
            for name, cursor in self.constants_to_eval:
                val = None
                preferred_base = None
                
                # Check config for preferred_base first
                const_rule = self._get_rule("constants", name)
                if const_rule:
                    preferred_base = const_rule.preferred_base

                ir_type, kind = types.get(name, (self._convert_type(cursor.type) if cursor.kind == clang.cindex.CursorKind.VAR_DECL else Type(name="int"), None))
                
                # If it's an integer type, trust the enum value
                is_integer = False
                if kind is not None:
                    is_integer = kind in (
                        clang.cindex.TypeKind.BOOL,
                        clang.cindex.TypeKind.CHAR_U,
                        clang.cindex.TypeKind.UCHAR,
                        clang.cindex.TypeKind.CHAR_S,
                        clang.cindex.TypeKind.SCHAR,
                        clang.cindex.TypeKind.SHORT,
                        clang.cindex.TypeKind.USHORT,
                        clang.cindex.TypeKind.INT,
                        clang.cindex.TypeKind.UINT,
                        clang.cindex.TypeKind.LONG,
                        clang.cindex.TypeKind.ULONG,
                        clang.cindex.TypeKind.LONGLONG,
                        clang.cindex.TypeKind.ULONGLONG,
                        clang.cindex.TypeKind.ENUM,
                    )

                if is_integer and name in int_vals:
                    val = int_vals[name]
                
                if name in expanded_vals:
                    val_str = expanded_vals[name]
                    # Try to detect the base (for macros) if not already specified in config
                    if is_integer and preferred_base is None:
                        if val_str.lower().startswith("0x"):
                            preferred_base = 16
                        elif val_str.startswith("0") and len(val_str) > 1 and all(c in "01234567" for c in val_str[1:]):
                            preferred_base = 8

                    # Try to parse as string literal
                    if val_str.startswith('"') and val_str.endswith('"'):
                        try:
                            val = bytes(val_str[1:-1], "utf-8").decode("unicode_escape")
                        except:
                            val = val_str[1:-1]
                    # Try to parse as float or expression if we don't already have an int val
                    elif val is None:
                        try:
                            # Strip common C numeric suffixes, but only if they are not hex digits.
                            s = val_str
                            if not s.startswith("0x") and not s.startswith("0X"):
                                s = re.sub(r'[fFlLuU]+$', '', s)
                            else:
                                s = re.sub(r'[uUlL]+$', '', s)
                                
                            # Handle simple arithmetic if possible, but safely
                            if re.fullmatch(r"[0-9.eE+\-*/%() \txXA-Fa-f<>|&^~]+", s):
                                # If it looks like an integer (no . or e), use int() to preserve precision
                                if "." not in s and "e" not in s.lower() and "0x" in s.lower():
                                    val = int(s, 16)
                                elif "." not in s and "e" not in s.lower():
                                    try:
                                        val = int(eval(s, {"__builtins__": None}, {}))
                                    except:
                                        val = float(eval(s, {"__builtins__": None}, {}))
                                else:
                                    val = float(eval(s, {"__builtins__": None}, {}))
                        except:
                            val = val_str # Fallback to raw string if evaluation fails
                
                self.db.constants[name] = Constant(
                    name=name,
                    value=val,
                    type=ir_type,
                    preferred_base=preferred_base
                )

        finally:
            if os.path.exists(temp_c):
                os.remove(temp_c)

    def _convert_type(self, clang_type: clang.cindex.Type) -> Type:
        """Converts a Clang Type to our IR Type."""
        decl = clang_type.get_declaration()
        loc = self._get_loc_key(decl)
        
        # Check if we have a generated name for this type (e.g. anonymous)
        if loc and loc in self.loc_to_name:
            base_name = self.loc_to_name[loc]
        else:
            base_name = self._get_fq_name(decl) or decl.spelling or clang_type.spelling
            
        # Record this type as referenced for dependency resolution
        if base_name and not clang_type.kind in (
            clang.cindex.TypeKind.VOID,
            clang.cindex.TypeKind.BOOL,
            clang.cindex.TypeKind.CHAR_U,
            clang.cindex.TypeKind.UCHAR,
            clang.cindex.TypeKind.CHAR_S,
            clang.cindex.TypeKind.SCHAR,
            clang.cindex.TypeKind.SHORT,
            clang.cindex.TypeKind.USHORT,
            clang.cindex.TypeKind.INT,
            clang.cindex.TypeKind.UINT,
            clang.cindex.TypeKind.LONG,
            clang.cindex.TypeKind.ULONG,
            clang.cindex.TypeKind.LONGLONG,
            clang.cindex.TypeKind.ULONGLONG,
            clang.cindex.TypeKind.FLOAT,
            clang.cindex.TypeKind.DOUBLE,
            clang.cindex.TypeKind.LONGDOUBLE,
        ):
            # Check if it's in the typemap before marking it for viral inclusion
            if not self.config.typemap or not base_name in self.config.typemap:
                self.referenced_types.add(base_name)

        # Clean up qualifiers from base_name since we track them via flags
        # (Clang spelling often includes 'const' or 'volatile' for primitive types)
        base_name = base_name.replace("const ", "").replace(" volatile", "").replace("volatile ", "").strip()
        base_name = base_name.replace("struct ", "").replace("union ", "").strip()
        
        # Handle pointers, arrays, const, volatile
        res = Type(
            name=base_name,
            is_const=clang_type.is_const_qualified(),
            is_volatile=clang_type.is_volatile_qualified(),
            is_pointer=(clang_type.kind == clang.cindex.TypeKind.POINTER),
            array_size=clang_type.get_array_size() if clang_type.kind in (clang.cindex.TypeKind.CONSTANTARRAY, clang.cindex.TypeKind.INCOMPLETEARRAY) else None
        )
        
        if res.is_pointer:
            res.inner_type = self._convert_type(clang_type.get_pointee())
        elif res.array_size is not None:
            res.inner_type = self._convert_type(clang_type.get_array_element_type())
            
        return res

    def _resolve_dependencies(self):
        """Walks the included items and pulls in any required types."""
        while True:
            # Types we have referenced but not yet put in the DB
            to_resolve = self.referenced_types - self.resolved_types
            if not to_resolve:
                break
                
            new_resolved = set()
            for name in to_resolve:
                if name in self.all_definitions:
                    cursor = self.all_definitions[name]
                    if cursor.kind in (clang.cindex.CursorKind.STRUCT_DECL, clang.cindex.CursorKind.UNION_DECL):
                        self._handle_struct(cursor, name, force_allow=True)
                    elif cursor.kind == clang.cindex.CursorKind.ENUM_DECL:
                        self._handle_enum(cursor, name, force_allow=True)
                    elif cursor.kind == clang.cindex.CursorKind.TYPEDEF_DECL:
                        self._handle_typedef(cursor, name, force_allow=True)
                new_resolved.add(name)
            
            self.resolved_types.update(new_resolved)
