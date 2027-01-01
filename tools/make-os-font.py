#!/usr/bin/env python3
"""Draws the letters for an OS made with Sierra Code: tools/make-os-font.py FOLDER_WITH_JETBRAINS_MONO > files/usr/share/meridian/sierra/os/font.h"""
import sys
from PIL import Image, ImageDraw, ImageFont
print('/* JetBrains Mono (SIL Open Font License 1.1), the characters 32 to 126 as pictures: four bits for every dot */')
for name, w, h, size, kind in (('small', 10, 20, 16, 'Medium'), ('large', 20, 40, 32, 'Medium')):
    f = ImageFont.truetype('%s/JetBrainsMono-%s.ttf' % (sys.argv[1], kind), size)
    up, down = f.getmetrics()
    rows = []
    for c in range(32, 127):
        i = Image.new('L', (w, h + 20), 0)
        ImageDraw.Draw(i).text((round((w - f.getlength(chr(c))) / 2), 10 + (h - up - down) // 2), chr(c), fill=255, font=f)
        d = [v >> 4 for v in i.crop((0, 10, w, 10 + h)).tobytes()]
        rows.append('{%s}' % ','.join(str(d[k] | d[k + 1] << 4) for k in range(0, len(d), 2)))
    print('static const unsigned char font_%s[95][%d] = {\n%s\n};' % (name, w * h // 2, ',\n'.join(rows)))
