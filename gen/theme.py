#!/usr/bin/env python3
"""Writes colour schemes, window frames, icon theme index and global themes into files/."""
import os
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','files')
def w(p,s,x=False):
    p=os.path.join(F,p); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(s)
    if x: os.chmod(p,0o755)
rgb=lambda h:','.join(str(int(h[i:i+2],16)) for i in (1,3,5))
MODES={
 'Light':dict(win='#f1f3f6',view='#ffffff',btn='#ffffff',ink='#1a1e25',mut='#5d6673',ac='#1f62c9',link='#1a56b3',line='#c9cfd8',dim='#a9b1bd',alt='#f7f8fa'),
 'Dark':dict(win='#1e2228',view='#252a31',btn='#323841',ink='#eef1f5',mut='#a5aebb',ac='#2f73d9',link='#7fb0f3',line='#3b424d',dim='#5b6470',alt='#2b3038')}
for m,c in MODES.items():
    sec=lambda n,bg,alt,fg=c['ink'],mut=c['mut'],hl=c['link']:f"""[Colors:{n}]
BackgroundNormal={rgb(bg)}
BackgroundAlternate={rgb(alt)}
DecorationFocus={rgb(c['ac'])}
DecorationHover={rgb(c['ac'])}
ForegroundNormal={rgb(fg)}
ForegroundInactive={rgb(mut)}
ForegroundActive={rgb(hl)}
ForegroundLink={rgb(hl)}
ForegroundVisited={rgb('#6a4fb0' if m=='Light' else '#b9a5f0')}
ForegroundNegative={rgb('#c22b32' if m=='Light' else '#ff8f8f')}
ForegroundNeutral={rgb('#9a6200' if m=='Light' else '#ffc93c')}
ForegroundPositive={rgb('#22744a' if m=='Light' else '#7fdcb0')}

"""
    w(f'usr/share/color-schemes/Meridian{m}.colors',f"[General]\nName=Meridian {m}\nColorScheme=Meridian{m}\n\n"
      +sec('Window',c['win'],c['alt'])+sec('View',c['view'],c['alt'])+sec('Button',c['btn'],c['alt'])
      +sec('Tooltip',c['view'],c['alt'])+sec('Header',c['win'],c['alt'])+sec('Complementary','#1e2228','#252a31','#eef1f5','#a5aebb','#7fb0f3')
      +sec('Selection',c['ac'],c['ac'],'#ffffff','#d6e5fb','#ffffff')
      +f"[WM]\nactiveBackground={rgb(c['win'])}\nactiveForeground={rgb(c['ink'])}\ninactiveBackground={rgb(c['win'])}\ninactiveForeground={rgb(c['mut'])}\nactiveBlend={rgb(c['win'])}\ninactiveBlend={rgb(c['win'])}\n\n[KDE]\ncontrast=4\n")
    # window frame (Aurorae): 12px rounded top corners, 1px outline
    A=f'usr/share/aurorae/themes/Meridian{m}/'
    def frame(pre,y):
        f=c['win'];l=c['line'];r=12;W=60
        g=lambda i,b:f'<g id="{pre}-{i}">{b}</g>'
        f=f+'" fill-opacity="'+glass if pre!='mask' else f
        return f'<g transform="translate(0 {y})">'+''.join([
         g('topleft',f'<path d="M0 {r}A{r} {r} 0 0 1 {r} 0V{r}z" fill="{f}"/><path d="M0 {r}A{r} {r} 0 0 1 {r} 0V1A{r-1} {r-1} 0 0 0 1 {r}z" fill="{l}"/><path d="M1 {r}A{r-1} {r-1} 0 0 1 {r} 1V2A{r-2} {r-2} 0 0 0 2 {r}z" fill="#fff" fill-opacity="{hi}"/>'),
         g('top',f'<rect x="{r}" y="0" width="{W}" height="{r}" fill="{f}"/><rect x="{r}" y="0" width="{W}" height="1" fill="{l}"/><rect x="{r}" y="1" width="{W}" height="1" fill="#fff" fill-opacity="{hi}"/>'),
         g('topright',f'<path d="M{r+W} 0a{r} {r} 0 0 1 {r} {r}h-{r}z" fill="{f}"/><path d="M{r+W} 0a{r} {r} 0 0 1 {r} {r}h-1a{r-1} {r-1} 0 0 0 -{r-1} -{r-1}z" fill="{l}"/><path d="M{r+W} 1a{r-1} {r-1} 0 0 1 {r-1} {r-1}h-1a{r-2} {r-2} 0 0 0 -{r-2} -{r-2}z" fill="#fff" fill-opacity="{hi}"/>'),
         g('left',f'<rect x="0" y="{r}" width="{r}" height="{W}" fill="{f}"/><rect x="0" y="{r}" width="1" height="{W}" fill="{l}"/>'),
         g('center',f'<rect x="{r}" y="{r}" width="{W}" height="{W}" fill="{f}"/>'),
         g('right',f'<rect x="{r+W}" y="{r}" width="{r}" height="{W}" fill="{f}"/><rect x="{2*r+W-1}" y="{r}" width="1" height="{W}" fill="{l}"/>'),
         g('bottomleft',f'<rect x="0" y="{r+W}" width="{r}" height="{r}" fill="{f}"/><path d="M0 {r+W}h1v{r-1}h{r-1}v1h-{r}z" fill="{l}"/>'),
         g('bottom',f'<rect x="{r}" y="{r+W}" width="{W}" height="{r}" fill="{f}"/><rect x="{r}" y="{2*r+W-1}" width="{W}" height="1" fill="{l}"/>'),
         g('bottomright',f'<rect x="{r+W}" y="{r+W}" width="{r}" height="{r}" fill="{f}"/><path d="M{2*r+W} {r+W}v{r}h-{r}v-1h{r-1}v-{r-1}z" fill="{l}"/>'),
        ])+'</g>'
    glass,hi=('.57','.16') if m=='Dark' else ('.57','.85')   # frosted: the window manager blurs what is behind the mask
    S='xmlns="http://www.w3.org/2000/svg"'
    for A,glass in ((f'usr/share/meridian/light-graphics/share/aurorae/themes/Meridian{m}/','1'),(A,glass)):   # nothing is blurred without 3D: solid there
        w(A+'decoration.svg',f'<svg {S} width="90" height="520">{frame("decoration",0)}{frame("decoration-inactive",100)}{frame("mask",400)}'
          +''.join(f'<g transform="translate(0 {200+i*60})"><rect id="{p}-center" width="50" height="50" fill="{c["win"]}" fill-opacity="{glass}"/></g>' for i,p in enumerate(['decoration-maximized','decoration-maximized-inactive']))+'</svg>')
    hov='#dce1e8' if m=='Light' else '#3b424d'; prs='#c6cdd7' if m=='Light' else '#4b5461'
    G={'close':'M7.200 7.200l7.600 7.600M14.800 7.200l-7.600 7.600','minimize':'M7 11.500h8','maximize':'M7.500 7.500h7v7h-7z','restore':'M7 9.500h5.500v5.500H7zM9.500 9.500V7H15v5.500h-2.500',
       'keepabove':'M7.500 13l3.500-3.500 3.500 3.500','keepbelow':'M7.500 9.500l3.500 3.500 3.500-3.500','alldesktops':'M11 7.500v7M7.500 11h7','help':'M9 9.500a2 2 0 1 1 2 2v1M11 14.500v.3','shade':'M7.500 11h7'}
    for n,d in G.items():
        def b(i,fill,col,x): return f'<g id="{i}-center" transform="translate({x} 0)"><rect width="22" height="22" fill="#000" fill-opacity="0"/>'+(f'<circle cx="11" cy="11" r="11" fill="{fill}"/>' if fill else '')+f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.400" stroke-linecap="round" stroke-linejoin="round"/></g>'
        h=('#d1343b','#ffffff') if n=='close' else (hov,c['ink'])
        w(A+n+'.svg',f'<svg {S} width="200" height="22">'+b('active',None,c['ink'],0)+b('hover',*h,30)+b('pressed','#a8262c' if n=='close' else prs,h[1],60)+b('inactive',None,c['dim'],90)+b('hover-inactive',*h,120)+b('deactivated',None,c['dim'],150)+'</svg>')
    w(A+'metadata.desktop',f'[Desktop Entry]\nName=Meridian {m}\nComment=Rounded frame with plain buttons\nX-KDE-PluginInfo-Author=Meridian OS\nX-KDE-PluginInfo-Name=Meridian{m}\nX-KDE-PluginInfo-Version=1.0\nX-KDE-PluginInfo-License=GPL-2.0\n')
    al=rgb(c['ink']);il=rgb(c['mut'])
    w(A+f'Meridian{m}rc',f"""[General]
ActiveTextColor={al},255
InactiveTextColor={il},255
UseTextShadow=false
TitleAlignment=Left
TitleVerticalAlignment=Center
LeftButtons=
RightButtons=IAX
Animation=120
Shadow=true
DecorationPosition=0

[Layout]
BorderLeft=1
BorderRight=1
BorderBottom=1
TitleEdgeTop=6
TitleEdgeBottom=6
TitleEdgeLeft=10
TitleEdgeRight=8
TitleEdgeTopMaximized=6
TitleEdgeBottomMaximized=6
TitleEdgeLeftMaximized=10
TitleEdgeRightMaximized=8
TitleBorderLeft=6
TitleBorderRight=6
TitleHeight=26
ButtonWidth=22
ButtonHeight=22
ButtonSpacing=6
ButtonMarginTop=2
ExplicitButtonSpacer=6
PaddingTop=0
PaddingBottom=0
PaddingLeft=0
PaddingRight=0
""")
    ic='Meridian' if m=='Light' else 'MeridianDark'
    w(f'usr/share/icons/{ic}/index.theme',f"[Icon Theme]\nName=Meridian {m}\nComment=Meridian app icons over Breeze\nInherits={'breeze' if m=='Light' else 'breeze-dark'},hicolor\nFollowsColorScheme=true\nDirectories=apps/scalable,places/scalable\n\n"
      +''.join(f"[{d}/scalable]\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\nContext={x}\n\n" for d,x in (('apps','Applications'),('places','Places'))))
    L=f'usr/share/plasma/look-and-feel/org.meridian.{m.lower()}/'
    w(L+'metadata.json',f'{{"KPlugin":{{"Id":"org.meridian.{m.lower()}","Name":"Meridian {m}","Description":"Mac and Windows habits on Linux","Version":"1.0","License":"GPL-2.0","Authors":[{{"Name":"Meridian OS"}}],"ServiceTypes":["Plasma/LookAndFeel"]}},"X-Plasma-APIVersion":"2","KPackageStructure":"Plasma/LookAndFeel"}}\n')
    w(L+'contents/defaults',f"""[kdeglobals][KDE]
widgetStyle=Meridian

[kdeglobals][General]
ColorScheme=Meridian{m}

[kdeglobals][Icons]
Theme={ic}

[plasmarc][Theme]
name=Meridian{'Day' if m=='Light' else 'Night'}

[Wallpaper]
Image=MeridianDawn

[kcminputrc][Mouse]
cursorTheme=meridian_cursors

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__Meridian{m}

[KSplash]
Theme=org.meridian.{m.lower()}
""")
    w(L+'contents/layouts/org.kde.plasma.desktop-layout.js','// First login: the even blend. meridian-mixer keeps the layouts.\nvar mix = 1;\n@LAYOUT@')
    w(L+'contents/splash/Splash.qml','''import QtQuick 2.15
// Continues the boot screen (plymouth/themes/meridian): same places, same dots.
Rectangle {
    id: root
    color: "#0b0f16"
    property int stage
    readonly property real u: Math.max(0.6, height / 1080)
    readonly property real mid: height * 0.42
    property real t: 0
    // fewer steps without working 3D graphics (see /usr/local/bin/ksplashqml)
    Timer { interval: root.GraphicsInfo.api === GraphicsInfo.Software ? 66 : 16; running: true; repeat: true; onTriggered: root.t = (Date.now() % 2000) / 2000 }
    Image { width: 320 * root.u; height: width; x: (root.width - width) / 2; y: root.mid - height / 2; source: "images/logo.svg"; sourceSize.width: width; sourceSize.height: height }
    Image { width: 280 * root.u; height: 55 * root.u; x: (root.width - width) / 2; y: root.mid + 135 * root.u; source: "images/name.png"; smooth: true; mipmap: true }
    Repeater {
        model: ["#35cff5", "#3b82f6", "#8b5cf6"]
        Rectangle {
            // each dot glides through the centre on its own line, largest at the ends
            readonly property real c: Math.cos(2 * Math.PI * (root.t - index / 6))
            readonly property real a: Math.PI / 2 - index * Math.PI * 2 / 3
            width: root.u * (3 + 16 * Math.abs(c)); height: width; radius: width / 2; color: modelData; antialiasing: true
            x: root.width / 2 + 28 * root.u * c * Math.cos(a) - width / 2
            y: root.mid + 280 * root.u + 28 * root.u * c * Math.sin(a) - width / 2
        }
    }
}
''')

