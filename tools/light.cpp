// Light falling through openings in a wall into a hazy room with a polished floor. Used by make-light-wallpapers.py.
// light MASK.raw SIZE  W H SAMPLES  cx cy zoom  floor  n (lx ly lz strength soft)*n  haze seed  > floats: haze, floor light, opening, wall
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <thread>
#include <atomic>
#include <cstdint>
using namespace std;
struct V { float x, y, z; };
static V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static V operator*(V a, float k) { return {a.x * k, a.y * k, a.z * k}; }
static float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static vector<float> M; static int N;
static float R = 2.4f;   // the picture of the opening covers -R..R of the wall, both ways
static float mask(float x, float y) {
  float u = (x / R * .5f + .5f) * N - .5f, v = (.5f - y / R * .5f) * N - .5f;
  if (!(u > 0 && v > 0 && u < N - 1 && v < N - 1)) return 0;
  int i = u, j = v; float a = u - i, b = v - j; const float *p = &M[j * N + i];
  return (p[0] * (1 - a) + p[1] * a) * (1 - b) + (p[N] * (1 - a) + p[N + 1] * a) * b;
}
static float chance(int x, int y, int z) { uint32_t h = x * 374761393u + y * 668265263u + z * 2147483647u; h = (h ^ (h >> 13)) * 1274126177u; return ((h ^ (h >> 16)) & 0xffffff) / 16777215.f; }
static float noise(V p) {
  int x = floor(p.x), y = floor(p.y), z = floor(p.z); float a = p.x - x, b = p.y - y, c = p.z - z; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c);
  auto l = [](float a, float b, float t) { return a + (b - a) * t; };
  return l(l(l(chance(x, y, z), chance(x + 1, y, z), a), l(chance(x, y + 1, z), chance(x + 1, y + 1, z), a), b), l(l(chance(x, y, z + 1), chance(x + 1, y, z + 1), a), l(chance(x, y + 1, z + 1), chance(x + 1, y + 1, z + 1), a), b), c);
}
struct Rnd { uint32_t s; float operator()() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return (s & 0xffffff) / 16777216.f; } };
struct Light { V p; float k, soft; };
int main(int c, char **a) {
  int i = 1; const char *file = a[i++]; N = atoi(a[i++]); int W = atoi(a[i++]), H = atoi(a[i++]), S = atoi(a[i++]); float cx = atof(a[i++]), cy = atof(a[i++]), zoom = atof(a[i++]), floorY = atof(a[i++]);
  int n = atoi(a[i++]); vector<Light> L(n); for (auto &l : L) { l.p.x = atof(a[i++]); l.p.y = atof(a[i++]); l.p.z = -atof(a[i++]); l.k = atof(a[i++]); l.soft = atof(a[i++]); }
  float haze = atof(a[i++]); int seed = atoi(a[i++]);
  M.resize(N * N); FILE *f = fopen(file, "rb"); if (!f || fread(M.data(), 4, N * N, f) != size_t(N) * N) return 1; fclose(f);
  vector<float> O(size_t(W) * H * 4); const V cam = {cx, cy, 7}; const float top = 7;
  auto through = [&](V p, const Light &l, Rnd &r) {   // the light of one lamp that reaches p, with soft edges as the lamp has a size
    V q = l.p + V{(r() - .5f) * l.soft, (r() - .5f) * l.soft, 0}, d = p - q; float t = -q.z / d.z, m = mask(q.x + d.x * t, q.y + d.y * t);
    return m <= 0 ? 0.f : m * l.k * 30 / (dot(d, d) + 4);
  };
  atomic<int> row(0);
  auto work = [&] {
    for (int y; (y = row++) < H;) for (int x = 0; x < W; x++) {
      Rnd r{uint32_t(x * 1973 + y * 9277 + seed * 26699) | 1u}; for (int k = 0; k < 5; k++) r();
      float o[4] = {};
      for (int s = 0; s < S; s++) {
        V d = {(x + r() - W * .5f) / H * zoom, (H * .5f - y - r()) / H * zoom, -1}; float len = sqrt(dot(d, d));
        float tw = cam.z, tf = d.y < 0 ? (floorY - cam.y) / d.y : 1e9f, end = min(tw, tf); V hit = cam + d * end;
        const int K = 28; float sum = 0;
        for (int k = 0; k < K; k++) {
          V p = cam + d * (end * (k + r()) / K); float g = 0; for (auto &l : L) g += through(p, l, r);
          if (g > 0) { V q = {p.x * .8f - p.z * .25f, p.y * .8f, p.z * .5f + seed}; float m = noise(q * 1.3f) * .6f + noise(q * 2.9f) * .28f + noise(q * 6.1f) * .12f; sum += g * (.45f + 1.1f * m) * (.35f + .65f * p.z / top + .25f); }
        }
        o[0] += sum / K * end * len * haze;
        if (tf < tw) {
          float g = 0; for (auto &l : L) g += through(hit + V{0, .001f, 0}, l, r) * max(.15f, (l.p.y - floorY) / (float)sqrt(dot(hit - l.p, hit - l.p))) * 2.2f;
          V q = {d.x + (r() - .5f) * .10f, -d.y + (r() - .5f) * .16f, -1}; float t = hit.z, shine = .18f + .82f * pow(1 - min(1.f, -d.y / len), 4.f);   // a brushed mirror
          o[1] += g + shine * mask(hit.x + q.x * t, hit.y + q.y * t) * 1.1f;
          float g2 = 0; for (int k = 0; k < 6; k++) { V p = hit + q * (t * (k + r()) / 6); for (auto &l : L) g2 += through(p, l, r); }
          o[1] += shine * g2 / 6 * t * haze * .8f;
        } else {
          float sky = 0; for (auto &l : L) { float ex = hit.x - l.p.x * .7f, ey = hit.y - l.p.y * .7f; sky += l.k * exp(-(ex * ex + ey * ey) / 2.2f); }
          float in = mask(hit.x, hit.y), wallside = mask(hit.x + .035f * (cam.x - hit.x) * .35f, hit.y + .035f * (cam.y - hit.y) * .35f);
          o[2] += min(in, .35f + .65f * wallside) * (.62f + .45f * sky);   // the sky is brightest by the lamps; the wall is thick
          float m = 0; for (int k = 0; k < 6; k++) { float A = r() * 6.2832f, B = r(); B = B * B * 2.2f; m += mask(hit.x + cos(A) * B, hit.y + sin(A) * B); }
          o[3] += m / 6;
        }
      }
      for (int k = 0; k < 4; k++) O[(size_t(y) * W + x) * 4 + k] = o[k] / S;
    }
  };
  vector<thread> T; for (unsigned k = 0; k < thread::hardware_concurrency(); k++) T.emplace_back(work); for (auto &t : T) t.join();
  fwrite(O.data(), 4, O.size(), stdout); return 0;
}
