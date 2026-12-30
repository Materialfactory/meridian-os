#!/usr/bin/env python3
"""Draws the Meridian mouse pointers and writes them as an X cursor theme.
make-cursors.py [--sheet picture.png]      needs rsvg-convert and Pillow
Shapes are drawn on a 32 x 32 grid; HOT gives the point that clicks."""
import io, math, os, shutil, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), '../files/usr/share/icons/meridian_cursors/')
SIZES = 24, 32, 48, 64
FILL, INK, RIM, BALL, DOTS = '#2f7dff', '#0a1c52', '#ffffff', '#5fd0f5', ('#2650d0', '#4c8dff', '#5fd0f5')


def shape(d, extra=''):
    """blue with a dark outline; the thin white rim keeps it clear on dark backgrounds"""
    return ('<g filter="url(#s)"><path d="%s" fill="%s" stroke="%s" stroke-width="3.4" stroke-linejoin="round" stroke-linecap="round"/></g>'
            '<path d="%s" fill="%s" stroke="%s" stroke-width="1.7" stroke-linejoin="round"/>%s' % (d, RIM, RIM, d, FILL, INK, extra))


def lines(d, w=2.4, extra=''):
    p = lambda c, k: '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round"/>' % (d, c, w + k)
    return '<g filter="url(#s)">%s</g>%s%s%s' % (p(RIM, 3), p(INK, 1.6), p(FILL, -.6), extra)


def ball(x, y, r=2.6, c=BALL):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="1.1"/>' % (x, y, r, c, RIM)


ARROW = 'M4 3 L4 22.6 L10 17.5 L17.9 16.9 Z'
arrow = shape(ARROW)
badge = lambda inside, c=FILL: '<circle cx="22.5" cy="23" r="6.2" fill="%s" stroke="#fff" stroke-width="1.5"/><g transform="translate(1 .5)" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" fill="none">%s</g>' % (c, inside)
HAND = ('M11 16.6 L11 5.6 Q11 3.6 12.9 3.6 Q14.8 3.6 14.8 5.6 L14.8 12 Q15 10.9 16.6 11 Q18.3 11.1 18.4 12.7 Q18.8 11.9 20.1 12 Q21.8 12.2 21.9 13.9 '
        'Q22.4 13.3 23.4 13.4 Q25.1 13.7 25.1 15.6 L25.1 20 Q25.1 27.6 18 27.6 Q13.4 27.6 11.3 23.9 L7.2 17.9 Q6.2 16.2 7.6 15.3 Q9 14.5 10.1 15.7 Z')
PALM = ('M9.6 18.2 L9.6 9.2 Q9.6 7.4 11.3 7.4 Q13 7.4 13 9.2 L13 6.8 Q13 5 14.7 5 Q16.4 5 16.4 6.8 L16.4 7.6 Q16.4 6 18.1 6 Q19.8 6 19.8 7.8 L19.8 9.8 Q19.9 8.4 21.5 8.4 Q23.2 8.5 23.2 10.3 '
        'L23.2 19 Q23.2 27 16.6 27 Q12.4 27 10.2 23.6 L6 17.8 Q5 16.1 6.4 15.2 Q7.8 14.4 9 15.6 Z')
FIST = ('M8.8 16.2 L8.8 14 Q8.8 12.2 10.6 12.2 Q11.9 12.2 12.4 13 Q12.6 11.4 14.3 11.4 Q15.8 11.4 16.2 12.6 Q16.6 11.5 18.1 11.6 Q19.6 11.7 19.9 13 Q20.4 12.4 21.6 12.5 Q23.2 12.8 23.2 14.6 '
        'L23.2 19.4 Q23.2 26.4 16.4 26.4 Q9 26.4 8 20.4 L7.6 18.4 Q7.4 16.6 8.8 16.2 Z')
UD = 'M16 5 L16 27 M11.6 9.2 L16 4.8 L20.4 9.2 M11.6 22.8 L16 27.2 L20.4 22.8'
turn = lambda g, a: '<g transform="rotate(%s 16 16)">%s</g>' % (a, g)
one = 'M16 27 L16 8 M10.4 13 L16 7.2 L21.6 13'
edge = lines('M8 5.4 L24 5.4 M16 27 L16 11.6 M10.6 16.4 L16 11 L21.4 16.4')
corner = lines('M5.4 17 L5.4 5.4 L17 5.4 M26 26 L11.6 11.6 M11.4 19 L11.4 11.4 L19 11.4')
split = lines('M5 16 L27 16 M16 12 L16 4.6 M12.4 7.8 L16 4.4 L19.6 7.8 M16 20 L16 27.4 M12.4 24.2 L16 27.6 L19.6 24.2')
MOVE = lines('M16 4 L16 28 M4 16 L28 16 M12.8 7.2 L16 4 L19.2 7.2 M12.8 24.8 L16 28 L19.2 24.8 M7.2 12.8 L4 16 L7.2 19.2 M24.8 12.8 L28 16 L24.8 19.2', 2.2, ball(16, 16, 3))
glass = lambda i: lines('M20 20 L25.4 25.4', 3.4) + '<circle cx="13.4" cy="13.4" r="8.4" fill="#fff" fill-opacity=".85" stroke="#fff" stroke-width="4.8"/><circle cx="13.4" cy="13.4" r="8.4" fill="none" stroke="%s" stroke-width="2.4"/><path d="%s" stroke="%s" stroke-width="2.2" stroke-linecap="round"/>' % (FILL, i, INK)


def dots(cx, cy, r, size, k, n):
    """the three dots of the boot screen, running after each other"""
    g = ''
    for i, c in enumerate(DOTS):
        a = 2 * math.pi * (k / n - i * .17 + .02 * math.sin(2 * math.pi * k / n)); s = size * (1 - .16 * i)
        g += ball(round(cx + r * math.sin(a), 2), round(cy - r * math.cos(a), 2), round(s, 2), c)
    return g


FRAMES = 24
plate = '<g filter="url(#s)"><circle cx="16" cy="16" r="12.4" fill="%s" stroke="#fff" stroke-width="1.6"/></g>' % INK
S = {   # name: (picture or pictures, click point)
    'default': (arrow, (4, 3)),
    'right_ptr': ('<g transform="translate(32 0) scale(-1 1)">%s</g>' % arrow, (28, 3)),
    'center_ptr': (shape('M16 4.6 L22.6 19.4 Q23.2 21 21.6 20.4 L16 18.2 L10.4 20.4 Q8.8 21 9.4 19.4 Z'), (16, 4)),
    'pointer': (shape(HAND), (13, 4)),
    'openhand': (shape(PALM, '<path d="M13 9.6 V15 M16.4 8 V14.6 M19.8 10 V15" stroke="#0a1c52" stroke-width="1" stroke-linecap="round"/>'), (16, 16)),
    'dnd-move': (shape(FIST, '<path d="M12.4 13.4 V16.4 M16.2 13 V16.2 M19.9 13.4 V16.4" stroke="#0a1c52" stroke-width="1" stroke-linecap="round"/>'), (16, 16)),
    'text': (lines('M11.6 5.4 Q16 5.4 16 8.6 L16 23.4 Q16 26.6 11.6 26.6 M20.4 5.4 Q16 5.4 16 8.6 M16 23.4 Q16 26.6 20.4 26.6', 2), (16, 16)),
    'crosshair': (lines('M16 4 L16 12 M16 20 L16 28 M4 16 L12 16 M20 16 L28 16', 2, ball(16, 16, 1.9)), (16, 16)),
    'cell': (lines('M16 6 L16 26 M6 16 L26 16', 4), (16, 16)),
    'size_ver': (lines(UD), (16, 16)), 'size_hor': (turn(lines(UD), 90), (16, 16)),
    'size_bdiag': (turn(lines(UD), 45), (16, 16)), 'size_fdiag': (turn(lines(UD), -45), (16, 16)),
    'row-resize': (split, (16, 16)), 'col-resize': (turn(split, 90), (16, 16)),
    'top_side': (edge, (16, 5)), 'right_side': (turn(edge, 90), (27, 16)), 'bottom_side': (turn(edge, 180), (16, 27)), 'left_side': (turn(edge, 270), (5, 16)),
    'top_left_corner': (corner, (5, 5)), 'top_right_corner': (turn(corner, 90), (27, 5)), 'bottom_right_corner': (turn(corner, 180), (27, 27)), 'bottom_left_corner': (turn(corner, 270), (5, 27)),
    'up-arrow': (lines(one, 3), (16, 7)), 'right-arrow': (turn(lines(one, 3), 90), (25, 16)), 'down-arrow': (turn(lines(one, 3), 180), (16, 25)), 'left-arrow': (turn(lines(one, 3), 270), (7, 16)),
    'fleur': (MOVE, (16, 16)), 'all-scroll': (MOVE, (16, 16)),
    'not-allowed': ('<g filter="url(#s)"><circle cx="16" cy="16" r="9.6" fill="none" stroke="#fff" stroke-width="6.6"/><path d="M9.4 9.4 L22.6 22.6" stroke="#fff" stroke-width="6.6"/></g><g stroke="#e5484d" stroke-width="3.6" fill="none"><circle cx="16" cy="16" r="9.6"/><path d="M9.4 9.4 L22.6 22.6"/></g>', (16, 16)),
    'no-drop': (arrow + badge('<path d="M18.6 19.6 L24.4 25.4"/>', '#e5484d'), (4, 3)), 'dnd-no-drop': (arrow + badge('<path d="M18.6 19.6 L24.4 25.4"/>', '#e5484d'), (4, 3)),
    'copy': (arrow + badge('<path d="M21.5 19.4 V25.6 M18.4 22.5 H24.6"/>'), (4, 3)),
    'alias': (arrow + badge('<path d="M19 25 L24 20 M20 20 H24 V24"/>'), (4, 3)),
    'context-menu': (arrow + badge('<path d="M18.6 20.4 H24.4 M18.6 22.6 H24.4 M18.6 24.8 H24.4" stroke-width="1.3"/>'), (4, 3)),
    'help': (arrow + badge('<path d="M19.4 21 Q19.4 18.9 21.5 18.9 Q23.6 18.9 23.6 20.7 Q23.6 22 21.5 22.8 V23.4 M21.5 25.9 V26"/>'), (4, 3)),
    'pencil': (shape('M4.4 27.6 L6 21.4 L20.6 6.8 Q22.4 5 24.2 6.8 L25.2 7.8 Q27 9.6 25.2 11.4 L10.6 26 Z', '<path d="M18.4 9 L23 13.6" stroke="#0a1c52" stroke-width="1.6"/>'), (4, 28)),
    'zoom-in': (glass('M13.4 9.8 V17 M9.8 13.4 H17'), (13, 13)), 'zoom-out': (glass('M9.8 13.4 H17'), (13, 13)),
    'progress': ([arrow + dots(22.6, 23.2, 4.2, 2.6, k, FRAMES) for k in range(FRAMES)], (4, 3)),
    'wait': ([plate + dots(16, 16, 6.6, 3, k, FRAMES) for k in range(FRAMES)], (16, 16)),
}
S['vertical-text'] = turn(S['text'][0], 90), (16, 16)
ALIASES = '''closedhand>dnd-move a2a266d0498c3104214a47bd64ab0fc8>alias size-ver>default n-resize>size_ver 00008160000006810000408080010102>size_ver 6407b0e94181790501fd1e167b474872>copy nesw-resize>size_bdiag 5c6cd98b3f3ebcb1f9c7f1c204630408>help watch>wait
ew-resize>size_hor nw-resize>size_fdiag size_all>fleur xterm>text 1081e37283d90000800003c07f3ef6bf>copy grabbing>dnd-move size-hor>default hand2>pointer hand1>pointer sw-resize>size_bdiag split_v>row-resize 3ecb610c1bf2410f44200f48c40d3599>progress
3085a0e285430894940527032f8b26df>alias whats_this>help h_double_arrow>size_hor 03b6e0fcb3499374a867c041f52298f0>not-allowed w-resize>size_hor s-resize>size_ver ne-resize>size_bdiag 640fb0e74195791501fd1ed57b41487f>alias se-resize>size_fdiag crossed_circle>not-allowed
dnd-copy>copy left_ptr>default v_double_arrow>size_ver left_ptr_help>help 00000000000000020006000e7e9ffc3f>progress dnd-none>dnd-move size-bdiag>default left_ptr_watch>progress half-busy>progress link>alias move>dnd-move 9081237383d90e509aa00f00170e968f>dnd-move
nwse-resize>size_fdiag fcf21c00b30f7e3f83fe0dfd12e71cff>dnd-move plus>cell size-fdiag>default cross>crosshair ibeam>text question_arrow>help b66166c04f8c3109214a4fbd64a50fc8>copy arrow>default sb_v_double_arrow>size_ver ns-resize>size_ver e-resize>size_hor grab>openhand
08e8e1c95fe2fc01f976f1e063a24ccd>progress 4498f0e0c1937ffe01fd06f973665830>dnd-move 9d800788f1b08800ae810202380a0822>pointer d9ce0ab605698f320427677b458ad60b>help top_left_arrow>default pointing_hand>pointer sb_h_double_arrow>size_hor forbidden>no-drop
e29285e634086352946a0e7090d73106>pointer tcross>crosshair circle>not-allowed split_h>col-resize draft>pencil wayland-cursor>default'''


def draw(svg, px):
    s = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 32 32"><defs><filter id="s" filterUnits="userSpaceOnUse" x="-8" y="-8" width="48" height="48"><feGaussianBlur in="SourceAlpha" stdDeviation=".9"/><feOffset dy=".9"/>'
         '<feComponentTransfer><feFuncA type="linear" slope=".45"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>%s</svg>') % (px, px, svg)
    return Image.open(io.BytesIO(subprocess.run(['rsvg-convert'], input=s.encode(), capture_output=True, check=True).stdout)).convert('RGBA')


def xcursor(images):
    """[(nominal size, hot x, hot y, delay, picture)] as an Xcursor file"""
    toc, body, at = b'', b'', 16 + 12 * len(images)
    for size, hx, hy, delay, im in images:
        toc += struct.pack('<III', 0xfffd0002, size, at + len(body))
        px = im.convert('RGBa').tobytes('raw', 'BGRa')   # colours multiplied by their opacity
        body += struct.pack('<9I', 36, 0xfffd0002, size, 1, im.width, im.height, hx, hy, delay) + px
    return b'Xcur' + struct.pack('<III', 16, 0x10000, len(images)) + toc + body


def make(name):
    pics, hot = S[name]
    pics = pics if isinstance(pics, list) else [pics]
    out = []
    for size in SIZES:
        px = round(size * 4 / 3)   # the grid leaves room for the shadow, so the pointer itself has the size asked for
        out += [(size, round(hot[0] * px / 32), round(hot[1] * px / 32), 42 if len(pics) > 1 else 0, draw(p, px)) for p in pics]
    with open(OUT + 'cursors/' + name, 'wb') as f:
        f.write(xcursor(out))


if '--sheet' in sys.argv:
    show = 'default pointer text openhand dnd-move progress wait help copy no-drop not-allowed crosshair size_ver size_hor size_fdiag size_bdiag fleur zoom-in pencil col-resize'.split()
    W, cell = 5, 220
    sheet = Image.new('RGB', (W * cell * 2, 4 * cell), '#f3f5f9')
    sheet.paste('#141a26', (W * cell, 0, 2 * W * cell, 4 * cell))
    for i, n in enumerate(show):
        p = S[n][0]
        im = draw(p[5] if isinstance(p, list) else p, 128)
        for side in 0, 1:
            sheet.paste(im, (i % W * cell + 46 + side * W * cell, i // W * cell + 46), im)
    sheet.save(sys.argv[sys.argv.index('--sheet') + 1])
else:
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT + 'cursors')
    with ThreadPoolExecutor() as pool:
        list(pool.map(make, S))
    for a in ALIASES.split():
        a, b = a.split('>')
        if a not in S:
            os.symlink(b, OUT + 'cursors/' + a)
    # shapes not drawn here come from Breeze
    open(OUT + 'index.theme', 'w').write('[Icon Theme]\nName=Meridian\nComment=The mouse pointers of Meridian OS\nInherits=breeze_cursors\n')
    print(len(S), 'pointers')
