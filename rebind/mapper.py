import re
from typing import Optional, List, Dict, Any
from .config import Config, Rule
from .ir import Type, Argument, Function, Struct, Enum, Constant, Typedef

class Mapper:
    """Handles late-binding transformation of raw C names and types into target language strings."""

    def __init__(self, config: Config, db: Optional[Any] = None):
        self.config = config
        self.db = db

    def get_rule(self, raw_name: str, category: Optional[str] = None) -> Optional[Rule]:
        """Returns the first matching rule for a symbol name."""
        if category:
            cat_rules = getattr(self.config, category, None)
            if cat_rules:
                for rule in cat_rules.rules:
                    if re.fullmatch(rule.name, raw_name):
                        return rule
        
        # Fall back to global rules
        for rule in self.config.global_rules:
            if re.fullmatch(rule.name, raw_name):
                return rule

        return None

    def map_name(self, raw_name: str, category: Optional[str] = None) -> str:
        """Applies renaming rules to a raw symbol name."""
        # 1. Check category-specific rules
        if category:
            cat_rules = getattr(self.config, category, None)
            if cat_rules:
                for rule in cat_rules.rules:
                    if re.fullmatch(rule.name, raw_name):
                        if rule.rename:
                            return self._apply_rename(rule.name, rule.rename, raw_name)
                        break # Found a match, but no rename specified

        # 2. Check global rules
        for rule in self.config.global_rules:
            if re.fullmatch(rule.name, raw_name):
                if rule.rename:
                    return self._apply_rename(rule.name, rule.rename, raw_name)
                break

        # 3. Default: return raw name (with potential namespace cleanups)
        return raw_name.replace("::", "_")

    def map_member_name(self, parent_name: str, member_name: str, category: str) -> str:
        """Applies member-level renaming rules with placeholder support."""
        parent_mapped_name = self.map_name(parent_name, category)
        
        placeholders = {
            "parent_name": parent_name,
            "parent_mapped_name": parent_mapped_name,
        }

        cat_rules = getattr(self.config, category, None)
        if cat_rules:
            for rule in cat_rules.rules:
                if re.fullmatch(rule.name, parent_name):
                    for member_rule in rule.member_rules:
                        # Resolve placeholders in the pattern
                        pattern = member_rule.name.format(**placeholders)
                        if re.fullmatch(pattern, member_name):
                            if member_rule.rename:
                                # Resolve placeholders in the rename spec
                                rename_spec = member_rule.rename.format(**placeholders)
                                return self._apply_rename(pattern, rename_spec, member_name)
                            break
                    break
        
        # Fall back to global renaming rules
        for rule in self.config.global_rules:
            if re.fullmatch(rule.name, member_name):
                if rule.rename:
                    return self._apply_rename(rule.name, rule.rename, member_name)
                break

        return member_name

    def _apply_rename(self, pattern: str, rename_spec: str, raw_name: str) -> str:
        """Applies a renaming specification, potentially including naming style prefixes."""
        # Supported styles: PascalCase, camelCase, snake_case, SNAKE_CASE, StudlyCaps
        styles = ("PascalCase", "camelCase", "snake_case", "SNAKE_CASE", "StudlyCaps")
        style_regex = f"^({'|'.join(styles)}):(.*)$"
        
        style_match = re.match(style_regex, rename_spec)
        if style_match:
            style = style_match.group(1)
            substitution = style_match.group(2)
            # 1. Perform regex substitution
            name = re.sub(pattern, substitution, raw_name)
            # 2. Apply naming style transformation
            return self._transform_naming_style(name, style)
        else:
            return re.sub(pattern, rename_spec, raw_name)

    def _transform_naming_style(self, name: str, style: str) -> str:
        """Transforms a string into the requested naming style."""
        words = self._split_words(name)
        if not words:
            return ""

        if style == "snake_case":
            return "_".join(w.lower() for w in words)
        elif style == "SNAKE_CASE":
            return "_".join(w.upper() for w in words)
        elif style in ("PascalCase", "StudlyCaps"):
            return "".join(w.capitalize() for w in words)
        elif style == "camelCase":
            return words[0].lower() + "".join(w.capitalize() for w in words[1:])
        return name

    def _split_words(self, name: str) -> List[str]:
        """Splits a string into words based on common C/C++ and CamelCase conventions."""
        # Replace non-alphanumeric with spaces
        name = re.sub(r'[^a-zA-Z0-9]', ' ', name)
        # Insert spaces between lowercase and uppercase
        name = re.sub(r'([a-z0-9])([A-Z])', r'\1 \2', name)
        # Insert spaces before capital letters that are part of a word starting with capitals (e.g., UARTInit)
        name = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1 \2', name)
        return name.split()

    def map_type(self, raw_type: Type, parent_name: Optional[str] = None, member_name: Optional[str] = None, category: Optional[str] = None) -> str:
        """Recursively maps a C type to a target language type string."""
        # 1. Check for member-level type overrides
        rule = None
        if parent_name and member_name and category:
            cat_rules = getattr(self.config, category, None)
            if cat_rules:
                for r in cat_rules.rules:
                    if re.fullmatch(r.name, parent_name):
                        for member_rule in r.member_rules:
                            if re.fullmatch(member_rule.name, member_name):
                                if member_rule.type_override:
                                    return member_rule.type_override
                                rule = member_rule
                                break
                        break

        # 2. Recursive decoration (pointer/array)
        if raw_type.is_pointer:
            inner = self.map_type(raw_type.inner_type, parent_name, member_name, category) if raw_type.inner_type else "void"
            return f"*{'const ' if raw_type.is_const else ''}{inner}"
        elif raw_type.array_size is not None:
            inner = self.map_type(raw_type.inner_type, parent_name, member_name, category) if raw_type.inner_type else "void"
            return f"[{inner}; {raw_type.array_size}]"

        # 3. Handle unroll_typedefs
        unroll = self.config.unroll_typedefs
        if rule and rule.unroll_typedefs is not None:
            unroll = rule.unroll_typedefs
            
        if unroll and self.db and raw_type.name in self.db.typedefs:
            underlying = self.db.typedefs[raw_type.name].underlying_type
            return self.map_type(underlying, parent_name, member_name, category)

        # 4. Base case: Check for item-level type overrides
        # This is for top-level typemapping (e.g. uint32_t -> u32)
        if raw_type.name in self.config.typemap:
            return self.config.typemap[raw_type.name]

        # 5. Final attempt: Map name then check typemap again
        # Try different categories for the name mapping
        mapped_name = raw_type.name
        for cat in ("structs", "unions", "enums", "typedefs", None):
            m = self.map_name(raw_type.name, cat)
            if m != raw_type.name:
                mapped_name = m
                break
        
        if mapped_name in self.config.typemap:
            return self.config.typemap[mapped_name]

        return mapped_name.replace("::", "_")
