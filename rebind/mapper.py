import re
from typing import Optional, List, Dict
from .config import Config, Rule
from .ir import Type, Argument, Function, Struct, Enum, Constant, Typedef

class Mapper:
    """Handles late-binding transformation of raw C names and types into target language strings."""

    def __init__(self, config: Config):
        self.config = config

    def map_name(self, raw_name: str, category: Optional[str] = None) -> str:
        """Applies renaming rules to a raw symbol name."""
        # 1. Check category-specific rules
        if category:
            cat_rules = getattr(self.config, category, None)
            if cat_rules:
                for rule in cat_rules.rules:
                    if re.fullmatch(rule.name, raw_name):
                        if rule.rename:
                            return re.sub(rule.name, rule.rename, raw_name)
                        break # Found a match, but no rename specified

        # 2. Check global rules
        for rule in self.config.global_rules:
            if re.fullmatch(rule.name, raw_name):
                if rule.rename:
                    return re.sub(rule.name, rule.rename, raw_name)
                break

        # 3. Default: return raw name (with potential namespace cleanups)
        return raw_name.replace("::", "_")

    def map_member_name(self, parent_name: str, member_name: str, category: str) -> str:
        """Applies member-level renaming rules."""
        cat_rules = getattr(self.config, category, None)
        if cat_rules:
            for rule in cat_rules.rules:
                if re.fullmatch(rule.name, parent_name):
                    for member_rule in rule.member_rules:
                        if re.fullmatch(member_rule.name, member_name):
                            if member_rule.rename:
                                return re.sub(member_rule.name, member_rule.rename, member_name)
                            break
                    break
        
        # Fall back to global renaming rules if no member-level rule matched
        for rule in self.config.global_rules:
            if re.fullmatch(rule.name, member_name):
                if rule.rename:
                    return re.sub(rule.name, rule.rename, member_name)
                break

        return member_name

    def map_type(self, raw_type: Type, parent_name: Optional[str] = None, member_name: Optional[str] = None, category: Optional[str] = None) -> str:
        """Recursively maps a C type to a target language type string."""
        # 1. Check for member-level type overrides
        if parent_name and member_name and category:
            cat_rules = getattr(self.config, category, None)
            if cat_rules:
                for rule in cat_rules.rules:
                    if re.fullmatch(rule.name, parent_name):
                        for member_rule in rule.member_rules:
                            if re.fullmatch(member_rule.name, member_name):
                                if member_rule.type_override:
                                    return member_rule.type_override
                                break
                        break

        # 2. Recursive decoration (pointer/array)
        if raw_type.is_pointer:
            inner = self.map_type(raw_type.inner_type) if raw_type.inner_type else "void"
            return f"*{'const ' if raw_type.is_const else ''}{inner}"
        elif raw_type.array_size is not None:
            inner = self.map_type(raw_type.inner_type) if raw_type.inner_type else "void"
            return f"[{inner}; {raw_type.array_size}]"

        # 3. Base case: Check for item-level type overrides
        # This is for top-level typemapping (e.g. uint32_t -> u32)
        if raw_type.name in self.config.typemap:
            return self.config.typemap[raw_type.name]

        # 4. Final attempt: Map name then check typemap again
        base = self.map_name(raw_type.name)
        if base in self.config.typemap:
            return self.config.typemap[base]

        return base
