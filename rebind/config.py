from dataclasses import dataclass, field
from typing import List, Dict, Optional
import yaml
import json5

@dataclass
class Rule:
    """A single transformation and filtering rule."""
    name: str           # Anchored regex for the item or member name
    action: str = "allow" # "allow" or "deny"
    rename: Optional[str] = None
    type_override: Optional[str] = None
    
    # For structs/functions, allow overriding members/arguments
    member_rules: List['Rule'] = field(default_factory=list)

@dataclass
class CategoryRules:
    """Collection of rules for a specific category (e.g., functions)."""
    rules: List[Rule] = field(default_factory=list)

@dataclass
class RustConfig:
    """Configuration specific to the Rust generator."""
    crate_attributes: List[str] = field(default_factory=list)
    default_derives: List[str] = field(default_factory=list)
    trait_groups: Dict[str, List[str]] = field(default_factory=dict) # TraitName -> [regexes]
    open_enums: List[str] = field(default_factory=list) # List of regexes

@dataclass
class Config:
    """The root configuration object."""
    # Global settings
    typemap: Dict[str, str] = field(default_factory=dict)
    
    # Global transformation rules (applied if no specific item rule matches)
    global_rules: List[Rule] = field(default_factory=list)
    
    # Category-specific rules (filtering + transformations)
    functions: CategoryRules = field(default_factory=CategoryRules)
    structs: CategoryRules = field(default_factory=CategoryRules)
    unions: CategoryRules = field(default_factory=CategoryRules)
    enums: CategoryRules = field(default_factory=CategoryRules)
    constants: CategoryRules = field(default_factory=CategoryRules)
    typedefs: CategoryRules = field(default_factory=CategoryRules)
    
    # Generator-specific settings
    rust: RustConfig = field(default_factory=RustConfig)

    @classmethod
    def from_yaml(cls, path: str) -> 'Config':
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
            return cls._from_dict(data)

    @classmethod
    def from_json5(cls, path: str) -> 'Config':
        with open(path, 'r') as f:
            data = json5.load(f)
            return cls._from_dict(data)

    @classmethod
    def _from_dict(cls, data: dict) -> 'Config':
        # Simple recursive dict-to-dataclass conversion
        def _convert(cls_type, d):
            # Support string shorthand for Rule objects
            if cls_type is Rule and isinstance(d, str):
                return Rule(name=d)
                
            if not isinstance(d, dict):
                return d
            fields = {f.name: f.type for f in cls_type.__dataclass_fields__.values()}
            kwargs = {}
            for k, v in d.items():
                if k in fields:
                    field_type = fields[k]
                    # Handle Optional and List nested types (simplified)
                    if hasattr(field_type, '__origin__'):
                        if field_type.__origin__ is list:
                            inner_cls = field_type.__args__[0]
                            kwargs[k] = [_convert(inner_cls, item) for item in v]
                        elif field_type.__origin__ is dict:
                            kwargs[k] = v
                        else: # Optional
                            inner_cls = field_type.__args__[0]
                            kwargs[k] = _convert(inner_cls, v)
                    elif isinstance(field_type, type) and is_dataclass(field_type):
                        kwargs[k] = _convert(field_type, v)
                    else:
                        kwargs[k] = v
            return cls_type(**kwargs)

        from dataclasses import is_dataclass
        return _convert(cls, data)
