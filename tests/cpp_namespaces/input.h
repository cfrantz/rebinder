namespace outer {
    struct MyStruct {
        int val;
    };
    
    namespace inner {
        void nested_func(MyStruct s);
    }
}
