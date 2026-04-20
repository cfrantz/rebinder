struct Container {
    struct {
        int a;
    } nested;
    union {
        int x;
        float y;
    } un;
};
