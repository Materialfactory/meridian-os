"""Writes a scene (see bootdraw.py) as a boot screen. Runs as root with data from the desktop, so everything is checked and nothing but
numbers, colours and pictures gets through. Only Python's own library: it is also used while installing."""
import base64, glob, json, os, re, struct, sys, zlib

HOME = '/var/lib/meridian'
PLACE = HOME + '/boot'                      # Plymouth: ThemeDir=/var/lib/meridian, Theme=boot
QUIET = HOME + '/no-boot-sound'             # boot screens without their sound
READY = '/usr/share/meridian/boot-screens/'   # those that come with the system
MARK = 'MERIDIAN-BOOT-SCREEN'
LARGEST = 8000000
KINDS = ('item', 'part', 'motion', 'cover', 'band', 'film')


class Bad(Exception):
    pass


def need(ok, why):
    if not ok:
        raise Bad(why)


def number(v, lo, hi):
    need(type(v) in (int, float) and lo <= v <= hi, 'number out of range')
    return round(float(v), 4)


def picture(data):
    """a whole PNG of a sensible size, with only the parts that make the picture"""
    raw = base64.b64decode(data, validate=True)
    need(len(raw) < 3000000 and raw[:8] == b'\x89PNG\r\n\x1a\n', 'not a PNG picture')
    pos, out, seen = 8, raw[:8], []
    while pos < len(raw):
        need(pos + 12 <= len(raw), 'broken picture')
        n, kind = struct.unpack('>I4s', raw[pos:pos + 8])
        end = pos + 12 + n
        need(end <= len(raw) and zlib.crc32(raw[pos + 4:end - 4]) == struct.unpack('>I', raw[end - 4:end])[0], 'broken picture')
        if not seen:
            need(kind == b'IHDR' and n == 13, 'broken picture')
            w, h = struct.unpack('>II', raw[pos + 8:pos + 16])
            need(1 <= w <= 3200 and 1 <= h <= 2560, 'picture too large')
        if kind in (b'IHDR', b'PLTE', b'tRNS', b'IDAT', b'IEND'):
            out += raw[pos:end]
        seen.append(kind)
        pos = end
    need(b'IDAT' in seen and seen[-1] == b'IEND', 'broken picture')
    return out


def check(sc):
    need(isinstance(sc, dict) and sc.get('version') == 1, 'unknown kind of boot screen')
    out = {k: sc.get(k) for k in ('top', 'bottom', 'ink')}
    for v in out.values():
        need(isinstance(v, str) and re.fullmatch('#[0-9a-f]{6}', v), 'bad colour')
    frames, intro = sc.get('frames'), sc.get('intro')
    need(type(frames) is int and 1 <= frames <= 800 and type(intro) is int and 0 <= intro < frames, 'bad length')
    out.update(version=1, fps=25, frames=frames, intro=intro, els=[], images={})
    need(isinstance(sc.get('images'), dict) and len(sc['images']) <= 40, 'too many pictures')
    for n, d in sc['images'].items():
        need(re.fullmatch('[a-z]{1,8}[0-9]{0,2}', n) and isinstance(d, str), 'bad picture name')
        out['images'][n] = picture(d)
    need(isinstance(sc.get('els'), list) and len(sc['els']) <= 72, 'too many parts')
    for e in sc['els']:
        need(isinstance(e, dict) and e.get('img') in out['images'] and e.get('kind') in KINDS, 'bad part')
        q = dict(img=e['img'], kind=e['kind'], z=int(number(e.get('z'), 0, 9)), w=number(e.get('w'), 1, 2600), h=number(e.get('h'), 1, 2600))
        for k, lo, hi in (('x', -2000, 2000), ('y', -2000, 2000), ('s', .02, 2), ('o', 0, 1)):
            v = e.get(k)
            if isinstance(v, list):
                need(len(v) == frames, 'bad movement')
                q[k] = [number(i, lo, hi) for i in v]
            else:
                q[k] = number(v, lo, hi)
        if q['kind'] == 'film':   # one picture with many moments side by side: columns, rows, the first frame and the one after the last
            c = e.get('cells')
            need(isinstance(c, list) and len(c) == 4 and all(type(v) is int for v in c), 'bad film')
            need(1 <= c[0] <= 40 and 1 <= c[1] <= 40 and 0 <= c[2] < c[3] <= frames, 'bad film')
            w, h = struct.unpack('>II', out['images'][q['img']][16:24])
            q['cells'] = c + [w // c[0], h // c[1]]
        out['els'].append(q)
    return out


HEAD = '''// Written by Meridian Mixer. Changes here are lost; use the mixer's "Boot screen" page.
Window.SetBackgroundTopColor(%s);
Window.SetBackgroundBottomColor(%s);
W = Window.GetWidth(); H = Window.GetHeight(); X = Window.GetX(); Y = Window.GetY();
u = H / 1080; if (u < 0.6) u = 0.6;
cx = X + W / 2; mid = Y + H * 0.42;
fun size(v) { if (v < 1) return 1; return Math.Int(v + 0.5); }
moving = 1;
'''
TAIL = '''
// Unlocking an encrypted disk
prompt = Sprite(); entry = Sprite();
fun password(text, count) {
  global.moving = 0;
  image = Image.Text(text, INK);
  prompt.SetImage(image); prompt.SetPosition(cx - image.GetWidth() / 2, mid + ASK * u, 9);
  stars = ""; for (n = 0; n < count; n++) stars = stars + "* ";
  if (count == 0) stars = " ";
  image = Image.Text(stars, INK);
  entry.SetImage(image); entry.SetPosition(cx - image.GetWidth() / 2, mid + ASK * u + 44 * u, 9);
  prompt.SetOpacity(1); entry.SetOpacity(1);
}
fun normal() { global.moving = 1; prompt.SetOpacity(0); entry.SetOpacity(0); }
Plymouth.SetDisplayPasswordFunction(password);
Plymouth.SetDisplayNormalFunction(normal);
note = Sprite();
fun message(text) { note.SetImage(Image.Text(text, NOTE)); note.SetPosition(X + 40, Y + H - 60, 9); }
Plymouth.SetMessageFunction(message);
'''


def span(o):
    """the first frame in which something can be seen, and the one after the last"""
    seen = [t for t, v in enumerate(o) if v > .0005]
    return (seen[0], seen[-1] + 1) if seen else (0, 1)


def script(sc):
    rgb = lambda c: ', '.join('%.4f' % (int(c[i:i + 2], 16) / 255) for i in (1, 3, 5))
    g = lambda v: '%g' % v
    out, step = HEAD % (rgb(sc['top']), rgb(sc['bottom'])), ''
    for i, e in enumerate(sc['els']):
        k = lambda n: '%s%d' % (n, i)
        out += '\n%s = Image("%s.png");\n' % (k('p'), e['img'])
        if e['img'] == 'starting':   # not true while shutting down
            out += 'if (Plymouth.GetMode() == "shutdown") %s = Image.Text(" ", 0, 0, 0);\nif (Plymouth.GetMode() == "reboot") %s = Image.Text(" ", 0, 0, 0);\n' % (k('p'), k('p'))
        if e['kind'] == 'film':
            cols, rows, a, b, w, h = e['cells']
            out += '%s = Sprite(); %s.SetPosition(cx + %g * u, mid + %g * u, %d); %s.SetOpacity(0); %s = -1;\n' % (k('e'), k('e'), e['x'] - e['w'] / 2, e['y'] - e['h'] / 2, e['z'], k('e'), k('c'))
            step += '  if (n < %d) %s.SetOpacity(0); else if (n >= %d) %s.SetOpacity(0); else { v = Math.Int((n - %d) * %g); if (v != %s) { %s = v; w = Math.Int(v / %d); %s.SetImage(%s.Crop((v - w * %d) * %d, w * %d, %d, %d).Scale(size(%g * u), size(%g * u))); } %s.SetOpacity(moving); }\n' % (
                a, k('e'), b, k('e'), a, cols * rows / (b - a), k('c'), k('c'), cols, k('e'), k('p'), cols, w, h, w, h, e['w'], e['h'], k('e'))
            continue
        if e['kind'] == 'cover' and e['img'] == 'flash' and isinstance(e['o'], list) and not any(q['kind'] == 'cover' and q is not e for q in sc['els']):
            # the background itself turns white: a full-size picture over everything would be far too slow
            a, b = span(e['o'])
            for t in range(a, b):
                out += '%s[%d]=%s;' % (k('o'), t, g(round(e['o'][t], 3)))
            mix = lambda c: ', '.join('%s + (1 - %s) * v' % (q, q) for q in rgb(c).split(', '))
            step += '  v = 0; if (n >= %d) { if (n < %d) v = %s[n] * moving; } if (v != white) { white = v; Window.SetBackgroundTopColor(%s); Window.SetBackgroundBottomColor(%s); }\n' % (a, b, k('o'), mix(sc['top']), mix(sc['bottom']))
            out += 'white = 0;\n'
            continue
        if e['kind'] == 'cover':
            out += '%s = W / %g; if (H / %g > %s) %s = H / %g;\n' % (k('f'), e['w'], e['h'], k('f'), k('f'), e['h'])
            out += '%s = Sprite(%s.Scale(size(%g * %s), size(%g * %s)));\n%s.SetPosition(X + W / 2 - %g * %s, Y + H / 2 - %g * %s, %d);\n' % (
                k('e'), k('p'), e['w'], k('f'), e['h'], k('f'), k('e'), e['w'] / 2, k('f'), e['h'] / 2, k('f'), e['z'])
            if isinstance(e['o'], list):   # there only for a while
                out += '%s.SetOpacity(0);\n' % k('e')
                a, b = span(e['o'])
                for t in range(a, b):
                    out += '%s[%d]=%s;' % (k('o'), t, g(round(e['o'][t], 3)))
                step += '  v = 0; if (n >= %d) { if (n < %d) v = %s[n] * moving; } %s.SetOpacity(v);\n' % (a, b, k('o'), k('e'))
            elif e['o'] != 1:
                out += '%s.SetOpacity(%s);\n' % (k('e'), g(e['o']))
            continue
        if e['kind'] == 'band':
            out += '%s = %s.Scale(size(W) + 1, size(%g * u));\n%s = Sprite(%s); %s = Sprite(%s); %s.SetOpacity(0); %s.SetOpacity(0);\n' % (k('q'), k('p'), e['h'], k('e'), k('q'), k('d'), k('q'), k('e'), k('d'))
            for t, v in enumerate(e['x'] if isinstance(e['x'], list) else [e['x']] * sc['frames']):
                out += '%s[%d]=%s;' % (k('x'), t, g(v))
            step += '  v = W * %s[n]; %s.SetPosition(X + v, Y + H - %g * u, %d); %s.SetPosition(X + v - W, Y + H - %g * u, %d); %s.SetOpacity(moving); %s.SetOpacity(moving);\n' % (
                k('x'), k('e'), e['h'], e['z'], k('d'), e['h'], e['z'], k('e'), k('d'))
            continue
        # sizes are drawn once, ahead of time, in at most 17 steps
        level = lambda v: max(1, round(v * 16))
        levels = sorted({level(v) for v in (e['s'] if isinstance(e['s'], list) else [e['s']])})
        for v in levels:
            out += '%s[%d] = %s.Scale(size(%g * u), size(%g * u));\n' % (k('q'), v, k('p'), e['w'] * v / 16, e['h'] * v / 16)
        out += '%s = Sprite(%s[%d]); %s.SetOpacity(0);\n' % (k('e'), k('q'), levels[-1], k('e'))   # not in the corner before the first step
        lists = [n for n in 'xyso' if isinstance(e[n], list)]
        shown = 'moving' if e['kind'] in ('motion', 'part') else '1'
        if not lists:
            v = levels[0] / 16
            out += '%s.SetPosition(cx + %g * u, mid + %g * u, %d); %s.SetOpacity(%g);\n' % (k('e'), e['x'] - e['w'] * v / 2, e['y'] - e['h'] * v / 2, e['z'], k('e'), e['o'])
            if shown != '1':
                step += '  %s.SetOpacity(%g * moving);\n' % (k('e'), e['o'])
            continue
        if lists == ['o'] and set(e['o']) <= {0, 1} and 1 in e['o']:   # shown only for a moment
            v, a = levels[0] / 16, e['o'].index(1)
            b = a + sum(e['o'])
            if e['o'][int(a):int(b)] == [1] * int(b - a):
                out += '%s.SetPosition(cx + %g * u, mid + %g * u, %d); %s.SetOpacity(0);\n' % (k('e'), e['x'] - e['w'] * v / 2, e['y'] - e['h'] * v / 2, e['z'], k('e'))
                step += '  v = 0; if (n >= %d) { if (n < %d) v = %s; } %s.SetOpacity(v);\n' % (a, b, shown, k('e'))
                continue
        at = lambda n, t: e[n][t] if isinstance(e[n], list) else e[n]
        a, b = span(e['o']) if 'o' in lists else (0, sc['frames'])
        for t in range(a, b):
            v = level(at('s', t))
            out += '%s[%d]=%s;%s[%d]=%s;' % (k('x'), t, g(round(at('x', t) - e['w'] * v / 32, 1)), k('y'), t, g(round(at('y', t) - e['h'] * v / 32, 1)))
            if 's' in lists:
                out += '%s[%d]=%d;' % (k('s'), t, v)
            if 'o' in lists:
                out += '%s[%d]=%s;' % (k('o'), t, g(round(at('o', t), 3)))
        part = (a, b) != (0, sc['frames'])   # only while it can be seen
        step += '  if (n < %d) %s.SetOpacity(0); else if (n >= %d) %s.SetOpacity(0); else { ' % (a, k('e'), b, k('e')) if part else '  '
        if 's' in lists:
            step += '%s.SetImage(%s[%s[n]]); ' % (k('e'), k('q'), k('s'))
        step += '%s.SetPosition(cx + %s[n] * u, mid + %s[n] * u, %d); %s.SetOpacity(%s * %s);\n' % (k('e'), k('x'), k('y'), e['z'], k('e'), k('o') + '[n]' if 'o' in lists else g(e['o']), shown)
        if part:
            step = step[:-1] + ' }\n'
    if any(e['img'] == 'flash' for e in sc['els']):   # no flash while shutting down
        out += '\nfirst = 0; if (Plymouth.GetMode() == "shutdown") first = %d; if (Plymouth.GetMode() == "reboot") first = %d;' % (sc['intro'] * 2, sc['intro'] * 2)
    else:
        out += '\nfirst = 0;'
    out += '''
// 50 calls a second, a new picture every second one. Plymouth tells the time, too: a computer that is too slow leaves pictures out and stays on time
t = first; n = -1; began = -1; clock = 0; runs = 0;
fun progress(time, part) {
  if (began < 0) { if (runs > 0) began = time - (t - first) / 50; }
  clock = time;
}
Plymouth.SetBootProgressFunction(progress);
fun refresh() {
  runs = 1; t++;
  if (began >= 0) { v = first + (clock - began) * 50; if (v > t + 5) t = Math.Int(v); }
  if (t >= %d) { v = Math.Int((t - %d) / %d) * %d; t -= v; began += v / 50; }
  v = Math.Int(t / 2); if (v == n) return;
  n = v;
%s}
Plymouth.SetRefreshFunction(refresh);
''' % (sc['frames'] * 2, sc['intro'] * 2, (sc['frames'] - sc['intro']) * 2, (sc['frames'] - sc['intro']) * 2, step)
    # the question goes below the words
    ask = max([210] + [e['y'] + e['h'] / 2 for e in sc['els'] if e['img'] in ('name', 'starting', 'line') and not isinstance(e['y'], list)]) + 30
    return out + TAIL.replace('ASK', '%g' % ask).replace('INK', rgb(sc['ink'])).replace('NOTE', '0, 0, 0' if sum(int(sc['bottom'][i:i + 2], 16) for i in (1, 3, 5)) > 380 else '1, 1, 1')


def sound(sc):
    """the sound that belongs to this boot screen; only at its own speed, because meridian-boot-sound plays in step with the pictures"""
    there = {e['img'] for e in sc['els']}
    return 'factory' if 'forge0' in there and sc['intro'] == 86 else 'anniversary' if 'circle' in there and sc['intro'] == 321 else None


def theme(sc):
    """file name -> contents"""
    files = {n + '.png': d for n, d in sc['images'].items()}
    own = {}
    if 'own' in sc:   # Meridian 1.0 or 1.2: pictures and script as they were. Never set by check(), so nothing from the desktop gets here
        for n in os.listdir(READY + sc['own']):
            if n.endswith('.png') or n == 'boot.script':
                with open(READY + sc['own'] + '/' + n, 'rb') as f:
                    own[n] = f.read()
        files = {}
    files['boot.plymouth'] = ('[Plymouth Theme]\nName=Meridian\nDescription=Meridian boot screen\nModuleName=script\n\n[script]\nImageDir=%s\nScriptFile=%s/boot.script\n' % (PLACE, PLACE)).encode()
    files['boot.script'] = script(sc).encode()
    files.update(own)
    if sound(sc) and not os.path.exists(QUIET):
        files['sound'] = sound(sc).encode() + b'\n'
    files['scene.json'] = json.dumps({k: v for k, v in sc.items() if k != 'images'}, separators=(',', ':')).encode()
    return files


def cpio(files):
    """the archive format the kernel unpacks at start"""
    out, ino = b'', 1
    for name, mode, data in files + [('TRAILER!!!', 0, b'')]:
        n = name.encode() + b'\0'
        out += b'070701' + b''.join(b'%08x' % v for v in (ino, mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(n), 0)) + n
        out += b'\0' * (-len(out) % 4) + data
        out += b'\0' * (-len(out) % 4)
        ino += 1
    return out + b'\0' * (-len(out) % 512)


def keep(path, data):
    """replace a file in one step: after a power cut there is either the old or the new one, never half of it"""
    tmp = path + '.new'
    with open(tmp, 'wb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.chmod(tmp, 0o644)
    os.rename(tmp, path)
    d = os.open(os.path.dirname(path), os.O_RDONLY)
    os.fsync(d)
    os.close(d)


def attach(root='', only=None):
    """Put the boot screen at the end of the boot files (initrd). The kernel unpacks those from front to back, so what is at the end can never
    get in the way: if this part is missing, cut short by a power failure or damaged, the computer starts with the default boot screen."""
    dirs = ['var', 'var/lib', 'var/lib/meridian', 'var/lib/meridian/boot']
    # the file that names the others goes last: when the end is missing, Plymouth finds no boot screen here and shows its default one
    names = sorted((n for n in os.listdir(root + PLACE) if n != 'scene.json'), key=lambda n: (n == 'boot.plymouth', n))
    data = cpio([(MARK, 0o100644, b'')] + [(d, 0o40755, b'') for d in dirs] + [(dirs[-1] + '/' + n, 0o100644, open(root + PLACE + '/' + n, 'rb').read()) for n in names])
    need(len(data) < LARGEST, 'too large')
    for path in only or sorted(glob.glob(root + '/boot/initrd.img-*')):
        if os.path.islink(path) or path.endswith(('.new', '.old', '.bak')):
            continue
        with open(path, 'r+b') as f:
            size = f.seek(0, 2)
            back = f.seek(max(0, size - LARGEST - 4096))
            tail = f.read()
            at = tail.rfind(b'070701', 0, max(0, tail.rfind(MARK.encode() + b'\0')))
            start = back + at if at >= 0 and tail[at + 110:].startswith(MARK.encode()) else size
            need(start > 1000000, 'the boot file %s is not complete' % path)
            pad = b'\0' * (-start % 512)
            try:
                f.truncate(start)
                f.seek(start)
                f.write(pad + data)
                f.flush()
                os.fsync(f.fileno())
            except OSError:   # disk full: leave the boot file as it was without a boot screen
                f.truncate(start)
                raise


def write(sc, root='', boot=True):
    place = root + PLACE
    files = theme(sc)
    os.makedirs(place, exist_ok=True)
    os.chmod(place, 0o755)
    for n in sorted(files, key=lambda n: n in ('boot.script', 'scene.json')):   # pictures first, then what uses them
        keep(place + '/' + n, files[n])
    for n in os.listdir(place):
        if n not in files:
            os.unlink(place + '/' + n)
    if boot:
        attach(root)
