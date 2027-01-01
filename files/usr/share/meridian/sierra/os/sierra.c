/* The layer under an OS made with Sierra Code: screen, text, keys and time on the bare machine, without any other system below it. */
#include "sierra.h"
#undef box
#undef window
#include "font.h"
typedef __builtin_va_list va_list;
#define va_start __builtin_va_start
#define va_arg __builtin_va_arg
#define va_end __builtin_va_end
void main(void);
void load_idt(void *); void load_gdt(void *);
extern unsigned irq_table[48];
static unsigned back[W * H], *front;
static int pitch = W * 4, dirty, cx, cy, ink = WHITE, ground = BLACK, used;
static volatile int now_ms, qa, qb, queue[64], shift, caps, far_;
static unsigned seed;

static void outb(int p, int v) { __asm__ volatile("outb %%al, %%dx" : : "a"(v), "d"(p)); }
static void outw(int p, int v) { __asm__ volatile("outw %%ax, %%dx" : : "a"(v), "d"(p)); }
static void outl(int p, unsigned v) { __asm__ volatile("outl %%eax, %%dx" : : "a"(v), "d"(p)); }
static int inb(int p) { int v = 0; __asm__ volatile("inb %%dx, %%al" : "=a"(v) : "d"(p)); return v & 255; }
static unsigned inl(int p) { unsigned v; __asm__ volatile("inl %%dx, %%eax" : "=a"(v) : "d"(p)); return v; }
static void say(const char *s) { while (*s) outb(0xe9, *s++); }

int strlen(const char *s) { int n = 0; while (s[n]) n++; return n; }
int strcmp(const char *a, const char *b) { while (*a && *a == *b) a++, b++; return (unsigned char)*a - (unsigned char)*b; }
int strncmp(const char *a, const char *b, int n) { while (n > 0 && *a && *a == *b) a++, b++, n--; return n > 0 ? (unsigned char)*a - (unsigned char)*b : 0; }
int starts(const char *s, const char *w) { return !strncmp(s, w, strlen(w)); }
char *strcpy(char *a, const char *b) { char *r = a; while ((*a++ = *b++)); return r; }
char *strncpy(char *a, const char *b, int n) { int i = 0; for (; i < n && b[i]; i++) a[i] = b[i]; for (; i < n; i++) a[i] = 0; return a; }
char *strcat(char *a, const char *b) { strcpy(a + strlen(a), b); return a; }
char *strchr(const char *s, int c) { for (; *s; s++) if (*s == c) return (char *)s; return c ? NULL : (char *)s; }
char *strstr(const char *s, const char *w) { for (; *s; s++) if (starts(s, w)) return (char *)s; return *w ? NULL : (char *)s; }
int abs(int n) { return n < 0 ? -n : n; }
int atoi(const char *s) { int n = 0, m = 0; while (*s == ' ') s++; if (*s == '-') m = 1, s++; while (*s >= '0' && *s <= '9') n = n * 10 + *s++ - '0'; return m ? -n : n; }
void *memset(void *p, int v, unsigned n) { unsigned char *q = p; while (n--) *q++ = v; return p; }
void *memcpy(void *a, const void *b, unsigned n) { unsigned char *p = a; const unsigned char *q = b; while (n--) *p++ = *q++; return a; }
void *memmove(void *a, const void *b, unsigned n) { unsigned char *p = a; const unsigned char *q = b; if (p < q) while (n--) *p++ = *q++; else while (n--) p[n] = q[n]; return a; }
static char heap[8 << 20];
void *malloc(unsigned n) { void *p; n = (n + 15) & ~15; if (used + n > sizeof heap) return NULL; p = heap + used; used += n; return p; }
void free(void *p) { }

static int format(char *to, int max, const char *f, va_list v) {
  int n = 0;
#define PUT(c) do { if (n < max - 1) to[n] = (c); n++; } while (0)
  for (; *f; f++) {
    char num[40]; const char *s = num; int width = 0, zero = 0, left = 0, dot = -1, i = 40, len;
    if (*f != '%') { PUT(*f); continue; }
    f++;
    while (*f == '-' || *f == '0' || *f == '+') { if (*f == '-') left = 1; else if (*f == '0') zero = 1; f++; }
    while (*f >= '0' && *f <= '9') width = width * 10 + *f++ - '0';
    if (*f == '.') { f++; dot = 0; while (*f >= '0' && *f <= '9') dot = dot * 10 + *f++ - '0'; }
    while (*f == 'l' || *f == 'z' || *f == 'h') f++;
    if (!*f) break;
    if (*f == '%') { PUT('%'); continue; }
    if (*f == 'c') { num[0] = va_arg(v, int); num[1] = 0; }
    else if (*f == 's') { s = va_arg(v, const char *); if (!s) s = "(null)"; zero = 0; }
    else if (*f == 'f') {
      double d = va_arg(v, double); int k, p = dot < 0 ? 2 : dot > 6 ? 6 : dot, m = d < 0; unsigned a, b, ten = 1;
      if (m) d = -d;
      for (k = 0; k < p; k++) ten *= 10;
      a = (unsigned)(int)d; b = (unsigned)(int)((d - (int)a) * ten + .5); if (b >= ten) b -= ten, a++;
      num[--i] = 0;
      for (k = 0; k < p; k++) num[--i] = '0' + b % 10, b /= 10;
      if (p) num[--i] = '.';
      do num[--i] = '0' + a % 10; while (a /= 10);
      if (m) num[--i] = '-';
      s = num + i; dot = -1;
    } else {
      int x = va_arg(v, int); unsigned u = x, base = *f == 'x' || *f == 'X' || *f == 'p' ? 16 : 10; int m = (*f == 'd' || *f == 'i') && x < 0;
      if (m) u = -x;
      num[--i] = 0;
      do num[--i] = (*f == 'X' ? "0123456789ABCDEF" : "0123456789abcdef")[u % base]; while (u /= base);
      if (zero) while (39 - i < width - m && i > 1) num[--i] = '0';
      if (m) num[--i] = '-';
      s = num + i; dot = -1;
    }
    len = strlen(s); if (dot >= 0 && len > dot) len = dot;
    if (!left) for (i = len; i < width; i++) PUT(' ');
    for (i = 0; i < len; i++) PUT(s[i]);
    if (left) for (i = len; i < width; i++) PUT(' ');
  }
  if (max > 0) to[n < max ? n : max - 1] = 0;
  return n;
}
int sprintf(char *to, const char *f, ...) { int n; va_list v; va_start(v, f); n = format(to, 1 << 20, f, v); va_end(v); return n; }
int snprintf(char *to, int max, const char *f, ...) { int n; va_list v; va_start(v, f); n = format(to, max, f, v); va_end(v); return n; }

void rect(int x, int y, int w, int h, int c) {
  int i, j;
  if (x < 0) w += x, x = 0;
  if (y < 0) h += y, y = 0;
  if (x + w > W) w = W - x;
  if (y + h > H) h = H - y;
  for (j = 0; j < h; j++) { unsigned *p = back + (y + j) * W + x; for (i = 0; i < w; i++) p[i] = c; }
  dirty = 1;
}
void pixel(int x, int y, int c) { if (x >= 0 && y >= 0 && x < W && y < H) back[y * W + x] = c, dirty = 1; }
void clear(int c) { rect(0, 0, W, H, c); ground = c; cx = cy = 0; }
static void blend(int x, int y, int c, int a) {   /* a from 0 to 16 */
  unsigned o;
  if (x < 0 || y < 0 || x >= W || y >= H || a <= 0) return;
  o = back[y * W + x];
  back[y * W + x] = (((c & 0xff00ff) * a + (o & 0xff00ff) * (16 - a)) >> 4 & 0xff00ff) | (((c & 0xff00) * a + (o & 0xff00) * (16 - a)) >> 4 & 0xff00);
}
void gradient(int a, int b) {
  int x, y, k;
  for (y = 0; y < H; y++) for (x = 0; x < W; x++) {
    k = (y * 256 + ((x * 5 + y * 11 & 15) * 16)) / H;   /* a little mixed, so that no stripes show */
    if (k > 256) k = 256;
    back[y * W + x] = (((a >> 16 & 255) * (256 - k) + (b >> 16 & 255) * k) >> 8) << 16 | (((a >> 8 & 255) * (256 - k) + (b >> 8 & 255) * k) >> 8) << 8 | (((a & 255) * (256 - k) + (b & 255) * k) >> 8);
  }
  cx = cy = 0; dirty = 1;
}
static void corner(int x, int y, int r, int c, int left, int top, int w, int h) {   /* smooth edges: four by four points in every dot */
  int i, j, a, b, n, rr = r * r * 64;
  for (j = 0; j < h; j++) for (i = 0; i < w; i++) {
    n = 0;
    for (a = 1; a < 8; a += 2) for (b = 1; b < 8; b += 2) { int dx = (left + i - x) * 8 + a, dy = (top + j - y) * 8 + b; n += dx * dx + dy * dy <= rr; }
    blend(left + i, top + j, c, n);
  }
  dirty = 1;
}
void circle(int x, int y, int r, int c) { if (r > 0) corner(x, y, r, c, x - r, y - r, r * 2, r * 2); }
void box(int x, int y, int w, int h, int r, int c) {
  if (r > w / 2) r = w / 2;
  if (r > h / 2) r = h / 2;
  if (r <= 0) { rect(x, y, w, h, c); return; }
  rect(x, y + r, w, h - 2 * r, c); rect(x + r, y, w - 2 * r, r, c); rect(x + r, y + h - r, w - 2 * r, r, c);
  corner(x + r, y + r, r, c, x, y, r, r); corner(x + w - r, y + r, r, c, x + w - r, y, r, r);
  corner(x + r, y + h - r, r, c, x, y + h - r, r, r); corner(x + w - r, y + h - r, r, c, x + w - r, y + h - r, r, r);
}
void line(int x1, int y1, int x2, int y2, int c) {
  int dx = abs(x2 - x1), dy = -abs(y2 - y1), sx = x1 < x2 ? 1 : -1, sy = y1 < y2 ? 1 : -1, e = dx + dy, t;
  for (;;) { pixel(x1, y1, c); if (x1 == x2 && y1 == y2) return; t = 2 * e; if (t >= dy) e += dy, x1 += sx; if (t <= dx) e += dx, y1 += sy; }
}
void text(int x, int y, const char *s, int c);
void window(int x, int y, int w, int h, const char *title, int c) {
  box(x, y, w, h, 14, c); box(x + 2, y + 34, w - 4, h - 36, 12, 0xf7f9ff); rect(x + 2, y + 34, w - 4, 14, 0xf7f9ff);
  text(x + 16, y + 8, title, WHITE); circle(x + w - 20, y + 17, 7, 0xffffff);
}
static void letter(int x, int y, int ch, int c, int w, int h, const unsigned char *f) { int i; for (i = 0; i < w * h; i++) blend(x + i % w, y + i / w, c, ((f[i / 2] >> (i & 1) * 4 & 15) * 17 + 15) / 16); }
static void words(int x, int y, const char *s, int c, int w, int h) {
  int at = x;
  for (; *s; s++) {
    int ch = (unsigned char)*s;
    if (ch == '\n') { at = x; y += h; continue; }
    if (ch > 127 && (ch & 0xc0) == 0x80) continue;   /* the rest of a letter that is not in the font */
    if (ch < 32 || ch > 126) ch = '?';
    letter(at, y, ch, c, w, h, w == 10 ? font_small[ch - 32] : font_large[ch - 32]);
    at += w;
  }
  dirty = 1;
}
void text(int x, int y, const char *s, int c) { words(x, y, s, c, 10, 20); }
void big(int x, int y, const char *s, int c) { words(x, y, s, c, 20, 40); }
void center(int y, const char *s, int c) { text((W - strlen(s) * 10) / 2, y, s, c); }
void bigcenter(int y, const char *s, int c) { big((W - strlen(s) * 20) / 2, y, s, c); }
void textf(int x, int y, int c, const char *f, ...) { char b[512]; va_list v; va_start(v, f); format(b, 512, f, v); va_end(v); text(x, y, b, c); }
void bigf(int x, int y, int c, const char *f, ...) { char b[512]; va_list v; va_start(v, f); format(b, 512, f, v); va_end(v); big(x, y, b, c); }
void show(void) { int i, j; dirty = 0; for (j = 0; j < H; j++) { unsigned *p = (unsigned *)((char *)front + j * pitch), *q = back + j * W; for (i = 0; i < W; i++) p[i] = q[i]; } }

#define MARGIN 20
static void put(int ch) {
  if (ch == '\b') { if (cx > 0) cx--, rect(MARGIN + cx * 10, MARGIN + cy * 20, 10, 20, ground); return; }
  if (ch == '\r') { cx = 0; return; }
  if (ch == '\t') { do put(' '); while (cx % 4); return; }
  if (ch == '\n' || cx >= (W - 2 * MARGIN) / 10) cx = 0, cy++;
  if (cy >= (H - 2 * MARGIN) / 20) {   /* up by one line */
    memmove(back + MARGIN * W, back + (MARGIN + 20) * W, (H - 2 * MARGIN - 20) * W * 4);
    rect(0, H - MARGIN - 20, W, 20, ground); cy--;
  }
  if (ch == '\n') return;
  if ((ch & 0xc0) == 0x80) return;
  if (ch < 32 || ch > 126) ch = '?';
  letter(MARGIN + cx * 10, MARGIN + cy * 20, ch, ink, 10, 20, font_small[ch - 32]); cx++; dirty = 1;
}
static void prints(const char *s) { while (*s) put((unsigned char)*s++); dirty = 1; }
void print(const char *f, ...) { char b[2048]; va_list v; va_start(v, f); format(b, 2048, f, v); va_end(v); prints(b); }
void printf(const char *f, ...) { char b[2048]; va_list v; va_start(v, f); format(b, 2048, f, v); va_end(v); prints(b); }
void print_color(int c) { ink = c; }
void paper(int c) { clear(c); }

int ticks(void) { return now_ms; }
static void rest(void) { if (dirty) show(); __asm__ volatile("sti; hlt"); }
static int last, last_at;
int key(void) {   /* asked again at once, before anything was drawn: still the same key, as in if (key() == A) ... else if (key() == B) */
  int k;
  if (last && !dirty && now_ms - last_at < 12) return last;
  last = 0;
  if (dirty) show();
  if (qa == qb) { __asm__ volatile("hlt"); if (qa == qb) return 0; } k = queue[qa]; qa = (qa + 1) & 63; seed = seed * 31 + now_ms; last = k; last_at = now_ms; return k;
}
int wait_key(void) { int k; last = 0; while (!(k = key())) ; return k; }
void sleep(int ms) { int end = now_ms + ms; while (now_ms - end < 0) rest(); }
void input(char *s, int max) {
  int n = 0, k;
  for (;;) {
    rect(MARGIN + cx * 10, MARGIN + cy * 20 + 17, 10, 2, ink);
    k = wait_key();
    rect(MARGIN + cx * 10, MARGIN + cy * 20 + 17, 10, 2, ground);
    if (k == KEY_ENTER) break;
    if (k == KEY_BACKSPACE) { if (n) n--, put('\b'); }
    else if (k >= 32 && k < 127 && n < max - 1) s[n++] = k, put(k);
  }
  s[n] = 0; put('\n');
}
static int clock_(int r) { int v; do outb(0x70, 10); while (inb(0x71) & 128); outb(0x70, r); v = inb(0x71); outb(0x70, 11); return inb(0x71) & 4 ? v : (v & 15) + (v >> 4 & 7) * 10 + (v & 128 && r > 4 ? 80 : 0); }
int second(void) { return clock_(0); } int minute(void) { return clock_(2); } int day(void) { return clock_(7); } int month(void) { return clock_(8); } int year(void) { return 2000 + clock_(9); }
int hour(void) { int h; outb(0x70, 4); h = inb(0x71); outb(0x70, 11); return inb(0x71) & 2 ? clock_(4) : (((h & 15) + (h >> 4 & 1) * 10) % 12 + (h & 128 ? 12 : 0)); }
int random(int n) { seed = seed * 1103515245 + 12345; return n > 0 ? (int)((seed >> 8 & 0x7fffff) % (unsigned)n) : 0; }

static const char keys1[] = "\0\33" "1234567890-=\b\tqwertyuiop[]\n\0asdfghjkl;'`\0\\zxcvbnm,./\0*\0 ", keys2[] = "\0\33!@#$%^&*()_+\b\tQWERTYUIOP{}\n\0ASDFGHJKL:\"~\0|ZXCVBNM<>?\0*\0 ";
static void pressed(int c) {
  int k = 0;
  if (c == 0xe0) { far_ = 1; return; }
  if ((c & 127) == 42 || (c & 127) == 54) { if (!far_) shift = !(c & 128); far_ = 0; return; }
  if (c & 128) { far_ = 0; return; }
  if (c == 58) { caps = !caps; return; }
  if (c == 72) k = KEY_UP; else if (c == 80) k = KEY_DOWN; else if (c == 75) k = KEY_LEFT; else if (c == 77) k = KEY_RIGHT;
  else if (c < 58) { k = (shift ? keys2 : keys1)[c]; if (caps && (k | 32) >= 'a' && (k | 32) <= 'z') k ^= 32; }
  far_ = 0;
  if (k && ((qb + 1) & 63) != qa) { queue[qb] = k; qb = (qb + 1) & 63; }
}
void sierra_irq(unsigned *r) {   /* r: the saved registers, then the number, the error, eip */
  int n = r[8];
  if (n < 32) {
    char b[120];
    sprintf(b, "FAULT %d at %x", n, r[10]); say(b);
    rect(0, H - 60, W, 60, RED); text(20, H - 40, n ? "The OS stopped because of a mistake in its program." : "The OS stopped: it divided by zero.", WHITE); show();
    for (;;) __asm__ volatile("cli; hlt");
  }
  if (n == 32) now_ms += 4;
  if (n == 33) pressed(inb(0x60));
  if (n >= 40) outb(0xa0, 0x20);
  outb(0x20, 0x20);
}
static unsigned long long gdt[3];
static struct { unsigned a, b; } idt[48];
static unsigned short gp[3], ip[3];
static void bochs(int r, int v) { outw(0x1ce, r); outw(0x1cf, v); }
void sierra_start(unsigned magic, unsigned *m) {
  int i, d;
  gdt[1] = 0x00cf9a000000ffffULL; gdt[2] = 0x00cf92000000ffffULL;
  gp[0] = sizeof gdt - 1; gp[1] = (unsigned)gdt; gp[2] = (unsigned)gdt >> 16; load_gdt(gp);
  for (i = 0; i < 48; i++) idt[i].a = 8 << 16 | (irq_table[i] & 0xffff), idt[i].b = (irq_table[i] & 0xffff0000) | 0x8e00;
  ip[0] = sizeof idt - 1; ip[1] = (unsigned)idt; ip[2] = (unsigned)idt >> 16; load_idt(ip);
  outb(0x20, 0x11); outb(0xa0, 0x11); outb(0x21, 32); outb(0xa1, 40); outb(0x21, 4); outb(0xa1, 2); outb(0x21, 1); outb(0xa1, 1); outb(0x21, 0xfc); outb(0xa1, 0xff);
  i = 1193182 / 250; outb(0x43, 0x36); outb(0x40, i & 255); outb(0x40, i >> 8);
  if (magic == 0x2badb002 && m[0] & 1 << 12 && ((unsigned char *)m)[108] == 32 && m[25] >= W && m[26] >= H) front = (unsigned *)m[22], pitch = m[24];   /* the loader made a picture */
  else {   /* the screen of a virtual machine */
    for (d = 0; d < 32; d++) { outl(0xcf8, 0x80000000 | d << 11 | 8); if (inl(0xcfc) >> 24 == 3) { outl(0xcf8, 0x80000000 | d << 11 | 16); front = (unsigned *)(inl(0xcfc) & ~15); break; } }
    bochs(4, 0); bochs(1, W); bochs(2, H); bochs(3, 32); bochs(4, 0x41);
  }
  while (inb(0x64) & 1) inb(0x60);
  seed = second() * 977 + minute() * 31 + 7;
  clear(BLACK);
  __asm__ volatile("sti");
  say("UP\n");
  main();
  say("END\n");
  for (;;) rest();
}
