#define RUST_CONST 100
#define RUST_STR "generator test"

typedef int status_t;

enum Mode {
    ModeOff = 0,
    ModeOn = 1
};

struct Point {
    int x;
    int y;
};

void move_point(struct Point* p, int dx, int dy);
status_t get_status(void);
