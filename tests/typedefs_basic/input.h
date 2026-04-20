typedef int my_int;
typedef unsigned int uint32;

struct Base {
    my_int value;
};

typedef struct Base BaseAlias;
typedef BaseAlias ChainedAlias;
