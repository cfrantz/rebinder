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
            
        # After initial traversal, perform dependency analysis for included items
        self._resolve_dependencies()

    def _traverse(self, cursor: clang.cindex.Cursor):
        """Walks the AST and extracts relevant items."""
        for child in cursor.get_children():
            # Filter by location (only parse the input headers, not system headers, unless viral)
            if not child.location.file or not child.location.file.name:
                continue

            kind = child.kind
            
            # Fully qualified name (for C++ support)
            fq_name = self._get_fq_name(child)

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

    def _is_allowed(self, category: str, name: str) -> bool:
        """Checks the Config's category-specific rules for allow/deny."""
        cat_rules = getattr(self.config, category, None)
        if not cat_rules:
            return False
            
        for rule in cat_rules.rules:
            if re.fullmatch(rule.name, name):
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

    def _handle_enum(self, cursor: clang.cindex.Cursor, fq_name: str):
        if not self._is_allowed("enums", fq_name):
            return
            
        if not cursor.is_definition():
            return

        members = []
        for member in cursor.get_children():
            if member.kind == clang.cindex.CursorKind.ENUM_CONSTANT_DECL:
                members.append(EnumMember(
                    name=member.spelling,
                    value=member.enum_value
                ))
                
        self.db.enums[fq_name] = Enum(
            name=fq_name,
            underlying_type=self._convert_type(cursor.enum_type),
            members=members
        )

    def _handle_typedef(self, cursor: clang.cindex.Cursor, fq_name: str):
        if not self._is_allowed("typedefs", fq_name):
            return
            
        self.db.typedefs[fq_name] = Typedef(
            name=fq_name,
            underlying_type=self._convert_type(cursor.underlying_typedef_type)
        )

    def _handle_constant(self, cursor: clang.cindex.Cursor, fq_name: str):
        if not self._is_allowed("constants", fq_name):
            return
            
        # For VAR_DECL, we check for 'const' and evaluate the initializer if possible
        self.db.constants[fq_name] = Constant(
            name=fq_name,
            value=None, # Evaluation logic needed
            type=self._convert_type(cursor.type)
        )

    def _handle_macro(self, cursor: clang.cindex.Cursor, fq_name: str):
        if not self._is_allowed("constants", fq_name):
            return
            
        # Macro evaluation logic needed as per SPEC
        pass

    def _convert_type(self, clang_type: clang.cindex.Type) -> Type:
        """Converts a Clang Type to our IR Type."""
        decl = clang_type.get_declaration()
        loc = self._get_loc_key(decl)
        
        # Check if we have a generated name for this type (e.g. anonymous)
        if loc and loc in self.loc_to_name:
            base_name = self.loc_to_name[loc]
        else:
            base_name = self._get_fq_name(decl) or decl.spelling or clang_type.spelling
            
        # Clean up qualifiers from base_name since we track them via flags
        # (Clang spelling often includes 'const' or 'volatile' for primitive types)
        base_name = base_name.replace("const ", "").replace(" volatile", "").replace("volatile ", "").strip()
        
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
        # TODO: Implement viral dependency inclusion logic
        pass
