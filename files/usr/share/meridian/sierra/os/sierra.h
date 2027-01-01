/* What an OS made with Sierra Code can use. */
#define W 800
#define H 600
#define BLACK 0x10131f
#define WHITE 0xffffff
#define GRAY 0x8b97b5
#define DARK 0x1b2440
#define BLUE 0x3b6cf5
#define SKY 0x6cb6ff
#define PINK 0xe84a9a
#define GREEN 0x2fc98e
#define ORANGE 0xff8a3a
#define YELLOW 0xffc23d
#define PURPLE 0x8a5cf5
#define RED 0xe5484d
#define LIGHT_BLUE 0xa8d0ff
#define LIGHT_GREEN 0xa9efc9
#define LIGHT_GRAY 0xd9e1f0
#define DARK_BLUE 0x1c2f73
#define DARK_GREEN 0x10694a
#define DARK_GRAY 0x3a4562
#define CYAN 0x35c9dd
#define BROWN 0x9a6238
#define GOLD 0xf2b63c
#define MAGENTA PINK
#define GREY GRAY
#define LIGHT WHITE
#define NULL ((void *)0)
#define true 1
#define false 0
#define KEY_ENTER 10
#define KEY_BACKSPACE 8
#define KEY_TAB 9
#define KEY_ESC 27
#define KEY_SPACE 32
#define KEY_UP 1001
#define KEY_DOWN 1002
#define KEY_LEFT 1003
#define KEY_RIGHT 1004
typedef unsigned char uint8_t; typedef unsigned short uint16_t; typedef unsigned int uint32_t; typedef int int32_t; typedef short int16_t; typedef signed char int8_t; typedef unsigned int size_t; typedef _Bool bool;
/* the screen: 0,0 is at the top left. A color is 0xRRGGBB or one of the names above */
void clear(int color);
void pixel(int x, int y, int color);
void rect(int x, int y, int w, int h, int color);
void box(int x, int y, int w, int h, int round, int color);
void circle(int x, int y, int r, int color);
void gradient(int top, int bottom);                     /* the whole screen from one color to the other */
void window(int x, int y, int w, int h, const char *title, int color);
void line(int x1, int y1, int x2, int y2, int color);
void text(int x, int y, const char *s, int color);      /* a letter is 10 wide and 20 high */
void big(int x, int y, const char *s, int color);       /* 20 wide and 40 high */
void center(int y, const char *s, int color);            /* in the middle from left to right */
void bigcenter(int y, const char *s, int color);
void textf(int x, int y, int color, const char *f, ...);
void bigf(int x, int y, int color, const char *f, ...);
void show(void);
/* lines of text that scroll, as in a terminal */
void print(const char *f, ...);
void printf(const char *f, ...);
void print_color(int color);
void paper(int color);
void input(char *s, int max);
/* keys and time */
int key(void);
int wait_key(void);
void sleep(int ms);
int ticks(void);
int hour(void); int minute(void); int second(void); int day(void); int month(void); int year(void);
int random(int n);
/* words */
int strlen(const char *s); int strcmp(const char *a, const char *b); int strncmp(const char *a, const char *b, int n); int starts(const char *s, const char *with);
char *strcpy(char *a, const char *b); char *strncpy(char *a, const char *b, int n); char *strcat(char *a, const char *b); char *strchr(const char *s, int c); char *strstr(const char *s, const char *w);
int atoi(const char *s); int abs(int n); int sprintf(char *to, const char *f, ...); int snprintf(char *to, int n, const char *f, ...);
void *memset(void *p, int v, unsigned n); void *memcpy(void *a, const void *b, unsigned n); void *memmove(void *a, const void *b, unsigned n);
void *malloc(unsigned n); void free(void *p);
/* box without the round corners, and window without a color, are fine too */
#define PICK(a, b, c, d, e, f, name, ...) name
#define box5(x, y, w, h, c) box(x, y, w, h, 12, c)
#define box(...) PICK(__VA_ARGS__, box, box5, box5, box5, box5, box5, 0)(__VA_ARGS__)
#define window5(x, y, w, h, t) window(x, y, w, h, t, BLUE)
#define window(...) PICK(__VA_ARGS__, window, window5, window5, window5, window5, window5, 0)(__VA_ARGS__)
