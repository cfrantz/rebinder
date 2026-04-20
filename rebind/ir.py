from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Any

@dataclass
class Type:
    """A recursive representation of a C type."""
    name: str                  # The base name of the type (e.g., 'int', 'MyStruct')
    is_const: bool = False
    is_volatile: bool = False
    is_pointer: bool = False
    is_reference: bool = False # For simple C++ support
    array_size: Optional[int] = None # For fixed-size arrays
    # For function pointers or complex nested types
    inner_type: Optional['Type'] = None 
    # For function pointers specifically
    arguments: Optional[List['Argument']] = None

@dataclass
class Argument:
    """A function argument or struct member."""
    name: str
    type: Type
    bit_width: Optional[int] = None # For struct bit-fields

@dataclass
class Function:
    """A parsed C function declaration."""
    name: str                  # Fully qualified name
    return_type: Type
    arguments: List[Argument]
    calling_convention: str = "cdecl"

@dataclass
class Struct:
    """A parsed C struct or union declaration."""
    name: str                  # Fully qualified name
    members: List[Argument]
    is_union: bool = False
    size_bytes: int = 0
    alignment: int = 0

@dataclass
class EnumMember:
    """A single member of an enum."""
    name: str
    value: int
    preferred_base: Optional[int] = None

@dataclass
class Enum:
    """A parsed C enum declaration."""
    name: str                  # Fully qualified name
    underlying_type: Type      # e.g., 'int' or 'unsigned int'
    members: List[EnumMember]

@dataclass
class Constant:
    """A parsed constant or evaluated macro."""
    name: str                  # Fully qualified name
    value: Any                 # Evaluated constant value
    type: Type
    preferred_base: Optional[int] = None # For integer representation (e.g. 16 for hex)

@dataclass
class Typedef:
    """A parsed typedef alias."""
    name: str                  # Fully qualified name
    underlying_type: Type

@dataclass
class IRDatabase:
    """The central database of all parsed and included items."""
    functions: Dict[str, Function] = field(default_factory=dict)
    structs: Dict[str, Struct] = field(default_factory=dict)
    enums: Dict[str, Enum] = field(default_factory=dict)
    constants: Dict[str, Constant] = field(default_factory=dict)
    typedefs: Dict[str, Typedef] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
