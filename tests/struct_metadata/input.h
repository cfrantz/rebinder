struct Padded {
    char a;
    int b;
};

struct Aligned {
    double x;
    char y;
};

struct Bitfields {
    int a : 1;
    int b : 2;
    int c : 3;
};
