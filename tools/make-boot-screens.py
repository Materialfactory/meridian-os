#!/usr/bin/python3
"""Draws the ready-made boot screens into files/usr/share/meridian/boot-screens. Needs PyQt5, so run it inside the built system: python3 make-boot-screens.py OUTDIR"""
import json, os, sys
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
sys.path.insert(0, '/usr/lib/meridian')
from PyQt5.QtGui import QGuiApplication
app = QGuiApplication(sys.argv)
import bootdraw, bootfiles
os.makedirs(sys.argv[1], exist_ok=True)
todo = {k: v for k, v in bootdraw.STYLES.items() if k[0] != 'v'}   # those of earlier versions: make-old-versions.py
todo.update({f: dict(bootdraw.STYLES['default'], anim=a) for _, a, f in bootdraw.KINDS.values()})
for name, spec in todo.items():
    sc = bootdraw.scene(spec)
    bootfiles.check(sc)
    with open('%s/%s.json' % (sys.argv[1], name), 'w') as f:
        json.dump(sc, f, separators=(',', ':'))
    print(name, sc['frames'], 'frames', len(json.dumps(sc)) // 1024, 'KB', len(bootfiles.script(bootfiles.check(sc))) // 1024, 'KB script')
