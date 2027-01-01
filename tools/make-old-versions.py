#!/usr/bin/python3
"""The themes "Meridian 1.0, 1.2, 1.4, 2.0, 2.1 and 2.4": takes the files of those versions out of the history of this repository, unchanged, and puts them
where Meridian Mixer looks for them. Run it at the top of the repository, with its tags: python3 tools/make-old-versions.py
What the versions share is there once: 1.0 to 1.4 have the same window frames and wallpapers, 1.2 and 1.4 the same logo."""
import base64, json, math, os, shutil, subprocess, tarfile, io, struct
SHARE = 'files/usr/share/'
SCREENS = SHARE + 'meridian/boot-screens/'
# version: icons, colours, bars, wallpaper, frames, style of buttons, pointer
LOOKS = {'v10': ('Meridianv10', 'MeridianLight', 'default', 'MeridianHorizon', 'Meridianv1', 'Breeze', 'breeze_cursors'),
         'v12': ('Meridianv12', 'MeridianLight', 'default', 'MeridianHorizon', 'Meridianv1', 'Breeze', 'breeze_cursors'),
         'v14': ('Meridianv12', 'MeridianLight', 'default', 'MeridianHorizon', 'Meridianv1', 'Breeze', 'breeze_cursors'),
         'v20': ('MeridianDark', 'MeridianDark', 'MeridianNight', 'MeridianDawn', 'MeridianDark', 'Meridian', 'meridian_cursors'),
         'v21': ('MeridianDark', 'MeridianDark', 'MeridianNight', 'MeridianDawn', 'MeridianDark', 'Meridian', 'meridian_cursors'),
         'v24': ('MeridianDark', 'MeridianDark', 'MeridianNight', 'MeridianDawn', 'MeridianDark', 'Meridian', 'meridian_cursors')}


def old(tag, path):
    return subprocess.run(['git', 'show', '%s:%s' % (tag, path)], stdout=subprocess.PIPE, check=True).stdout


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data if isinstance(data, bytes) else data.encode())


def folder(tag, path, to):
    """a folder as it was, links included"""
    shutil.rmtree(to, ignore_errors=True)
    data = subprocess.run(['git', 'archive', tag, path], stdout=subprocess.PIPE, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        for m in t.getmembers():
            if m.name.startswith(path + '/') and not m.isdir():
                f = to + m.name[len(path):]
                os.makedirs(os.path.dirname(f), exist_ok=True)
                if m.issym():
                    os.symlink(m.linkname, f)
                else:
                    put(f, t.extractfile(m).read())


# ---- window frames, icons, wallpapers
frame = SHARE + 'aurorae/themes/Meridianv1'
folder('v1.0', SHARE + 'aurorae/themes/MeridianLight', frame)
os.rename(frame + '/MeridianLightrc', frame + '/Meridianv1rc')
with open(frame + '/metadata.desktop') as f:
    t = f.read()
put(frame + '/metadata.desktop', t.replace('Name=Meridian Light', 'Name=Meridian 1').replace('Name=MeridianLight', 'Name=Meridianv1'))
for name, tag in (('v10', 'v1.0'), ('v12', 'v1.2')):
    to = SHARE + 'icons/Meridian' + name
    folder(tag, SHARE + 'icons/Meridian', to)
    with open(to + '/index.theme') as f:
        t = f.read()
    put(to + '/index.theme', t.replace('Name=Meridian Light', 'Name=Meridian ' + tag[1:]))
for w in ('Horizon', 'Slate'):   # the third one, Ridge, is still there
    folder('v1.0', SHARE + 'wallpapers/Meridian' + w, SHARE + 'wallpapers/Meridian' + w)

# ---- the themes themselves
with open(SHARE + 'plasma/look-and-feel/org.meridian.dark/contents/splash/Splash.qml') as f:
    splash = f.read()
for v, (icons, colours, bars, wall, frames, style, pointer) in LOOKS.items():
    d, number = SHARE + 'plasma/look-and-feel/org.meridian.%s/' % v, v[1] + '.' + v[2]
    put(d + 'metadata.json', json.dumps({'KPlugin': {'Id': 'org.meridian.' + v, 'Name': 'Meridian ' + number, 'Description': 'The desktop of Meridian OS ' + number, 'Version': '1.0', 'License': 'GPL-2.0',
        'Authors': [{'Name': 'Meridian OS'}], 'ServiceTypes': ['Plasma/LookAndFeel']}, 'X-Plasma-APIVersion': '2', 'KPackageStructure': 'Plasma/LookAndFeel'}))
    put(d + 'contents/defaults', '[kdeglobals][KDE]\nwidgetStyle=%s\n\n[kdeglobals][General]\nColorScheme=%s\n\n[kdeglobals][Icons]\nTheme=%s\n\n[plasmarc][Theme]\nname=%s\n\n[Wallpaper]\nImage=%s\n\n[kcminputrc][Mouse]\ncursorTheme=%s\n\n[kwinrc][org.kde.kdecoration2]\nlibrary=org.kde.kwin.aurorae\ntheme=__aurorae__svg__%s\n\n[KSplash]\nTheme=org.meridian.%s\n' % (
        style, colours, icons, bars, wall, pointer, frames, v))
    put(d + 'contents/splash/Splash.qml', splash)

# ---- boot screens. 1.0 and 1.2 had scripts and loading screens of their own: they are used as they were (see bootfiles.py)
for v, tag in (('v10', 'v1.0'), ('v12', 'v1.2')):
    theme, to = SHARE + 'plymouth/themes/meridian/', SCREENS + v + '/'
    shutil.rmtree(to, ignore_errors=True)
    names = [n for n in subprocess.run(['git', 'ls-tree', '--name-only', tag, theme], stdout=subprocess.PIPE, check=True, text=True).stdout.split()]
    for n in names:
        if n.endswith('.png'):
            put(to + os.path.basename(n), old(tag, n))
    script = old(tag, theme + 'meridian.script').decode()
    if v == 'v10':   # the one addition: 1.0 never asked for the password of an encrypted disk, and without the question nobody could start the computer
        script = script.rstrip('\n') + '''

// not in 1.0: the question for the password of an encrypted disk. Nothing of it shows unless there is one
prompt = Sprite(); entry = Sprite();
fun password(text, count) {
  image = Image.Text(text, 1, 1, 1);
  prompt.SetImage(image); prompt.SetPosition(Window.GetX() + Window.GetWidth() / 2 - image.GetWidth() / 2, Window.GetY() + Window.GetHeight() * 0.72, 9);
  stars = ""; for (n = 0; n < count; n++) stars = stars + "* ";
  if (count == 0) stars = " ";
  image = Image.Text(stars, 1, 1, 1);
  entry.SetImage(image); entry.SetPosition(Window.GetX() + Window.GetWidth() / 2 - image.GetWidth() / 2, Window.GetY() + Window.GetHeight() * 0.72 + 40, 9);
  prompt.SetOpacity(1); entry.SetOpacity(1);
}
fun normal() { prompt.SetOpacity(0); entry.SetOpacity(0); }
Plymouth.SetDisplayPasswordFunction(password);
Plymouth.SetDisplayNormalFunction(normal);
'''
    put(to + 'boot.script', script)
    put(to + 'Splash.qml', old(tag, SHARE + 'plasma/look-and-feel/org.meridian.light/contents/splash/Splash.qml'))
    put(to + 'images/logo.svg', old(tag, theme + 'logo.svg'))
    if v == 'v12':
        put(to + 'images/name.png', old(tag, theme + 'name.png'))
# the same as scenes, for the mixer's preview; from 1.4 on this is the real thing
logo = old('v1.0', SHARE + 'plymouth/themes/meridian/logo.png')
w, h = struct.unpack('>II', logo[16:24])
put(SCREENS + 'v10.json', json.dumps(dict(version=1, top='#0b0f16', bottom='#0b0f16', ink='#ffffff', fps=25, intro=0, frames=113, images={'logo': base64.b64encode(logo).decode()},
    els=[dict(img='logo', w=w, h=h, x=0, y=86.4, z=2, s=1, o=[round(.8 + .2 * math.cos(2 * math.pi * 2 * t / 113), 4) for t in range(113)], kind='item')]), separators=(',', ':')))
for v, tag, n in (('v12', 'v1.4', 'default'), ('v14', 'v1.4', 'default'), ('v20', 'v2.0', 'default'), ('v21', 'b301bfd', 'default'), ('v24', 'b1aaebd', 'default')):
    put(SCREENS + v + '.json', old(tag, SCREENS + n + '.json'))
# ---- the sound of the desktop came with 1.5
for v, tag in (('v20', 'v2.0'), ('v21', 'b301bfd'), ('v24', 'b1aaebd')):
    put(SHARE + 'meridian/sounds/%s.ogg' % v, old(tag, SHARE + 'meridian/sounds/default.ogg'))
