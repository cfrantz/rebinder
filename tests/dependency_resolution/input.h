typedef struct DependencyInner {
    int x;
} DependencyInner_t;

struct DependencyMid {
    DependencyInner_t inner;
    float y;
};

struct DependencyTop {
    struct DependencyMid mid;
    int* ptr;
};

void top_level_function(struct DependencyTop top);

struct Unreferenced {
    int unreachable;
};

typedef int MyInt;
void use_my_int(MyInt val);
