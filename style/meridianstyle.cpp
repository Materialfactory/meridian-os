// Buttons, menus, lists, tool bars and scroll bars of the Meridian themes, for every Qt program.
// Plain shapes drawn directly on top of Qt's own light styles, so programs start faster than with a style made of pictures.
#include <QtWidgets>
#include <QProxyStyle>
#include <QStylePlugin>

enum Look { W11, W10, W7, W98, W31, Mac, Ubuntu };

// The Default theme has shapes of its own and a dark mode: every grey below is then looked up in this table (how light it is -> colour)
static struct { bool own = false, dark = false; } now;
static QColor night(qreal l) {
    static const QPair<qreal, QRgb> t[] = {{0, 0xe8ecf2}, {.3, 0xd6dce6}, {.52, 0x8d97a6}, {.72, 0x5b6472}, {.89, 0x454c58}, {.93, 0x333943}, {.953, 0x1e2228}, {.98, 0x2a2f37}, {1, 0x363c47}};
    int i = 1; while (i < 8 && t[i].first < l) i++;
    const QColor a(t[i - 1].second), b(t[i].second); const qreal f = qBound(0., (l - t[i - 1].first) / (t[i].first - t[i - 1].first), 1.);
    return QColor::fromRgbF(a.redF() + (b.redF() - a.redF()) * f, a.greenF() + (b.greenF() - a.greenF()) * f, a.blueF() + (b.blueF() - a.blueF()) * f);
}
static QColor c(const char *s, int a = 255) {
    QColor q{QLatin1String(s)};
    if (now.own) {
        if (!qstrcmp(s, "#005fb8") || !qstrcmp(s, "#0067c0") || !qstrcmp(s, "#0078d7")) q = QColor(now.dark ? 0x4c8dff : 0x2650d0);
        else if (now.dark && q.hsvSaturationF() < .16) q = night(q.valueF());
    }
    q.setAlpha(a); return q;
}
static QColor ink(int a) { return now.own && now.dark ? QColor(255, 255, 255, qMin(255, a * 5 / 4)) : QColor(0, 0, 0, a); }
static QGradient down(const QRectF &r, std::initializer_list<QPair<qreal, QColor>> s, bool across = false) {
    QLinearGradient g(r.topLeft(), across ? r.topRight() : r.bottomLeft());
    for (auto &p : s) g.setColorAt(p.first, p.second);
    return g;
}
static QGradient glass(const QRectF &r, const char *a, const char *b, const char *d, const char *e, bool across = false) {
    return down(r, {{0, c(a)}, {.499, c(b)}, {.5, c(d)}, {1, c(e)}}, across);
}
struct Pen {   // a painter that tidies up after itself
    QPainter *p;
    explicit Pen(QPainter *q, bool smooth = true) : p(q) { p->save(); p->setRenderHint(QPainter::Antialiasing, smooth); }
    ~Pen() { p->restore(); }
    void box(const QRectF &r, qreal round, const QBrush &fill, const QColor &line = Qt::transparent, qreal w = 1) {
        p->setBrush(fill); if (now.own) round = round >= 3 ? round + 3 : round;
        if (line.alpha()) { p->setPen(QPen(line, w)); const qreal h = w / 2; p->drawRoundedRect(r.adjusted(h, h, -h, -h), round, round); }
        else { p->setPen(Qt::NoPen); p->drawRoundedRect(r, round, round); }
    }
    void disc(const QPointF &m, qreal r, const QBrush &fill, const QColor &line = Qt::transparent, qreal w = 1) {
        p->setBrush(fill); p->setPen(line.alpha() ? QPen(line, w) : QPen(Qt::NoPen)); p->drawEllipse(m, r - (line.alpha() ? w / 2 : 0), r - (line.alpha() ? w / 2 : 0));
    }
    void tick(const QRectF &r, const QColor &col, qreal w) {
        p->setPen(QPen(col, w, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin)); p->setBrush(Qt::NoBrush);
        const QPointF q[3] = {{r.x() + r.width() * .24, r.y() + r.height() * .52}, {r.x() + r.width() * .43, r.y() + r.height() * .71}, {r.x() + r.width() * .77, r.y() + r.height() * .31}};
        p->drawPolyline(q, 3);
    }
    void arrow(const QPointF &m, int way, qreal s, const QColor &col, bool solid) {   // 0 up, 1 right, 2 down, 3 left
        QPolygonF t; t << QPointF(-s, s / 2) << QPointF(0, -s / 2) << QPointF(s, s / 2);
        QTransform x; x.translate(m.x(), m.y()); x.rotate(way * 90); t = x.map(t);
        if (solid) { p->setPen(Qt::NoPen); p->setBrush(col); p->drawPolygon(t); }
        else { p->setPen(QPen(col, 1.2, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin)); p->setBrush(Qt::NoBrush); p->drawPolyline(t); }
    }
};

// Frosted glass: the window manager blurs what is behind a window, where it can. Asked for by name, so that programs without KDE's library do without
namespace frost {
    static QFunctionPointer find(const char *n) { static QLibrary l(QStringLiteral("KF5WindowSystem"), 5); return l.resolve(n); }
    static bool can() {
        typedef bool (*F)(int); static const F f = reinterpret_cast<F>(find("_ZN14KWindowEffects17isEffectAvailableENS_6EffectE"));
        // the themes of Meridian 2 use this style, too, and had no glass
        static const bool glass = QSettings(QStandardPaths::writableLocation(QStandardPaths::ConfigLocation) + QStringLiteral("/plasmarc"), QSettings::IniFormat).value(QStringLiteral("Theme/name"), QStringLiteral("MeridianPeak")).toString().startsWith(QLatin1String("MeridianPeak"));
        return now.own && glass && f && qApp && qApp->platformName() == QLatin1String("xcb") && f(7);   // KWindowEffects::BlurBehind
    }
    static void behind(QWidget *w, const QRegion &g = QRegion()) {
        typedef void (*F)(QWindow *, bool, const QRegion &); static const F f = reinterpret_cast<F>(find("_ZN14KWindowEffects16enableBlurBehindEP7QWindowbRK7QRegion"));
        if (f && w->windowHandle()) f(w->windowHandle(), true, g);
    }
    static bool pane(const QWidget *w) { return w && w->window()->property("meridianGlass").toBool(); }
    // programs that are known to look right this way
    static bool suits() {
        static const QString n = QCoreApplication::applicationName();
        static const bool b = QStringList{QStringLiteral("dolphin"), QStringLiteral("kwrite"), QStringLiteral("kcalc"), QStringLiteral("ark"), QStringLiteral("okular"), QStringLiteral("gwenview"), QStringLiteral("kolourpaint")}.contains(n)
            || (n.startsWith(QLatin1String("meridian-")) && n != QLatin1String("meridian-sierra-code"));
        return b;
    }
}

class MeridianStyle : public QProxyStyle {
    Look k;
    bool old() const { return k == W98 || k == W31; }
    bool round() const { return k == W11 || k == Mac || k == Ubuntu; }
    static bool files(const QWidget *w) { return w && qApp->applicationName() == QLatin1String("dolphin"); }
    QColor accent(const QStyleOption *) const {
        switch (k) { case W11: return c("#005fb8"); case W10: return c("#0078d7"); case Mac: return c("#0a7aff"); case Ubuntu: return c("#e95420"); default: return c("#3c7fb1"); }
    }
    static bool on(const QStyleOption *o, QStyle::StateFlag f) { return o->state & f; }

public:
    explicit MeridianStyle(Look l, bool own = false) : QProxyStyle(QStyleFactory::create(l == W98 || l == W31 ? QStringLiteral("Windows") : QStringLiteral("Fusion"))), k(l) { now.own = own; }

    // ---------------------------------------------------------------- whole windows
    using QProxyStyle::polish;
    using QProxyStyle::unpolish;
    // Programs keep the icons they have drawn, by name: after a change of theme an open file manager went on showing the old folders.
    // Every theme has a style of its own, so this is the moment to forget them; Meridian Mixer then announces the new icons once more
    void polish(QApplication *a) override {
        QPixmapCache::clear();
        QProxyStyle::polish(a);
        // Qt makes a window before its style hears of it, so a window that may become glass needs its alpha channel from the start
        if (frost::suits() && frost::can()) { QSurfaceFormat f = QSurfaceFormat::defaultFormat(); f.setAlphaBufferSize(8); QSurfaceFormat::setDefaultFormat(f); }
    }
    void unpolish(QApplication *a) override {
        QPixmapCache::clear();
        QProxyStyle::unpolish(a);
    }
    void polish(QWidget *w) override {
        QProxyStyle::polish(w);
        // KDE's Breeze style (themes Meridian 1.0 to 1.4) gives toolbars colours of their own, which would stay when the theme changes
        if (qobject_cast<QToolBar *>(w) || (w->parentWidget() && qobject_cast<QToolBar *>(w->parentWidget())) || w->inherits("KUrlNavigator") || w->inherits("KUrlNavigatorButtonBase")) if (w->testAttribute(Qt::WA_SetPalette)) w->setPalette(QPalette());
        if (qobject_cast<QMenu *>(w) && round()) { w->setAttribute(Qt::WA_TranslucentBackground); if (frost::can()) { w->setProperty("meridianGlass", true); w->installEventFilter(this); } }
        else if (w->isWindow() && (w->windowType() == Qt::Window || w->windowType() == Qt::Dialog) && (!w->windowHandle() || w->windowHandle()->format().alphaBufferSize() == 8) && !w->property("meridianGlass").toBool() && !(w->windowFlags() & Qt::FramelessWindowHint) && frost::suits() && frost::can()) {
            w->setAttribute(Qt::WA_TranslucentBackground); w->setProperty("meridianGlass", true);
            QPalette p = w->palette(); QColor q = p.color(QPalette::Window); q.setAlpha(0); p.setColor(QPalette::Window, q); w->setPalette(p);   // the glass is painted once, below
            w->installEventFilter(this);
        }
        if (qobject_cast<QAbstractButton *>(w) || qobject_cast<QComboBox *>(w) || qobject_cast<QScrollBar *>(w) || qobject_cast<QAbstractSlider *>(w) || qobject_cast<QTabBar *>(w)) w->setAttribute(Qt::WA_Hover);
        if (w->objectName() == QLatin1String("placesDock") && (k == W10 || k == W7)) { QPalette p = w->palette(); p.setColor(QPalette::Window, Qt::white); w->setPalette(p); w->setAutoFillBackground(true); }
        if (w->isWindow() && w->inherits("KMainWindow")) { w->installEventFilter(this); title(w); }
        if (w->inherits("KUrlNavigator") && files(w) && !w->property("meridian").toBool()) {
            w->setProperty("meridian", true);
            const int left = k == W98 || k == W31 ? 58 : k == Mac || k == Ubuntu ? 10 : 28;
            w->setContentsMargins(left, 0, k == Mac ? 0 : 4, 0);
            w->setMinimumHeight(k == W11 || k == Ubuntu ? 32 : k == W10 ? 28 : 26);
            w->installEventFilter(this);
        }
        if (auto *b = qobject_cast<QToolButton *>(w)) if (files(w) && b->defaultAction() && b->defaultAction()->objectName() == QLatin1String("toggle_search") && (k == W11 || k == W10 || k == W7 || k == Mac)) {
            b->setProperty("meridianSearch", true); b->setFixedSize(k == Mac ? 150 : 190, k == W11 ? 32 : k == W10 ? 28 : 26); b->setToolButtonStyle(Qt::ToolButtonIconOnly);
        }
    }
    // chosen files stand on pale blue in these systems, so their names stay dark
    bool pale() const { return k == W11 || k == W10 || k == W7; }
    void polish(QPalette &p) override {
        QProxyStyle::polish(p);
        now.dark = p.color(QPalette::Window).lightness() < 128;
        if (now.own) { if (qApp && qApp->applicationName() == QLatin1String("dolphin")) for (auto g : {QPalette::Active, QPalette::Inactive}) { p.setColor(g, QPalette::HighlightedText, p.color(g, QPalette::Text)); p.setColor(g, QPalette::Highlight, now.dark ? QColor(0x2b4a7c) : QColor(0xd3e0fb)); } }
        else if (pale() && qApp && qApp->applicationName() == QLatin1String("dolphin")) for (auto g : {QPalette::Active, QPalette::Inactive}) { p.setColor(g, QPalette::HighlightedText, p.color(g, QPalette::Text)); p.setColor(g, QPalette::Highlight, c("#cce8ff")); }
    }
    // what these programs were called there, in the window's title
    void title(QWidget *w) const {
        static const bool english = QLocale().language() == QLocale::English;
        const QString app = qApp->applicationName(), t = w->windowTitle();
        const bool win = k != Mac && k != Ubuntu && !now.own; QString n = t;
        if (app != QLatin1String("dolphin") && app != QLatin1String("konsole") && app != QLatin1String("kwrite") && !(win && english && app == QLatin1String("kolourpaint"))) return;
        QGuiApplication::setApplicationDisplayName(QLatin1String(""));   // else Qt adds the program's own name
        const int i = n.lastIndexOf(QStringLiteral(" \u2014 ")); if (i > 0) n = n.left(i);
        if (win && english) {
            if (n.isEmpty()) n = QStringLiteral("Untitled");
            const QString name = app == QLatin1String("kwrite") ? QStringLiteral(" - Notepad") : app == QLatin1String("kolourpaint") ? QStringLiteral(" - Paint") : QString();
            if (!name.isEmpty() && !n.endsWith(name)) n += name;
            if (app == QLatin1String("konsole")) n = QStringLiteral("Command Prompt");
        }
        if (n != t) w->setWindowTitle(n);
    }
    bool eventFilter(QObject *o, QEvent *e) override {
        if ((e->type() == QEvent::Show || e->type() == QEvent::Resize) && o->isWidgetType() && o->property("meridianGlass").toBool()) {
            auto *w = static_cast<QWidget *>(o); QRegion g;
            if (qobject_cast<QMenu *>(w)) { QPainterPath a; a.addRoundedRect(QRectF(w->rect()).adjusted(1, 1, -1, -1), 11, 11); g = QRegion(a.toFillPolygon().toPolygon()); }
            frost::behind(w, g);
        }
        if (e->type() == QEvent::Paint && o->isWidgetType() && o->property("meridianGlass").toBool() && !qobject_cast<QMenu *>(o)) {   // the milk in the glass, below all that the window draws
            QPainter p(static_cast<QWidget *>(o)); QColor g = qApp->palette().color(QPalette::Window); g.setAlphaF(now.dark ? .7 : .72);
            p.setCompositionMode(QPainter::CompositionMode_Source); p.fillRect(static_cast<QPaintEvent *>(e)->rect(), g);
        }
        if (e->type() == QEvent::WindowTitleChange) title(static_cast<QWidget *>(o));
        else if (e->type() == QEvent::Show && o->inherits("DolphinMainWindow")) {
            auto *m = static_cast<QMainWindow *>(o);
            if (k == W10) { auto *a = m->findChild<QToolBar *>(QStringLiteral("commandBar")), *b = m->findChild<QToolBar *>(QStringLiteral("mainToolBar")); if (a && b && m->toolBarArea(b) == Qt::TopToolBarArea && a->y() >= b->y()) { const bool v = a->isVisibleTo(m); m->insertToolBar(b, a); a->setVisible(v); } }   // the ribbon stands above the address
            for (const char *n : {k == W10 ? "mainToolBar" : "commandBar", "addressBar"}) if (auto *b = m->findChild<QToolBar *>(QLatin1String(n))) if (!m->toolBarBreak(b)) m->insertToolBarBreak(b);
            arrange(m);
        }
        else if (e->type() == QEvent::Show && !e->spontaneous() && qApp->applicationName() == QLatin1String("kwrite") && o->inherits("KMainWindow")) { if (auto *b = o->findChild<QToolBar *>(QStringLiteral("mainToolBar"))) b->hide(); }   // menus and a sheet, nothing else
        else if (e->type() == QEvent::Paint && o->inherits("KUrlNavigator")) address(static_cast<QWidget *>(o));
        return QProxyStyle::eventFilter(o, e);
    }
    // the panels that stood at the side of that file manager: once after a change of theme, later the user's own choice stays
    void arrange(QMainWindow *w) const {
        QSettings s(QStringLiteral("meridian"), QStringLiteral("files"));
        const QString want = now.own ? QStringLiteral("own") : QString::number(int(k));
        if (s.value(QStringLiteral("arranged")).toString() == want) return;
        s.setValue(QStringLiteral("arranged"), want);
        QTimer::singleShot(0, w, [this, w] {
            const auto docks = w->findChildren<QDockWidget *>();
            for (auto *d : docks) {
                if (d->objectName() == QLatin1String("placesDock")) d->setVisible(!old());
                if (d->objectName() == QLatin1String("foldersDock")) d->setVisible(k == W31);
                if (d->objectName() == QLatin1String("infoDock") || d->objectName() == QLatin1String("terminalDock")) d->setVisible(false);
            }
        });
    }
    void address(QWidget *w) const {
        QPainter q(w); QRectF r = w->rect();
        const bool hot = w->underMouse();
        if (old()) {
            q.setPen(w->palette().color(QPalette::WindowText)); q.drawText(QRect(6, 0, 50, w->height()), Qt::AlignVCenter, tr("Address"));
            QStyleOptionFrame f; f.initFrom(w); f.rect = w->rect().adjusted(54, 1, 0, -1); f.lineWidth = 2; f.state |= State_Sunken; q.fillRect(f.rect, w->palette().base());
            proxy()->drawPrimitive(PE_FrameLineEdit, &f, &q, nullptr);
            return;
        }
        { Pen p(&q);
          switch (k) {
            case W11: p.box(r, 4, hot ? c("#ffffff") : c("#fdfdfd"), c("#e3e3e3")); break;
            case W10: p.box(r, 0, c("#ffffff"), hot ? c("#a0a0a0") : c("#d9d9d9")); break;
            case W7: p.box(r, 1, down(r, {{0, c("#ffffff")}, {1, hot ? c("#ffffff") : c("#f4f8fc")}}), c("#8ba0bc")); break;
            case Ubuntu: p.box(r, 7, ink(hot ? 30 : 22)); break;
            default: if (hot) p.box(r, 6, ink(10));
          } }
        if (k == W11 || k == W10 || k == W7) QIcon::fromTheme(QStringLiteral("folder")).paint(&q, QRect(7, (w->height() - 16) / 2, 16, 16));
    }

    // ---------------------------------------------------------------- sizes and habits
    int pixelMetric(PixelMetric m, const QStyleOption *o, const QWidget *w) const override {
        switch (m) {
        case PM_ScrollBarExtent: return k == W11 || k == Mac || k == Ubuntu ? 12 : k == W98 || k == W31 ? 16 : 17;
        case PM_ScrollBarSliderMin: return old() ? QProxyStyle::pixelMetric(m, o, w) : 28;
        case PM_SliderThickness: case PM_SliderControlThickness: if (!old()) return 22; break;
        case PM_SliderLength: if (!old()) return k == W10 || k == W7 ? 10 : 18; break;
        case PM_IndicatorWidth: case PM_IndicatorHeight: case PM_ExclusiveIndicatorWidth: case PM_ExclusiveIndicatorHeight: return k == W11 || k == Ubuntu ? 18 : k == Mac ? 16 : 13;
        case PM_ButtonShiftHorizontal: case PM_ButtonShiftVertical: return old() ? 1 : 0;
        case PM_MenuPanelWidth: return round() ? 5 : k == W10 || k == W7 ? 2 : QProxyStyle::pixelMetric(m, o, w);
        case PM_MenuHMargin: case PM_MenuVMargin: if (!old()) return 0; break;
        case PM_ToolBarFrameWidth: return 1;
        case PM_ToolBarItemMargin: return k == W11 || k == Ubuntu || k == Mac ? 4 : 2;
        case PM_ToolBarItemSpacing: return old() ? 0 : 2;
        case PM_SmallIconSize: return 16;
        case PM_ToolBarIconSize: return old() || k == Ubuntu || k == W11 || k == W10 || k == Mac ? 16 : 22;
        case PM_TabBarTabVSpace: return k == W11 || k == Ubuntu ? 14 : QProxyStyle::pixelMetric(m, o, w);
        case PM_DefaultFrameWidth: return old() ? 2 : 1;
        default: break;
        }
        return QProxyStyle::pixelMetric(m, o, w);
    }
    int styleHint(StyleHint h, const QStyleOption *o, const QWidget *w, QStyleHintReturn *r) const override {
        switch (h) {
        case SH_ComboBox_Popup: return 0;
        case SH_EtchDisabledText: return old();
        case SH_Menu_SubMenuPopupDelay: return 120;
        case SH_ToolButton_PopupDelay: return 300;
        case SH_ItemView_ShowDecorationSelected: return !old();
        case SH_MenuBar_AltKeyNavigation: return k != Mac && k != Ubuntu;
        case SH_Menu_Mask: case SH_ToolTip_Mask: return 0;
        default: return QProxyStyle::styleHint(h, o, w, r);
        }
    }
    QSize sizeFromContents(ContentsType t, const QStyleOption *o, const QSize &in, const QWidget *w) const override {
        QSize s = QProxyStyle::sizeFromContents(t, o, in, w);
        if (old()) return s;
        switch (t) {
        case CT_MenuItem: if (auto *m = qstyleoption_cast<const QStyleOptionMenuItem *>(o)) { if (m->menuItemType != QStyleOptionMenuItem::Separator) s.setHeight(qMax(s.height(), k == W11 ? 30 : k == Ubuntu ? 30 : k == W10 ? 24 : 23)); else s.setHeight(k == W11 || k == Ubuntu || k == Mac ? 9 : 7); s.rwidth() += 14; } break;
        case CT_PushButton: s.setHeight(qMax(s.height(), k == W11 || k == Ubuntu ? 32 : k == Mac ? 24 : 24)); s.setWidth(qMax(s.width(), 76)); break;
        case CT_ComboBox: case CT_LineEdit: s.setHeight(qMax(s.height(), k == W11 || k == Ubuntu ? 32 : 24)); break;
        case CT_MenuBarItem: s += QSize(k == W11 || k == Ubuntu ? 8 : 4, k == W11 ? 6 : 2); break;
        case CT_ToolButton: if (w && qobject_cast<QToolBar *>(w->parentWidget())) s = s.expandedTo(k == W11 || k == Ubuntu ? QSize(32, 32) : QSize(26, 26)); break;
        default: break;
        }
        return s;
    }

    // ---------------------------------------------------------------- pieces
    void button(QPainter *q, const QRect &rc, const QStyleOption *o, bool main) const {
        Pen p(q); const QRectF r = rc;
        const bool hot = on(o, State_MouseOver) && on(o, State_Enabled), dn = on(o, State_Sunken) || on(o, State_On), en = on(o, State_Enabled);
        switch (k) {
        case W11:
            if (main && en) { p.box(r, 4, dn ? c("#337fc6") : hot ? c("#1a6fbf") : accent(o)); break; }
            p.box(r, 4, dn ? c("#f0f0f0") : hot ? c("#f6f6f6") : c("#fdfdfd"), c("#d4d4d4"));
            if (!dn && en) { q->setPen(c("#bdbdbd")); q->drawLine(QPointF(r.left() + 4, r.bottom() - .5), QPointF(r.right() - 4, r.bottom() - .5)); }
            break;
        case W10:
            p.box(r, 0, !en ? c("#cccccc") : dn ? c("#cce4f7") : hot ? c("#e5f1fb") : c("#e1e1e1"), !en ? c("#bfbfbf") : dn ? c("#005499") : hot || main ? c("#0078d7") : c("#adadad"), main && en && !dn ? 2 : 1);
            break;
        case W7: {
            const QColor edge = !en ? c("#adb2b5") : dn ? c("#2c628b") : hot || main ? c("#3c7fb1") : c("#707070");
            p.box(r, 3, !en ? QBrush(c("#f4f4f4")) : dn ? QBrush(glass(r, "#e5f4fc", "#c4e5f6", "#98d1ef", "#68b3db")) : hot ? QBrush(glass(r, "#eaf6fd", "#d9f0fc", "#bee6fd", "#a7d9f5")) : QBrush(glass(r, "#f2f2f2", "#ebebeb", "#dddddd", "#cfcfcf")), edge);
            p.box(r.adjusted(1, 1, -1, -1), 2, Qt::NoBrush, dn ? ink(40) : main ? c("#48d8fb", 200) : c("#ffffff", 200));
            break; }
        case Mac:
            if (main && en) p.box(r.adjusted(0, 0, 0, -1), 6, down(r, {{0, c("#3b95ff")}, {1, dn ? c("#0060d6") : c("#0a72f5")}}));
            else { p.box(r.translated(0, .5), 6, ink(28)); p.box(r.adjusted(.5, 0, -.5, -1), 5.5, dn ? c("#ebebeb") : c("#ffffff"), ink(18)); }
            break;
        default:
            if (main && en) p.box(r, 7, dn ? c("#c7461a") : hot ? c("#ee6a3b") : accent(o));
            else p.box(r, 7, ink(!en ? 10 : dn ? 58 : hot ? 34 : 22));
        }
    }
    void hover(QPainter *q, const QRect &rc, bool hot, bool dn, bool checked) const {   // a flat button on a bar
        if (!hot && !dn && !checked) return;
        Pen p(q); const QRectF r = rc;
        switch (k) {
        case W11: p.box(r, 4, ink(dn ? 10 : checked ? 14 : 12)); break;
        case W10: p.box(r, 0, dn ? c("#cce8ff") : checked && !hot ? c("#d9ecfb") : c("#e5f3ff"), dn || checked ? c("#99d1ff") : c("#e5f3ff")); break;
        case W7: p.box(r, 3, dn || checked ? QBrush(glass(r, "#dbe9f7", "#c9dcf0", "#b5cfe9", "#cfe2f4")) : QBrush(glass(r, "#fdfeff", "#eaf2fb", "#dbe8f6", "#eef5fc")), dn || checked ? c("#7a97ba") : c("#a5bdd8")); p.box(r.adjusted(1, 1, -1, -1), 2, Qt::NoBrush, c("#ffffff", 170)); break;
        case Mac: p.box(r, 6, ink(dn ? 36 : checked ? 26 : 14)); break;
        default: p.box(r, 7, ink(dn ? 46 : checked ? 32 : 18));
        }
    }
    void row(QPainter *q, const QRect &rc, const QStyleOption *o, bool sel, bool hot, bool active) const {   // a chosen or touched line of a list
        if (!sel && !hot) return;
        Pen p(q); const QRectF r = rc;
        const QColor h = o->palette.color(active ? QPalette::Active : QPalette::Inactive, QPalette::Highlight);
        switch (k) {
        case W11: p.box(r.adjusted(1, 1, -1, -1), 4, sel ? c("#0067c0", hot ? 58 : 46) : ink(12)); break;
        case W10: p.box(r, 0, sel ? (active ? c("#cce8ff") : c("#d9d9d9")) : c("#e5f3ff"), sel && hot ? c("#99d1ff") : QColor(Qt::transparent)); break;
        case W7:
            if (sel && !active) p.box(r, 3, down(r, {{0, c("#f8f8f8")}, {1, c("#e5e5e5")}}), c("#d9d9d9"));
            else p.box(r, 3, sel ? QBrush(down(r, {{0, c("#dcebfd")}, {1, c("#c1dcfc")}})) : QBrush(down(r, {{0, c("#fafbfd")}, {1, c("#ebf3fd")}})), sel ? c("#7da2ce") : c("#b8d6fb"));
            p.box(r.adjusted(1, 1, -1, -1), 2, Qt::NoBrush, c("#ffffff", 150)); break;
        default: p.box(r.adjusted(1, 1, -1, -1), k == Mac ? 6 : 7, sel ? h : ink(14));
        }
    }
    void field(QPainter *q, const QRect &rc, const QStyleOption *o) const {
        Pen p(q); const QRectF r = rc; const bool foc = on(o, State_HasFocus), en = on(o, State_Enabled), hot = on(o, State_MouseOver);
        const QColor base = en ? o->palette.color(QPalette::Base) : o->palette.color(QPalette::Window);
        switch (k) {
        case W11:
            if (now.own) { p.box(r, 4, base, foc ? accent(o) : c("#d4d4d4"), foc ? 2 : 1); break; }
            p.box(r, 4, base, c("#dcdcdc"));
            q->setPen(QPen(foc ? accent(o) : c("#8c8c8c"), foc ? 2 : 1)); q->drawLine(QPointF(r.left() + 3, r.bottom() - (foc ? 1 : .5)), QPointF(r.right() - 3, r.bottom() - (foc ? 1 : .5))); break;
        case W10: p.box(r, 0, base, !en ? c("#cccccc") : foc ? accent(o) : hot ? c("#171717") : c("#7a7a7a")); break;
        case W7: p.box(r, 1, base, foc ? c("#5794bf") : hot ? c("#7eb4ea") : c("#c3c7cf")); if (!foc) { q->setPen(c("#abadb3")); q->drawLine(QPointF(r.left() + 1, r.top() + .5), QPointF(r.right() - 1, r.top() + .5)); } break;
        case Mac: if (foc) p.box(r, 6, c("#0a7aff", 110)); p.box(r.adjusted(2, 2, -2, -2), 4.5, base, ink(foc ? 20 : 45)); break;
        default: p.box(r, 7, ink(20)); if (foc) p.box(r, 7, Qt::NoBrush, c("#e95420", 170), 2);
        }
    }

    void drawPrimitive(PrimitiveElement e, const QStyleOption *o, QPainter *q, const QWidget *w) const override {
        if (old()) {
            // the file manager's lists: dark blue, never see-through
            if (e == PE_PanelItemViewItem) if (auto *v = qstyleoption_cast<const QStyleOptionViewItem *>(o)) { if (v->state & State_Selected) q->fillRect(v->rect, c("#000080")); else if (v->backgroundBrush.style() != Qt::NoBrush) q->fillRect(v->rect, v->backgroundBrush); return; }
            return QProxyStyle::drawPrimitive(e, o, q, w);
        }
        const bool en = on(o, State_Enabled), hot = on(o, State_MouseOver) && en, dn = on(o, State_Sunken);
        switch (e) {
        case PE_PanelButtonCommand: { auto *b = qstyleoption_cast<const QStyleOptionButton *>(o); if (b && (b->features & QStyleOptionButton::Flat) && !dn && !on(o, State_On)) { hover(q, o->rect, hot, false, false); return; } button(q, o->rect, o, b && ((b->features & QStyleOptionButton::DefaultButton) || (k == W11 && on(o, State_On)))); return; }
        case PE_FrameDefaultButton: return;
        case PE_PanelButtonBevel: button(q, o->rect, o, false); return;
        case PE_PanelButtonTool: if (!on(o, State_AutoRaise) && !(w && qobject_cast<const QToolBar *>(w->parentWidget())) && !hot && !dn && !on(o, State_On)) { button(q, o->rect, o, false); return; } hover(q, o->rect, hot, dn, on(o, State_On)); return;
        case PE_FrameButtonTool: return;
        case PE_FrameFocusRect: if (!on(o, State_KeyboardFocusChange) || files(qApp->activeWindow())) return; { Pen p(q); p.box(o->rect, round() ? 5 : 0, Qt::NoBrush, round() ? accent(o) : ink(110), round() ? 1.5 : 1); } return;
        case PE_IndicatorCheckBox: case PE_IndicatorItemViewItemCheck: {
            Pen p(q); QRectF r = o->rect; const bool yes = on(o, State_On), half = on(o, State_NoChange); const bool full = k == W11 || k == Mac || k == Ubuntu;
            const qreal s = qMin(r.width(), r.height()); r = QRectF(r.center().x() - s / 2, r.center().y() - s / 2, s, s);
            if (full) {
                const qreal rd = k == Mac ? 3.5 : k == W11 ? 4 : 5;
                if (yes || half) p.box(r, rd, en ? (dn || hot ? accent(o).lighter(112) : accent(o)) : c("#b8b8b8")); else p.box(r, rd, k == Ubuntu ? QBrush(ink(hot ? 24 : 12)) : QBrush(dn ? c("#e8e8e8") : c("#ffffff")), k == W11 ? c("#858585") : ink(k == Mac ? 50 : 60), k == Ubuntu ? 1.5 : 1);
                if (yes) p.tick(r, Qt::white, k == Mac ? 1.8 : 1.7);
            } else {
                p.box(r, 0, k == W7 ? QBrush(dn ? c("#c2e4f6") : hot ? c("#dff2fd") : c("#f6f6f6")) : QBrush(dn ? c("#cce4f7") : c("#ffffff")), !en ? c("#b1b1b1") : hot || dn ? c(k == W7 ? "#3c7fb1" : "#0078d7") : c(k == W7 ? "#8e8f8f" : "#333333"));
                if (yes) p.tick(r, !en ? c("#a0a0a0") : k == W7 ? c("#31497f") : hot ? c("#0078d7") : c("#212121"), k == W7 ? 2.1 : 1.5);
            }
            if (half) { q->setPen(QPen(full ? QColor(Qt::white) : c("#212121"), 2)); q->drawLine(QPointF(r.left() + s * .28, r.center().y()), QPointF(r.right() - s * .28, r.center().y())); }
            return; }
        case PE_IndicatorRadioButton: {
            Pen p(q); const QRectF r = o->rect; const QPointF m = r.center(); const qreal s = qMin(r.width(), r.height()) / 2; const bool yes = on(o, State_On);
            if (k == W11 || k == Mac || k == Ubuntu) { if (yes) { p.disc(m, s, en ? accent(o) : c("#b8b8b8")); p.disc(m, s * (hot ? .52 : .44), Qt::white); } else p.disc(m, s, dn ? c("#e8e8e8") : k == Ubuntu ? ink(12) : c("#ffffff"), k == W11 ? c("#858585") : ink(60), k == Ubuntu ? 1.5 : 1); }
            else { p.disc(m, s, k == W7 ? c("#f4f4f4") : c("#ffffff"), hot || dn ? accent(o) : c(k == W7 ? "#8e8f8f" : "#333333")); if (yes) p.disc(m, s * .5, k == W7 ? QBrush(down(r, {{0, c("#8fd3f2")}, {1, c("#1b4f7c")}})) : QBrush(hot ? accent(o) : c("#333333"))); }
            return; }
        case PE_PanelLineEdit: if (auto *f = qstyleoption_cast<const QStyleOptionFrame *>(o)) { if (f->lineWidth <= 0) break; field(q, o->rect, o); return; } break;
        case PE_FrameLineEdit: { QStyleOption n(*o); field(q, o->rect, &n); return; }
        case PE_PanelItemViewItem: if (auto *v = qstyleoption_cast<const QStyleOptionViewItem *>(o)) {
            if (v->backgroundBrush.style() != Qt::NoBrush) q->fillRect(v->rect, v->backgroundBrush);
            QRect r = v->rect; const bool all = v->showDecorationSelected;
            if (round() && all && v->viewItemPosition != QStyleOptionViewItem::OnlyOne && v->viewItemPosition != QStyleOptionViewItem::Invalid) {   // one shape over all columns
                q->save(); q->setClipRect(r);
                if (v->viewItemPosition != QStyleOptionViewItem::Beginning) r.setLeft(r.left() - 12);
                if (v->viewItemPosition != QStyleOptionViewItem::End) r.setRight(r.right() + 12);
                row(q, r, o, on(o, State_Selected), hot, on(o, State_Active)); q->restore(); return;
            }
            row(q, r, o, on(o, State_Selected), hot, on(o, State_Active)); return; } break;
        case PE_PanelItemViewRow: if (auto *v = qstyleoption_cast<const QStyleOptionViewItem *>(o)) if (v->features & QStyleOptionViewItem::Alternate) q->fillRect(o->rect, o->palette.brush(QPalette::AlternateBase)); return;
        case PE_FrameMenu: return;
        case PE_PanelMenu: {
            Pen p(q); const QRectF r = o->rect;
            if (frost::pane(w) && k == W11) { p.box(r, 8, c("#fafafa", now.dark ? 150 : 160), ink(30)); p.box(r.adjusted(1, 1, -1, -1), 7, down(r, {{0, QColor(255, 255, 255, now.dark ? 18 : 70)}, {.3, QColor(255, 255, 255, 0)}}), QColor(255, 255, 255, now.dark ? 46 : 190)); }
            else if (k == W11) p.box(r, 8, c("#fafafa"), ink(38)); else if (k == Mac) p.box(r, 7, c("#f3f3f3"), ink(45)); else if (k == Ubuntu) p.box(r, 12, c("#ffffff"), ink(30));
            else { p.box(r, 0, k == W10 ? c("#f2f2f2") : c("#f0f0f0"), k == W10 ? c("#a0a0a0") : c("#979797")); if (k == W7) { q->setRenderHint(QPainter::Antialiasing, false); q->setPen(c("#e2e3e3")); q->drawLine(o->rect.left() + 29, o->rect.top() + 2, o->rect.left() + 29, o->rect.bottom() - 2); q->setPen(Qt::white); q->drawLine(o->rect.left() + 30, o->rect.top() + 2, o->rect.left() + 30, o->rect.bottom() - 2); } }
            return; }
        case PE_Frame: case PE_FrameWindow: if (e == PE_Frame) {
            if (files(w)) return;
            Pen p(q); p.box(o->rect, k == W11 || k == Ubuntu ? 4 : 0, Qt::NoBrush, k == W7 ? c("#a5acb5") : k == W10 ? c("#c8c8c8") : ink(32)); return; } break;
        case PE_FrameTabWidget: { Pen p(q); p.box(o->rect, k == W11 ? 6 : k == Mac || k == Ubuntu ? 8 : 0, k == W11 ? c("#fbfbfb") : k == Mac ? ink(8) : k == Ubuntu ? c("#ffffff", 150) : c("#ffffff"), k == W7 ? c("#898c95") : k == W10 ? c("#dcdcdc") : ink(22)); return; }
        case PE_FrameTabBarBase: if (k == W10 || k == W7) { q->setPen(c(k == W7 ? "#898c95" : "#d9d9d9")); q->drawLine(o->rect.bottomLeft(), o->rect.bottomRight()); } return;
        case PE_FrameStatusBarItem: return;
        case PE_IndicatorToolBarSeparator: { q->setPen(k == W7 ? c("#b9c9dd") : ink(k == W10 ? 45 : 26)); const QRect r = o->rect; if (on(o, State_Horizontal)) q->drawLine(r.center().x(), r.top() + 5, r.center().x(), r.bottom() - 5); else q->drawLine(r.left() + 5, r.center().y(), r.right() - 5, r.center().y()); return; }
        case PE_IndicatorBranch: if (on(o, State_Children)) { Pen p(q); const bool open = on(o, State_Open); p.arrow(QRectF(o->rect).center(), open ? 2 : 1, k == W7 ? 4 : 3.6, k == W7 ? c(open ? "#404040" : "#9a9a9a") : hot ? accent(o) : c("#6a6a6a"), k == W7); } return;
        case PE_IndicatorArrowDown: case PE_IndicatorArrowUp: case PE_IndicatorArrowLeft: case PE_IndicatorArrowRight: {
            QPointF m = QRectF(o->rect).center();
            if (auto *b = qobject_cast<const QToolButton *>(w)) if (e == PE_IndicatorArrowDown && b->menu()) { if (b->popupMode() == QToolButton::DelayedPopup) return; if (b->toolButtonStyle() != Qt::ToolButtonTextUnderIcon) m = QPointF(b->width() - 6, b->height() / 2. + 1); }
            Pen p(q); p.arrow(m, e == PE_IndicatorArrowUp ? 0 : e == PE_IndicatorArrowRight ? 1 : e == PE_IndicatorArrowDown ? 2 : 3, k == W7 ? 3.4 : 3.2, en ? o->palette.color(QPalette::ButtonText) : c("#a6a6a6"), k == W7); return; }
        case PE_PanelTipLabel: { Pen p(q); p.box(o->rect, 0, k == W7 ? QBrush(down(o->rect, {{0, c("#ffffff")}, {1, c("#e4e5f0")}})) : QBrush(o->palette.color(QPalette::ToolTipBase)), k == W7 ? c("#767676") : ink(70)); return; }
        default: break;
        }
        QProxyStyle::drawPrimitive(e, o, q, w);
    }

    void bar(QPainter *q, const QRect &r, const QWidget *w) const {   // the ground of tool bars and menu bars
        const bool command = w && w->objectName() == QLatin1String("commandBar");
        if (frost::pane(w)) { if (command) { q->setPen(ink(20)); q->drawLine(r.bottomLeft(), r.bottomRight()); } return; }
        switch (k) {
        case W11: q->fillRect(r, command ? c("#fbfbfb") : c("#f3f3f3")); if (command) { q->setPen(c("#e5e5e5")); q->drawLine(r.bottomLeft(), r.bottomRight()); } break;
        case W10: q->fillRect(r, command ? c("#f5f6f7") : c("#ffffff")); if (command) { q->setPen(c("#dadbdc")); q->drawLine(r.bottomLeft(), r.bottomRight()); } break;
        case W7:
            if (command) { q->fillRect(r, down(r, {{0, c("#fafcff")}, {.5, c("#e6eefa")}, {.501, c("#dce7f5")}, {1, c("#e0eaf7")}})); q->setPen(c("#a5b7ce")); q->drawLine(r.bottomLeft(), r.bottomRight()); q->setPen(c("#c5d4e6")); q->drawLine(r.topLeft(), r.topRight()); }
            else if (files(w) && qobject_cast<const QToolBar *>(w)) q->fillRect(r, down(r, {{0, c("#c3d6ea")}, {1, c("#dbe7f4")}}));   // the glass reaches down to the address
            else q->fillRect(r, c("#f1f5fb"));
            break;
        default: q->fillRect(r, w ? w->palette().color(QPalette::Window) : Qt::white); if (w && qobject_cast<const QToolBar *>(w)) { q->setPen(ink(28)); q->drawLine(r.bottomLeft(), r.bottomRight()); }
        }
    }
    void drawControl(ControlElement e, const QStyleOption *o, QPainter *q, const QWidget *w) const override {
        if (old()) {
            if (e == CE_ToolBar) { q->fillRect(o->rect, o->palette.window()); q->setPen(o->palette.color(QPalette::Dark)); q->drawLine(o->rect.bottomLeft() - QPoint(0, 1), o->rect.bottomRight() - QPoint(0, 1)); q->setPen(o->palette.color(QPalette::Light)); q->drawLine(o->rect.bottomLeft(), o->rect.bottomRight()); return; }
            return QProxyStyle::drawControl(e, o, q, w);
        }
        const bool en = on(o, State_Enabled), hot = on(o, State_MouseOver) && en, dn = on(o, State_Sunken), sel = on(o, State_Selected);
        switch (e) {
        case CE_PushButtonLabel: if (auto *b = qstyleoption_cast<const QStyleOptionButton *>(o)) if (((b->features & QStyleOptionButton::DefaultButton) || (on(o, State_On) && k == W11)) && en && round()) { QStyleOptionButton n(*b); n.palette.setColor(QPalette::ButtonText, Qt::white); QProxyStyle::drawControl(e, &n, q, w); return; } break;
        case CE_ItemViewItem: if (auto *v = qstyleoption_cast<const QStyleOptionViewItem *>(o)) if (pale() && sel) { QStyleOptionViewItem n(*v); for (auto g : {QPalette::Active, QPalette::Inactive}) n.palette.setColor(g, QPalette::HighlightedText, v->palette.color(g, QPalette::Text)); QProxyStyle::drawControl(e, &n, q, w); return; } break;
        case CE_ToolBar: bar(q, o->rect, w); return;
        case CE_MenuBarEmptyArea: bar(q, o->rect, w); return;
        case CE_MenuBarItem: if (auto *m = qstyleoption_cast<const QStyleOptionMenuItem *>(o)) {
            bar(q, m->rect, w); const bool blue = k == W10 && files(w) && m->rect.x() < 14;   // "File" was a blue tab there
            if (blue) q->fillRect(m->rect, sel ? c("#298ce1") : c("#1979ca")); else if (sel) hover(q, m->rect.adjusted(1, 1, -1, -1), true, dn, false);
            QPalette pal = m->palette; if (blue) pal.setColor(QPalette::ButtonText, Qt::white);
            proxy()->drawItemText(q, m->rect, Qt::AlignCenter | Qt::TextShowMnemonic | Qt::TextDontClip | Qt::TextSingleLine, pal, en, m->text, QPalette::ButtonText); return; } break;
        case CE_MenuItem: if (auto *m = qstyleoption_cast<const QStyleOptionMenuItem *>(o)) {
            if (m->menuItemType == QStyleOptionMenuItem::Separator && m->text.isEmpty()) { q->setPen(k == W7 ? c("#e0e0e0") : ink(28)); const int y = m->rect.center().y(), l = k == W7 ? 31 : k == W10 ? 28 : k == Mac ? 9 : -5; q->drawLine(m->rect.left() + l, y, m->rect.right() + (k == Mac ? -9 : round() ? 5 : 0), y); return; }
            QStyleOptionMenuItem n(*m); n.state &= ~State_Selected;
            if (sel && en) {
                Pen p(q); const QRectF r = m->rect;
                switch (k) {
                case W11: p.box(r.adjusted(0, 1, 0, -1), 4, ink(14)); break;
                case W10: p.box(r, 0, c("#91c9f7")); break;
                case W7: p.box(r.adjusted(1, 0, -1, 0), 3, down(r, {{0, c("#f3f7fc")}, {1, c("#dbe8f8")}}), c("#aecff7")); break;
                case Mac: p.box(r, 5, accent(o)); n.palette.setColor(QPalette::Text, Qt::white); n.palette.setColor(QPalette::ButtonText, Qt::white); n.palette.setColor(QPalette::WindowText, Qt::white); break;
                default: p.box(r, 7, ink(18));
                }
            }
            QProxyStyle::drawControl(e, &n, q, w); return; } break;
        case CE_TabBarTabShape: if (auto *t = qstyleoption_cast<const QStyleOptionTab *>(o)) {
            if (t->shape != QTabBar::RoundedNorth) break;
            Pen p(q); QRectF r = t->rect;
            switch (k) {
            case W11: if (sel) { p.box(r.adjusted(2, 2, -2, 5), 7, c("#fbfbfb"), ink(18)); q->setPen(QPen(accent(o), 3, Qt::SolidLine, Qt::RoundCap)); q->drawLine(QPointF(r.center().x() - 9, r.bottom() - 2.5), QPointF(r.center().x() + 9, r.bottom() - 2.5)); } else if (hot) p.box(r.adjusted(3, 3, -3, -3), 5, ink(10)); break;
            case W10: q->setClipRect(r); if (!sel) r.setTop(r.top() + 2); p.box(r.adjusted(0, 0, 1, sel ? 3 : 0), 0, sel ? c("#ffffff") : hot ? c("#d8eaf9") : c("#f0f0f0"), c("#d9d9d9")); break;
            case W7: q->setClipRect(r); if (!sel) r.setTop(r.top() + 2); p.box(r.adjusted(0, 0, 1, sel ? 5 : 3), 2, sel ? QBrush(c("#ffffff")) : hot ? QBrush(glass(r, "#eaf6fd", "#d9f0fc", "#bee6fd", "#a7d9f5")) : QBrush(glass(r, "#f2f2f2", "#ebebeb", "#dddddd", "#cfcfcf")), c("#898c95")); break;
            case Mac: p.box(r.adjusted(0, 3, 0, -3), 0, ink(16)); if (sel) { p.box(r.adjusted(2, 5, -2, -4), 5, ink(40)); p.box(r.adjusted(2, 5, -2, -5), 5, c("#ffffff")); } break;
            default: if (sel || hot) p.box(r.adjusted(2, 3, -2, -3), 7, ink(sel ? 28 : 14));
            }
            return; } break;
        case CE_ProgressBarGroove: if (auto *b = qstyleoption_cast<const QStyleOptionProgressBar *>(o)) { Pen p(q); QRectF r = track(b); p.box(r, k == W10 ? 0 : 3, k == W10 ? QBrush(c("#e6e6e6")) : k == W7 ? QBrush(glass(r, "#fbfbfb", "#eeeeee", "#dadada", "#e6e6e6")) : QBrush(ink(28)), k == W10 ? c("#bcbcbc") : k == W7 ? c("#b2b2b2") : QColor(Qt::transparent)); return; } break;
        case CE_ProgressBarContents: if (auto *b = qstyleoption_cast<const QStyleOptionProgressBar *>(o)) {
            if (b->orientation != Qt::Horizontal) break;
            QRectF r = track(b); if (k == W10 || k == W7) r.adjust(1, 1, -1, -1);
            const qint64 span = qint64(b->maximum) - b->minimum; Pen p(q);
            if (span <= 0) { const int t = QTime::currentTime().msecsSinceStartOfDay() % 1600; const qreal x = r.left() + r.width() * (t / 1600. * 1.3 - .3); QPainterPath cl; cl.addRoundedRect(r, 2, 2); q->setClipPath(cl); r = QRectF(x, r.top(), r.width() * .3, r.height()); if (w) QTimer::singleShot(40, const_cast<QWidget *>(w), SLOT(update())); }
            else { const qreal f = r.width() * (b->progress - b->minimum) / span; if (f <= 0) return; if (b->invertedAppearance != (b->direction == Qt::RightToLeft)) r.setLeft(r.right() - f); else r.setWidth(f); }
            p.box(r, k == W10 ? 0 : k == W7 ? 2 : r.height() / 2, k == W10 ? QBrush(c("#06b025")) : k == W7 ? QBrush(glass(r, "#cdffcd", "#9cee9c", "#00d328", "#57e36d")) : QBrush(accent(o))); return; } break;
        case CE_ProgressBarLabel: if (auto *b = qstyleoption_cast<const QStyleOptionProgressBar *>(o)) if (round() && b->textVisible) { QRect r = b->rect.adjusted(0, 0, 0, -7); if (r.height() >= 10) proxy()->drawItemText(q, r, Qt::AlignCenter | Qt::TextSingleLine, b->palette, en, b->text, QPalette::WindowText); return; } break;
        case CE_HeaderSection: { const QRect r = o->rect; q->fillRect(r, hot && (k == W10 || k == W11) ? c("#d9ebf9") : k == W7 && hot ? QBrush(glass(r, "#f3fbff", "#e3f6ff", "#bde9fd", "#b1e2fb")) : k == W7 ? QBrush(down(r, {{0, c("#ffffff")}, {.5, c("#ffffff")}, {1, c("#f3f5f8")}})) : QBrush(o->palette.color(QPalette::Base))); q->setPen(ink(k == Mac || k == Ubuntu ? 20 : 26)); q->drawLine(r.right(), r.top() + (k == W7 ? 0 : 4), r.right(), r.bottom() - (k == W7 ? 0 : 4)); if (k != W10 && k != W11) q->drawLine(r.bottomLeft(), r.bottomRight()); return; }
        case CE_HeaderEmptyArea: q->fillRect(o->rect, o->palette.base()); return;
        case CE_RubberBand: { Pen p(q); const QColor a = c("#0078d7"); p.box(o->rect, k == W11 ? 2 : 0, QColor(a.red(), a.green(), a.blue(), 70), a); return; }
        default: break;
        }
        QProxyStyle::drawControl(e, o, q, w);
    }
    QRectF track(const QStyleOptionProgressBar *b) const {
        QRectF r = b->rect; if (!round()) return r;
        if (b->textVisible && r.height() >= 16) return QRectF(r.x(), r.bottom() - 5, r.width(), 4);
        const qreal h = qMin<qreal>(r.height(), 5); return QRectF(r.x(), r.center().y() - h / 2, r.width(), h);
    }

    // ---------------------------------------------------------------- scroll bars, sliders, boxes to choose from
    QRect subControlRect(ComplexControl cc, const QStyleOptionComplex *o, SubControl s, const QWidget *w) const override {
        if (cc == CC_ScrollBar && !old()) if (auto *b = qstyleoption_cast<const QStyleOptionSlider *>(o)) {
            const bool hz = b->orientation == Qt::Horizontal; const QRect r = b->rect; const int wide = hz ? r.height() : r.width(), len = hz ? r.width() : r.height();
            const int end = k == W10 || k == W7 ? qMin(wide, len / 2 - 4) : 0, room = qMax(0, len - 2 * end);
            const qint64 range = qint64(b->maximum) - b->minimum; int bar = room; if (range > 0) bar = qBound(qMin(28, room), int(room * qint64(b->pageStep) / (range + b->pageStep)), room);
            const int at = end + sliderPositionFromValue(b->minimum, b->maximum, b->sliderPosition, room - bar, b->upsideDown);
            int from = 0, size = 0;
            switch (s) {
            case SC_ScrollBarSubLine: from = 0; size = end; break;
            case SC_ScrollBarAddLine: from = len - end; size = end; break;
            case SC_ScrollBarSubPage: from = end; size = at - end; break;
            case SC_ScrollBarAddPage: from = at + bar; size = len - end - from; break;
            case SC_ScrollBarGroove: from = end; size = room; break;
            case SC_ScrollBarSlider: from = at; size = bar; break;
            default: return QRect();
            }
            return visualRect(b->direction, r, hz ? QRect(r.x() + from, r.y(), size, wide) : QRect(r.x(), r.y() + from, wide, size));
        }
        return QProxyStyle::subControlRect(cc, o, s, w);
    }
    QRect subElementRect(SubElement e, const QStyleOption *o, const QWidget *w) const override {
        QRect r = QProxyStyle::subElementRect(e, o, w);
        if (e == SE_LineEditContents && !old() && k != W7) if (auto *f = qstyleoption_cast<const QStyleOptionFrame *>(o)) if (f->lineWidth > 0) r.adjust(k == W10 ? 1 : 6, 0, k == W10 ? -1 : -4, 0);
        return r;
    }
    void drawComplexControl(ComplexControl cc, const QStyleOptionComplex *o, QPainter *q, const QWidget *w) const override {
        if (cc == CC_ToolButton && w && w->property("meridianSearch").toBool()) {   // looks like the search field it opens
            QStyleOption f(*o); f.state &= ~(State_HasFocus | State_MouseOver); const QRect r = w->rect(); Pen p(q);
            if (k == W11) p.box(r, 4, c("#fdfdfd"), c("#e3e3e3")); else if (k == Mac) p.box(r, 6, ink(14), ink(16)); else p.box(r, k == W7 ? 1 : 0, c("#ffffff"), k == W7 ? c("#8ba0bc") : c("#d9d9d9"));
            const int d = 16; const QRect icon = k == Mac ? QRect(7, (r.height() - d) / 2, d, d) : QRect(r.width() - d - 8, (r.height() - d) / 2, d, d);
            QIcon::fromTheme(QStringLiteral("edit-find"), QIcon::fromTheme(QStringLiteral("search"))).paint(q, icon);
            q->setPen(c("#707070")); QFont ft = w->font(); ft.setItalic(k == W7); q->setFont(ft); q->drawText(QRect(k == Mac ? 28 : 10, 0, r.width() - 40, r.height()), Qt::AlignVCenter, QCoreApplication::translate("MeridianStyle", "Search"));
            return;
        }
        if (old()) return QProxyStyle::drawComplexControl(cc, o, q, w);
        const bool en = on(o, State_Enabled);
        if (cc == CC_ScrollBar) if (auto *b = qstyleoption_cast<const QStyleOptionSlider *>(o)) {
            const bool hz = b->orientation == Qt::Horizontal, over = on(o, State_MouseOver); const QRectF all = o->rect; auto part = [&](SubControl s) { return QRectF(subControlRect(cc, o, s, w)); };
            const QRectF h = part(SC_ScrollBarSlider); const bool grab = on(o, State_Sunken) && (o->activeSubControls & SC_ScrollBarSlider), near = over && (o->activeSubControls & SC_ScrollBarSlider), any = b->maximum > b->minimum;
            Pen p(q);
            if (k == W10 || k == W7) {
                q->fillRect(all, k == W10 ? QBrush(c("#f0f0f0")) : QBrush(down(all, {{0, c("#e3e3e3")}, {.2, c("#ececec")}, {1, c("#f2f2f2")}}, !hz)));
                for (int i = 0; i < 2; i++) { const SubControl s = i ? SC_ScrollBarAddLine : SC_ScrollBarSubLine; const QRectF r = part(s); const bool hit = over && (o->activeSubControls & s), press = hit && on(o, State_Sunken);
                    if (k == W10) { if (hit) q->fillRect(r, press ? c("#606060") : c("#dadada")); p.arrow(r.center(), (hz ? 3 : 0) + (i ? (hz ? -2 : 2) : 0), 3.4, press ? c("#ffffff") : any ? c("#505050") : c("#bfbfbf"), false); }
                    else { if (hit) p.box(r.adjusted(1, 1, -1, -1), 2, press ? QBrush(glass(r, "#cfeefc", "#a9dcf6", "#7fc8ee", "#6dbbe4", !hz)) : QBrush(glass(r, "#e9f7fe", "#d5effc", "#b7e2fa", "#a8d8f3", !hz)), c("#3c7fb1")); p.arrow(r.center(), (hz ? 3 : 0) + (i ? (hz ? -2 : 2) : 0), 3.4, any ? c("#4a4f57") : c("#b8bcc2"), true); } }
                if (any) {
                    if (k == W10) q->fillRect(h, grab ? c("#606060") : near ? c("#a6a6a6") : c("#cdcdcd"));
                    else { const QRectF r = hz ? h.adjusted(0, 1, 0, -1) : h.adjusted(1, 0, -1, 0); p.box(r, 2, grab ? QBrush(glass(r, "#d3f1fd", "#aedff7", "#83cbf0", "#6dbde6", !hz)) : near ? QBrush(glass(r, "#e9f7fe", "#d5effc", "#b7e2fa", "#a8d8f3", !hz)) : QBrush(glass(r, "#f7f7f7", "#ebebec", "#d9dadc", "#c4c5c9", !hz)), grab || near ? c("#3c7fb1") : c("#979797"));
                        if ((hz ? r.width() : r.height()) > 20) for (int i = -1; i < 2; i++) { const QPointF m = r.center() + (hz ? QPointF(i * 3, 0) : QPointF(0, i * 3)); q->setPen(c("#707780")); const QPointF d = hz ? QPointF(0, 3.5) : QPointF(3.5, 0); q->drawLine(m - d, m + d); } }
                }
                return;
            }
            if (!(w && qobject_cast<const QAbstractScrollArea *>(w->parentWidget() ? w->parentWidget()->parentWidget() : nullptr))) {} else q->fillRect(all, o->palette.base());
            if (any) { const qreal t = over || grab ? (k == Mac ? 8 : 6) : (k == Mac ? 7 : k == W11 ? 3 : 5); QRectF r = hz ? QRectF(h.x() + 2, h.center().y() - t / 2, h.width() - 4, t) : QRectF(h.center().x() - t / 2, h.y() + 2, t, h.height() - 4); p.box(r, t / 2, ink(grab ? 160 : near ? 140 : k == Mac ? 70 : 110)); }
            return;
        }
        if (cc == CC_Slider) if (auto *b = qstyleoption_cast<const QStyleOptionSlider *>(o)) {
            const bool hz = b->orientation == Qt::Horizontal; const QRectF g = QProxyStyle::subControlRect(cc, o, SC_SliderGroove, w), h = QProxyStyle::subControlRect(cc, o, SC_SliderHandle, w); const QPointF m = h.center();
            const bool hot = en && on(o, State_MouseOver), dn = on(o, State_Sunken); Pen p(q); const qreal t = k == W10 ? 2 : 4;
            QRectF l = hz ? QRectF(g.left(), m.y() - t / 2, g.width(), t) : QRectF(m.x() - t / 2, g.top(), t, g.height());
            if (b->tickPosition != QSlider::NoTicks) { QStyleOptionSlider n(*b); n.subControls = SC_SliderTickmarks; QProxyStyle::drawComplexControl(cc, &n, q, w); }
            p.box(l, k == W10 ? 0 : 2, k == W7 ? c("#e7eaea") : k == W10 ? c("#9b9b9b") : ink(k == W11 ? 110 : 40), k == W7 ? c("#b4b8bb") : QColor(Qt::transparent));
            if (k != W7 && en) { QRectF f = l; if (hz) { if (b->upsideDown) f.setLeft(m.x()); else f.setRight(m.x()); } else { if (b->upsideDown) f.setBottom(m.y()); else f.setTop(m.y()); } if (k != W10) p.box(f, 2, accent(o)); }
            switch (k) {
            case W11: p.disc(m, 10, c("#ffffff"), ink(36)); p.disc(m, dn ? 4.4 : hot ? 6.4 : 5.4, en ? accent(o) : c("#b0b0b0")); break;
            case W10: { const QRectF r = hz ? QRectF(m.x() - 4, m.y() - 9, 8, 18) : QRectF(m.x() - 9, m.y() - 4, 18, 8); q->fillRect(r, !en ? c("#cccccc") : dn ? c("#cccccc") : hot ? c("#171717") : accent(o)); break; }
            case W7: { const QRectF r = hz ? QRectF(m.x() - 5, m.y() - 9, 10, 18) : QRectF(m.x() - 9, m.y() - 5, 18, 10); p.box(r, 2, hot || dn ? QBrush(glass(r, "#eaf6fd", "#d9f0fc", "#bee6fd", "#a7d9f5")) : QBrush(glass(r, "#f7f7f7", "#ebebeb", "#dddddd", "#cfcfcf")), hot || dn ? c("#3c7fb1") : c("#707070")); break; }
            default: p.disc(m + QPointF(0, .8), 9.4, ink(40)); p.disc(m, 9, dn ? c("#f0f0f0") : c("#ffffff"), ink(26));
            }
            return;
        }
        if (cc == CC_ComboBox) if (auto *b = qstyleoption_cast<const QStyleOptionComboBox *>(o)) {
            if (b->editable) { QStyleOption n(*o); field(q, o->rect, &n); } else { QStyleOption n(*o); if (k == W10 || k == W7) n.state &= ~State_HasFocus; button(q, o->rect, &n, false); }
            const QRectF r = subControlRect(cc, o, SC_ComboBoxArrow, w); Pen p(q);
            if (k == Mac && !b->editable) { const QRectF a(r.center().x() - 8, r.center().y() - 8, 16, 16); p.box(a, 4, en ? accent(o) : c("#c0c0c0")); p.arrow(a.center() - QPointF(0, 3), 0, 2.6, Qt::white, false); p.arrow(a.center() + QPointF(0, 3), 2, 2.6, Qt::white, false); }
            else p.arrow(r.center(), 2, k == W7 ? 3.4 : 3.8, en ? c("#4a4a4a") : c("#a6a6a6"), k == W7);
            return;
        }
        QProxyStyle::drawComplexControl(cc, o, q, w);
    }
};

class MeridianStylePlugin : public QStylePlugin {
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QStyleFactoryInterface_iid FILE "meridianstyle.json")
public:
    QStyle *create(const QString &key) override {
        const QString n = key.toLower();
        const QPair<const char *, Look> all[] = {{"meridian11", W11}, {"meridian10", W10}, {"meridian7", W7}, {"meridian98", W98}, {"meridian31", W31}, {"meridianmac", Mac}, {"meridianubuntu", Ubuntu}};
        if (n == QLatin1String("meridian")) return new MeridianStyle(W11, true);
        for (auto &a : all) if (n == QLatin1String(a.first)) return new MeridianStyle(a.second);
        return nullptr;
    }
};
#include "meridianstyle.moc"
