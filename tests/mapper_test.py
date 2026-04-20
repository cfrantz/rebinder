import unittest
from rebind.config import Config, Rule
from rebind.mapper import Mapper
from rebind.ir import Type

class MapperTest(unittest.TestCase):
    def test_name_mapping(self):
        config = Config._from_dict({
            "global_rules": [
                {"name": "foo_(.*)", "rename": r"bar_\1"}
            ],
            "functions": {
                "rules": [
                    {"name": "special_func", "rename": "VerySpecialFunc"}
                ]
            }
        })
        mapper = Mapper(config)
        
        self.assertEqual(mapper.map_name("foo_test"), "bar_test")
        self.assertEqual(mapper.map_name("special_func", category="functions"), "VerySpecialFunc")
        self.assertEqual(mapper.map_name("normal_func", category="functions"), "normal_func")

    def test_typemapping(self):
        config = Config._from_dict({
            "typemap": {
                "uint32_t": "u32",
                "size_t": "usize"
            }
        })
        mapper = Mapper(config)
        
        t_u32 = Type(name="uint32_t")
        self.assertEqual(mapper.map_type(t_u32), "u32")
        
        t_ptr = Type(name="uint32_t", is_pointer=True, inner_type=t_u32)
        # Recursive mapping
        self.assertEqual(mapper.map_type(t_ptr), "*u32")

    def test_member_overrides(self):
        config = Config._from_dict({
            "structs": {
                "rules": [
                    {
                        "name": "MyStruct",
                        "member_rules": [
                            {"name": "field_a", "rename": "a", "type_override": "String"}
                        ]
                    }
                ]
            }
        })
        mapper = Mapper(config)
        
        self.assertEqual(mapper.map_member_name("MyStruct", "field_a", "structs"), "a")
        self.assertEqual(mapper.map_member_name("MyStruct", "other", "structs"), "other")
        
        t_any = Type(name="int")
        self.assertEqual(mapper.map_type(t_any, parent_name="MyStruct", member_name="field_a", category="structs"), "String")

if __name__ == "__main__":
    unittest.main()
