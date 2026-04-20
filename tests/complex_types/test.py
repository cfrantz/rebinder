import unittest
from tests.rebind_test_base import RebindTestBase

class ComplexTypesTest(RebindTestBase):
    def test_complex(self):
        parser = self.run_test("complex_types")
        
        # const int * const ptr
        f = parser.db.functions["complex_ptr"]
        ptr_type = f.arguments[0].type
        self.assertTrue(ptr_type.is_pointer)
        self.assertTrue(ptr_type.is_const) # outer const
        self.assertTrue(ptr_type.inner_type.is_const) # inner const

        # int *ptrs[10]
        f = parser.db.functions["array_of_ptrs"]
        arr_type = f.arguments[0].type
        self.assertEqual(arr_type.array_size, 10)
        self.assertTrue(arr_type.inner_type.is_pointer)
        self.assertEqual(arr_type.inner_type.inner_type.name, "int")

        # int (*ptr)[5]
        f = parser.db.functions["pointer_to_array"]
        ptr_type = f.arguments[0].type
        self.assertTrue(ptr_type.is_pointer)
        self.assertEqual(ptr_type.inner_type.array_size, 5)

        # void *
        f = parser.db.functions["void_ptr"]
        self.assertEqual(f.arguments[0].type.inner_type.name, "void")
        
        # volatile int *
        f = parser.db.functions["volatile_ptr"]
        self.assertTrue(f.arguments[0].type.inner_type.is_volatile)
        
        # Snapshot
        self.assertIRSnapshot(parser, "complex_types")

if __name__ == "__main__":
    unittest.main()
