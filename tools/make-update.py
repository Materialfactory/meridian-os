#!/usr/bin/python3
"""Lists what a finished system has of Meridian's own files (usr/share/meridian/version.json inside it) and packs them as the update file of a release.
Meridian Mixer on an installed Meridian OS gets that file from GitHub; see files/usr/libexec/meridian-update.
  sudo python3 tools/make-update.py ROOT OUTDIR VERSION     after 2b-warm.sh, before 3-iso.sh"""
import glob, hashlib, io, json, os, re, stat, subprocess, sys, tarfile

REPO = os.path.dirname(os.path.abspath(__file__)) + '/..'
root, out, version = sys.argv[1].rstrip('/'), sys.argv[2], sys.argv[3]
assert re.fullmatch(r'\d+(\.\d+)*', version), 'the version must be a number such as 2.2'
# made by 2-brand.sh, not copied from files/
MADE = ('usr/lib/meridian-sierra', 'usr/share/icons/Meridian*', 'usr/share/plasma/look-and-feel/org.meridian.*', 'usr/lib/x86_64-linux-gnu/qt5/plugins/styles/libmeridianstyle.so',
        'usr/share/plasma/plasmoids/org.kde.plasma.appmenu/contents/ui/main.qml', 'etc/xdg/kdeglobals', 'etc/lsb-release', 'usr/lib/os-release', 'etc/issue',
        'etc/systemd/system/sddm.service', 'etc/systemd/system/systemd-timesyncd.service', 'etc/systemd/system/systemd-resolved.service')
# only on the USB stick, see meridian-finish-install
STICK = re.compile(r'etc/(calamares/|casper\.conf|initramfs-tools/hooks/meridian-live|initramfs-tools/scripts/casper-bottom/|skel/Desktop/)|usr/libexec/meridian-(finish-install|installer|install-screen|edition)$|usr/share/applications/meridian-install\.desktop')
paths = set()
for d, _, names in os.walk(REPO + '/files'):
    paths.update(os.path.relpath(os.path.join(d, n), REPO + '/files') for n in names)
    paths.update(os.path.relpath(os.path.join(d, n), REPO + '/files') for n in _ if os.path.islink(os.path.join(d, n)))
for m in MADE:
    found = glob.glob(root + '/' + m)
    assert found, 'nothing at ' + m
    for f in found:
        if os.path.isdir(f) and not os.path.islink(f):
            for d, dirs, names in os.walk(f):
                paths.update(os.path.relpath(os.path.join(d, n), root) for n in names + [q for q in dirs if os.path.islink(os.path.join(d, q))])
        else:
            paths.add(os.path.relpath(f, root))
files = {}
for p in sorted(paths):
    if STICK.match(p) or '__pycache__' in p or p.endswith('icon-theme.cache'):
        continue
    f = root + '/' + p
    s = os.lstat(f)
    if stat.S_ISLNK(s.st_mode):
        files[p] = {'link': os.readlink(f)}
    else:
        with open(f, 'rb') as q:
            files[p] = {'sha': hashlib.sha256(q.read()).hexdigest(), 'mode': s.st_mode & 0o755}
with open(REPO + '/packages.txt') as f:
    packages = sorted({w for ln in f if not ln.startswith('#') for w in ln.split()} - {'casper', 'calamares'})
data = json.dumps({'version': version, 'packages': packages, 'files': files}, separators=(',', ':'), sort_keys=True).encode()
with open(root + '/usr/share/meridian/version.json', 'wb') as f:
    f.write(data)
os.chmod(root + '/usr/share/meridian/version.json', 0o644)
name = '%s/meridian-os-%s-update.tar.xz' % (out, version)


def add(t, n, b, mtime=0, mode=0o644):
    i = tarfile.TarInfo(n)
    i.size, i.mtime, i.mode = len(b), mtime, mode
    t.addfile(i, io.BytesIO(b))


with open(name, 'wb') as z, subprocess.Popen(['xz', '-T0', '-6'], stdin=subprocess.PIPE, stdout=z) as xz:
    with tarfile.open(fileobj=xz.stdin, mode='w|', format=tarfile.PAX_FORMAT) as t:
        add(t, 'version.json', data)
        with open(REPO + '/update/after', 'rb') as f:
            add(t, 'after', f.read(), mode=0o755)
        for p, e in files.items():
            if 'sha' in e:
                with open(root + '/' + p, 'rb') as f:
                    add(t, 'files/' + p, f.read(), int(os.stat(root + '/' + p).st_mtime), e['mode'])
    xz.stdin.close()
assert xz.returncode == 0
with open(name, 'rb') as f:
    sha = hashlib.sha256(f.read()).hexdigest()
with open(name + '.sha256', 'w') as f:
    f.write('%s  %s\n' % (sha, os.path.basename(name)))
print(name, os.path.getsize(name) // 1000000, 'MB,', len(files), 'files')
