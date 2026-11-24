# -*- coding: utf-8 -*-
# Icon task, remaining rounds in one pass (user approved "all at once"):
#   1. badge/level icons: kSvg[11] Material -> staged icons/ set (same indices)
#   2. new named symbol registry (13 paths) + Renderer::DrawSymbol
#   3. calendar nav glyphs -> chevron.left / chevron.right / plus
#   4. clipboard buttons -> pin(/fill), star(/fill), ellipsis; link card -> link
#   5. chat: history/new buttons -> clock / arrow.clockwise; send -> arrow.up,
#      streaming stop -> stop.fill
# Media transport stays hand-built (morphing icons); its Segoe branch is dead code.
import io, math, re

CPP = "DynamicIsland (1).cpp"

BADGES = [
    ("volume_up",        "icons/speaker.wave.2.fill.svg"),
    ("volume_off",       "icons/speaker.slash.fill.svg"),
    ("brightness",       "icons/sun.max.fill.svg"),
    ("clipboard",        "icons/list.clipboard.fill.svg"),
    ("notification",     "icons/bell.fill.svg"),
    ("keyboard",         "icons/keyboard.svg"),
    ("battery_low",      "icons/battery.25percent.svg"),
    ("timer",            "icons/clock-countdown-fill.svg"),
    ("device_usb",       "icons/cable.connector.svg"),
    ("bluetooth",        "icons/bluetooth-fill.svg"),
    ("do_not_disturb",   "icons/moon.fill.svg"),
]

SYMS = [
    ("chevron.left",     "icons/chevron.left.svg"),
    ("chevron.right",    "icons/chevron.right.svg"),
    ("plus",             "icons/plus.svg"),
    ("link",             "icons/link.svg"),
    ("pin",              "icons/pin.svg"),
    ("pin.fill",         "icons/pin.fill.svg"),
    ("star",             "icons/star.svg"),
    ("star.fill",        "icons/star.fill.svg"),
    ("ellipsis",         "icons/ellipsis.svg"),
    ("clock",            "icons/clock.svg"),
    ("arrow.clockwise",  "icons/arrow.clockwise.svg"),
    ("arrow.up",         "icons/arrow.up.svg"),
    ("stop.fill",        "icons/stop.fill.svg"),
]

# ---------------- path machinery (same as mkicons_dock.py) ----------------
TOK = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])|([-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?)")

def tokenize(d):
    toks = []
    for m in TOK.finditer(d):
        if m.group(1): toks.append(("cmd", m.group(1)))
        else: toks.append(("num", float(m.group(2))))
    return toks

def arc_to_cubics(x0, y0, rx, ry, phi_deg, fa, fs, x1, y1):
    if rx == 0 or ry == 0 or (x0 == x1 and y0 == y1):
        return [((x0, y0), (x1, y1), (x1, y1))]
    rx, ry = abs(rx), abs(ry)
    phi = math.radians(phi_deg % 360.0)
    dx2, dy2 = (x0 - x1) / 2.0, (y0 - y1) / 2.0
    cosP, sinP = math.cos(phi), math.sin(phi)
    x1p =  cosP * dx2 + sinP * dy2
    y1p = -sinP * dx2 + cosP * dy2
    lam = (x1p * x1p) / (rx * rx) + (y1p * y1p) / (ry * ry)
    if lam > 1.0:
        s = math.sqrt(lam); rx *= s; ry *= s
    num = rx*rx*ry*ry - rx*rx*y1p*y1p - ry*ry*x1p*x1p
    den = rx*rx*y1p*y1p + ry*ry*x1p*x1p
    if den == 0:
        return [((x0, y0), (x1, y1), (x1, y1))]
    co = math.sqrt(max(0.0, num / den))
    if fa == fs: co = -co
    cxp =  co * rx * y1p / ry
    cyp = -co * ry * x1p / rx
    cx = cosP * cxp - sinP * cyp + (x0 + x1) / 2.0
    cy = sinP * cxp + cosP * cyp + (y0 + y1) / 2.0
    def ang(ux, uy, vx, vy):
        dot = ux*vx + uy*vy
        n = math.hypot(ux, uy) * math.hypot(vx, vy)
        a = math.acos(max(-1.0, min(1.0, dot / n)))
        if ux*vy - uy*vx < 0: a = -a
        return a
    th0 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dth = ang((x1p - cxp) / rx, (y1p - cyp) / ry,
              (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dth > 0: dth -= 2 * math.pi
    elif fs and dth < 0: dth += 2 * math.pi
    nseg = max(1, int(math.ceil(abs(dth) / (math.pi / 2.0) - 1e-9)))
    de = dth / nseg
    k = 4.0 / 3.0 * math.tan(de / 4.0)
    out = []
    th = th0
    for _ in range(nseg):
        cos0, sin0 = math.cos(th), math.sin(th)
        cos1, sin1 = math.cos(th + de), math.sin(th + de)
        def pt(a, b):
            return (cosP * (rx * a) - sinP * (ry * b) + cx,
                    sinP * (rx * a) + cosP * (ry * b) + cy)
        out.append((pt(cos0 - k * sin0, sin0 + k * cos0),
                    pt(cos1 + k * sin1, sin1 - k * cos1),
                    pt(cos1, sin1)))
        th += de
    return out

def fmt(v):
    s = "%.2f" % v
    s = s.rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"

def convert(svg_path):
    s = io.open(svg_path, encoding="utf-8").read()
    mw = re.search(r"width='([\d.]+)px'", s)
    mh = re.search(r"height='([\d.]+)px'", s)
    if mw and mh:
        W, H = float(mw.group(1)), float(mh.group(1))
    else:
        vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s)
        assert vb, "no canvas size in " + svg_path
        W, H = float(vb.group(1)), float(vb.group(2))
    flip = "scale(1,-1)" in s
    dm = re.search(r'\bd="([^"]+)"' if 'd="' in s else r"\bd='([^']+)'", s, re.S)
    assert dm, "no path in " + svg_path
    toks = tokenize(dm.group(1))
    k = 960.0 / max(W, H)
    def tx(x, y):
        if flip: y = H - y
        return ((x - W / 2.0) * k + 480.0, (y - H / 2.0) * k - 480.0)
    out = []
    cx = cy = sx = sy = 0.0
    lcx = lcy = lqx = lqy = 0.0
    cmd = None
    prevQ = prevC = False
    i = 0
    def nums(i, n):
        v = []
        for _ in range(n):
            assert i < len(toks) and toks[i][0] == "num", "num expected at %d in %s" % (i, svg_path)
            v.append(toks[i][1]); i += 1
        return v, i
    while i < len(toks):
        kind, val = toks[i]
        if kind == "cmd":
            cmd = val; i += 1
            if cmd in "Zz":
                out.append("Z"); cx, cy = sx, sy
                prevQ = prevC = False
                continue
        assert cmd, "path must start with a command: " + svg_path
        rel = cmd.islower()
        C = cmd.upper()
        if C == "M":
            (v, i) = nums(i, 2)
            x = v[0] + cx if rel else v[0]
            y = v[1] + cy if rel else v[1]
            X, Y = tx(x, y)
            out.append("M%s %s" % (fmt(X), fmt(Y)))
            cx, cy, sx, sy = x, y, x, y
            cmd = "l" if rel else "L"
            prevQ = prevC = False
        elif C == "L":
            (v, i) = nums(i, 2)
            x = v[0] + cx if rel else v[0]
            y = v[1] + cy if rel else v[1]
            X, Y = tx(x, y)
            out.append("L%s %s" % (fmt(X), fmt(Y)))
            cx, cy = x, y
            prevQ = prevC = False
        elif C == "H":
            (v, i) = nums(i, 1)
            x = v[0] + cx if rel else v[0]
            X, Y = tx(x, cy)
            out.append("L%s %s" % (fmt(X), fmt(Y)))
            cx = x
            prevQ = prevC = False
        elif C == "V":
            (v, i) = nums(i, 1)
            y = v[0] + cy if rel else v[0]
            X, Y = tx(cx, y)
            out.append("L%s %s" % (fmt(X), fmt(Y)))
            cy = y
            prevQ = prevC = False
        elif C == "Q":
            (v, i) = nums(i, 4)
            x1 = v[0] + cx if rel else v[0]
            y1 = v[1] + cy if rel else v[1]
            x = v[2] + cx if rel else v[2]
            y = v[3] + cy if rel else v[3]
            X1, Y1 = tx(x1, y1); X, Y = tx(x, y)
            out.append("Q%s %s %s %s" % (fmt(X1), fmt(Y1), fmt(X), fmt(Y)))
            lqx, lqy, cx, cy = x1, y1, x, y
            prevQ, prevC = True, False
        elif C == "T":
            (v, i) = nums(i, 2)
            ux, uy = (2 * cx - lqx, 2 * cy - lqy) if prevQ else (cx, cy)
            x = v[0] + cx if rel else v[0]
            y = v[1] + cy if rel else v[1]
            X1, Y1 = tx(ux, uy); X, Y = tx(x, y)
            out.append("Q%s %s %s %s" % (fmt(X1), fmt(Y1), fmt(X), fmt(Y)))
            lqx, lqy, cx, cy = ux, uy, x, y
            prevQ, prevC = True, False
        elif C == "C":
            (v, i) = nums(i, 6)
            x1 = v[0] + cx if rel else v[0]
            y1 = v[1] + cy if rel else v[1]
            x2 = v[2] + cx if rel else v[2]
            y2 = v[3] + cy if rel else v[3]
            x = v[4] + cx if rel else v[4]
            y = v[5] + cy if rel else v[5]
            X1, Y1 = tx(x1, y1); X2, Y2 = tx(x2, y2); X, Y = tx(x, y)
            out.append("C%s %s %s %s %s %s" % (fmt(X1), fmt(Y1), fmt(X2), fmt(Y2), fmt(X), fmt(Y)))
            lcx, lcy, cx, cy = x2, y2, x, y
            prevQ, prevC = False, True
        elif C == "S":
            (v, i) = nums(i, 4)
            ux, uy = (2 * cx - lcx, 2 * cy - lcy) if prevC else (cx, cy)
            x2 = v[0] + cx if rel else v[0]
            y2 = v[1] + cy if rel else v[1]
            x = v[2] + cx if rel else v[2]
            y = v[3] + cy if rel else v[3]
            X1, Y1 = tx(ux, uy); X2, Y2 = tx(x2, y2); X, Y = tx(x, y)
            out.append("C%s %s %s %s %s %s" % (fmt(X1), fmt(Y1), fmt(X2), fmt(Y2), fmt(X), fmt(Y)))
            lcx, lcy, cx, cy = x2, y2, x, y
            prevQ, prevC = False, True
        elif C == "A":
            (v, i) = nums(i, 7)
            rx, ry, rot, fa, fs, x, y = v
            ax = x + cx if rel else x
            ay = y + cy if rel else y
            if flip:
                fs = 1 - fs
                rot = -rot
            x0t, y0t = tx(cx, cy)
            for p1, p2, p3 in arc_to_cubics(x0t, y0t, rx * k, ry * k, rot,
                                            int(fa) != 0, int(fs) != 0,
                                            *tx(ax, ay)):
                out.append("C%s %s %s %s %s %s" %
                           (fmt(p1[0]), fmt(p1[1]), fmt(p2[0]), fmt(p2[1]),
                            fmt(p3[0]), fmt(p3[1])))
            cx, cy = ax, ay
            prevQ = prevC = False
        else:
            raise AssertionError("unhandled cmd %r in %s" % (cmd, svg_path))
    d = "".join(out)
    assert len(d) > 40 and d[0] == "M", "bad output: " + svg_path
    assert not re.search(r"[Aa]", d), "arc leaked into output: " + svg_path
    vals = [float(t) for t in re.findall(r"-?\d+\.?\d*", d)]
    xs = vals[0::2]; ys = vals[1::2]
    assert min(xs) >= -1 and max(xs) <= 961, "x out of box in %s" % svg_path
    assert min(ys) >= -961 and max(ys) <= 1, "y out of box in %s" % svg_path
    return d

# ---------------- patch the cpp ----------------
src = io.open(CPP, encoding="utf-8", newline="").read()
lines = src.split("\n")

def find_one(needle):
    hits = [i for i, l in enumerate(lines) if needle in l]
    assert len(hits) == 1, "marker %r found %d times: %s" % (needle, len(hits), needle[:60])
    return hits[0]

def replace_span(a, b, new_lines):
    lines[a:b + 1] = new_lines

# ---- 1. badge/level icons ----
start = find_one("        static const char* const kSvg[11] = {")
end = start
while lines[end].rstrip() != "        };":
    end += 1
new_block = ["        static const char* const kSvg[11] = {"]
for name, f in BADGES:
    d = convert(f)
    print("badge %-14s %6d chars" % (name, len(d)))
    new_block.append("            // %s" % name)
    new_block.append('            "%s",' % d)
new_block.append("        };")
replace_span(start, end, new_block)

i = find_one("    // Volume / brightness glyphs: Material Symbols Rounded filled paths (960 box),")
assert "parsed like the dock icons but filled with NONZERO" in lines[i + 1]
lines[i] = "    // Volume / brightness + alert badge glyphs, from the staged icons/ set"
lines[i + 1] = "    // (ICON-LIST.txt), pre-normalized into the 960 box by mkicons_ui.py."

# ---- 2. named symbol registry, inserted before PublishDockGeometry ----
sym_entries = []
for name, f in SYMS:
    d = convert(f)
    print("sym   %-14s %6d chars" % (name, len(d)))
    sym_entries.append((name, d))

reg = []
reg.append("    // Named UI symbols shared by the calendar, clipboard and chat surfaces")
reg.append("    // (ICON-LIST.txt). Paths come from the staged icons/ set, normalized")
reg.append("    // into the same 960-box as the dock glyphs by mkicons_ui.py.")
reg.append("    enum {")
reg.append("        SymChevronLeft = 0, SymChevronRight, SymPlus, SymLink, SymPin, SymPinFill,")
reg.append("        SymStar, SymStarFill, SymEllipsis, SymClock, SymRestart, SymArrowUp,")
reg.append("        SymStopFill, kSymCount")
reg.append("    };")
reg.append("    ComPtr<ID2D1PathGeometry> symGeom_[kSymCount];")
reg.append("    bool symsBuilt_ = false;")
reg.append("")
reg.append("    void BuildSymbolGeometries() {")
reg.append("        static const char* const kSymSvg[kSymCount] = {")
for name, d in sym_entries:
    reg.append("            // %s" % name)
    reg.append('            "%s",' % d)
reg.append("        };")
reg.append("        if (!d2dFactory_) return;")
reg.append("        for (int idx = 0; idx < kSymCount; ++idx) {")
reg.append("            ComPtr<ID2D1PathGeometry> g;")
reg.append("            if (FAILED(d2dFactory_->CreatePathGeometry(&g)) || !g) continue;")
reg.append("            ComPtr<ID2D1GeometrySink> sink;")
reg.append("            if (FAILED(g->Open(&sink)) || !sink) continue;")
reg.append("            sink->SetFillMode(D2D1_FILL_MODE_WINDING);")
reg.append("            const char* p = kSymSvg[idx];")
reg.append("            float cx = 0, cy = 0, sx = 0, sy = 0, lcx = 0, lcy = 0, lqx = 0, lqy = 0;")
reg.append("            char cmd = 0, prevC = 0;")
reg.append("            bool fig = false;")
reg.append("            auto skip = [&]() { while (*p == ' ' || *p == ',' || *p == '\\t' || *p == '\\r' || *p == '\\n') ++p; };")
reg.append("            auto num = [&](float& v) -> bool {")
reg.append("                skip();")
reg.append("                char* e = nullptr;")
reg.append("                double d = strtod(p, &e);")
reg.append("                if (e == p) return false;")
reg.append("                v = static_cast<float>(d); p = e; return true;")
reg.append("            };")
reg.append("            auto isCmd = [](char ch) -> bool {")
reg.append("                return ch != '\\0' && strchr(\"MmLlHhVvCcSsQqTtZz\", ch) != nullptr;")
reg.append("            };")
reg.append("            auto closeFig = [&]() { if (fig) { sink->EndFigure(D2D1_FIGURE_END_CLOSED); fig = false; } };")
reg.append("            while (*p) {")
reg.append("                skip();")
reg.append("                if (!*p) break;")
reg.append("                if (isCmd(*p)) { cmd = *p; ++p; }")
reg.append("                if (!cmd) break;")
reg.append("                const bool rel = (cmd >= 'a' && cmd <= 'z');")
reg.append("                const char C = rel ? static_cast<char>(cmd - 32) : cmd;")
reg.append("                if (C == 'M') {")
reg.append("                    float x, y; if (!(num(x) && num(y))) break;")
reg.append("                    if (rel) { x += cx; y += cy; }")
reg.append("                    closeFig();")
reg.append("                    sink->BeginFigure(D2D1::Point2F(x, y), D2D1_FIGURE_BEGIN_FILLED);")
reg.append("                    fig = true; cx = x; cy = y; sx = x; sy = y;")
reg.append("                    cmd = rel ? 'l' : 'L';")
reg.append("                } else if (C == 'L') {")
reg.append("                    float x, y; if (!(num(x) && num(y))) break;")
reg.append("                    if (rel) { x += cx; y += cy; }")
reg.append("                    sink->AddLine(D2D1::Point2F(x, y)); cx = x; cy = y;")
reg.append("                } else if (C == 'H') {")
reg.append("                    float x; if (!num(x)) break; if (rel) x += cx;")
reg.append("                    sink->AddLine(D2D1::Point2F(x, cy)); cx = x;")
reg.append("                } else if (C == 'V') {")
reg.append("                    float y; if (!num(y)) break; if (rel) y += cy;")
reg.append("                    sink->AddLine(D2D1::Point2F(cx, y)); cy = y;")
reg.append("                } else if (C == 'C') {")
reg.append("                    float x1, y1, x2, y2, x, y;")
reg.append("                    if (!(num(x1) && num(y1) && num(x2) && num(y2) && num(x) && num(y))) break;")
reg.append("                    if (rel) { x1 += cx; y1 += cy; x2 += cx; y2 += cy; x += cx; y += cy; }")
reg.append("                    sink->AddBezier(D2D1::BezierSegment(D2D1::Point2F(x1, y1), D2D1::Point2F(x2, y2),")
reg.append("                                                        D2D1::Point2F(x, y)));")
reg.append("                    lcx = x2; lcy = y2; cx = x; cy = y;")
reg.append("                } else if (C == 'S') {")
reg.append("                    float x2, y2, x, y;")
reg.append("                    if (!(num(x2) && num(y2) && num(x) && num(y))) break;")
reg.append("                    if (rel) { x2 += cx; y2 += cy; x += cx; y += cy; }")
reg.append("                    const bool sm = (prevC == 'C' || prevC == 'S');")
reg.append("                    const float x1 = sm ? 2 * cx - lcx : cx;")
reg.append("                    const float y1 = sm ? 2 * cy - lcy : cy;")
reg.append("                    sink->AddBezier(D2D1::BezierSegment(D2D1::Point2F(x1, y1), D2D1::Point2F(x2, y2),")
reg.append("                                                        D2D1::Point2F(x, y)));")
reg.append("                    lcx = x2; lcy = y2; cx = x; cy = y;")
reg.append("                } else if (C == 'Q') {")
reg.append("                    float x1, y1, x, y;")
reg.append("                    if (!(num(x1) && num(y1) && num(x) && num(y))) break;")
reg.append("                    if (rel) { x1 += cx; y1 += cy; x += cx; y += cy; }")
reg.append("                    sink->AddQuadraticBezier(D2D1::QuadraticBezierSegment(D2D1::Point2F(x1, y1),")
reg.append("                                                          D2D1::Point2F(x, y)));")
reg.append("                    lqx = x1; lqy = y1; cx = x; cy = y;")
reg.append("                } else if (C == 'T') {")
reg.append("                    float x, y; if (!(num(x) && num(y))) break;")
reg.append("                    if (rel) { x += cx; y += cy; }")
reg.append("                    const bool sm = (prevC == 'Q' || prevC == 'T');")
reg.append("                    const float x1 = sm ? 2 * cx - lqx : cx;")
reg.append("                    const float y1 = sm ? 2 * cy - lqy : cy;")
reg.append("                    sink->AddQuadraticBezier(D2D1::QuadraticBezierSegment(D2D1::Point2F(x1, y1),")
reg.append("                                                          D2D1::Point2F(x, y)));")
reg.append("                    lqx = x1; lqy = y1; cx = x; cy = y;")
reg.append("                } else if (C == 'Z') {")
reg.append("                    closeFig(); cx = sx; cy = sy;")
reg.append("                } else {")
reg.append("                    break;  // unsupported command: stop parsing this path")
reg.append("                }")
reg.append("                prevC = C;")
reg.append("            }")
reg.append("            closeFig();")
reg.append("            if (FAILED(sink->Close())) { symGeom_[idx].Reset(); continue; }")
reg.append("            symGeom_[idx] = g;")
reg.append("        }")
reg.append("    }")
reg.append("")
reg.append("    // Draws one named symbol, scaled about `c` to fit the `s` box.")
reg.append("    void DrawSymbol(D2D1_POINT_2F c, float s, int sym, ID2D1Brush* brush) {")
reg.append("        if (!brush || sym < 0 || sym >= kSymCount) return;")
reg.append("        if (!symsBuilt_) { BuildSymbolGeometries(); symsBuilt_ = true; }")
reg.append("        ID2D1Geometry* g = symGeom_[sym].Get();")
reg.append("        if (!g) return;")
reg.append("        const float sc = s / 960.0f;")
reg.append("        D2D1_MATRIX_3X2_F old;")
reg.append("        target_->GetTransform(&old);")
reg.append("        const D2D1_MATRIX_3X2_F m = D2D1::Matrix3x2F::Scale(sc, sc) *")
reg.append("            D2D1::Matrix3x2F::Translation(c.x - 480.0f * sc, c.y + 480.0f * sc);")
reg.append("        target_->SetTransform(m * old);")
reg.append("        target_->FillGeometry(g, brush);")
reg.append("        target_->SetTransform(old);")
reg.append("    }")
reg.append("")

anchor = find_one("    void PublishDockGeometry(D2D1_RECT_F rect) {")
lines[anchor:anchor] = reg

# ---- 3. calendar nav buttons ----
a = find_one("        auto drawNavBtn = [&](float x, const wchar_t* glyph) {")
b = find_one('        drawNavBtn(addX, L"\\xE710");   // add (+)')
assert b > a
replace_span(a, b, [
    "        auto drawNavBtn = [&](float x, int sym) {",
    "            const D2D1_RECT_F b = D2D1::RectF(x, btnY, x + btn, btnY + btn);",
    "            DrawCard(b, 7.0f * scale);",
    "            if (ID2D1SolidColorBrush* gb =",
    "                    AcquireBrush(WithAlpha(material_.textSecondary, 0.9f * settingsOpacity_))) {",
    "                DrawSymbol(D2D1::Point2F(x + btn * 0.5f, btnY + btn * 0.5f), btn * 0.46f, sym, gb);",
    "            }",
    "        };",
    "        drawNavBtn(prevX, SymChevronLeft);",
    "        drawNavBtn(nextX, SymChevronRight);",
    "        drawNavBtn(addX, SymPlus);",
])

# ---- 4. clipboard card buttons ----
a = find_one("            auto drawBtn = [&](float x, const wchar_t* glyph, const D2D1_COLOR_F& color, bool filled) {")
b = find_one('            drawBtn(menuX, L"\\xE712", onDarkFill ? btnOnColor : WithAlpha(material_.textSecondary, 0.8f * settingsOpacity_), false);')
assert b > a
replace_span(a, b, [
    "            auto drawBtn = [&](float x, int sym, const D2D1_COLOR_F& color, bool filled) {",
    "                const D2D1_RECT_F b = D2D1::RectF(x, btnY, x + btn, btnY + btn);",
    "                if (filled) {",
    "                    target_->FillRoundedRectangle(D2D1::RoundedRect(b, 8.0f, 8.0f),",
    "                                                  AcquireBrush(WithAlpha(color, 0.22f * btnAlpha * settingsOpacity_)));",
    "                    target_->DrawRoundedRectangle(D2D1::RoundedRect(b, 8.0f, 8.0f),",
    "                                                  AcquireBrush(WithAlpha(color, 0.55f * btnAlpha * settingsOpacity_)),",
    "                                                  1.0f);",
    "                }",
    "                D2D1_COLOR_F c = color;",
    "                c.a *= btnAlpha;",
    "                if (ID2D1SolidColorBrush* gb = AcquireBrush(c)) {",
    "                    DrawSymbol(D2D1::Point2F(x + btn * 0.5f, btnY + btn * 0.5f), btn * 0.44f, sym, gb);",
    "                }",
    "            };",
    "            drawBtn(pinX, it.pin ? SymPinFill : SymPin,",
    "                    it.pin ? pinColor : (onDarkFill ? btnOnColor : btnIdleColor), it.pin);",
    "            drawBtn(favX, it.fav ? SymStarFill : SymStar,",
    "                    it.fav ? favColor : (onDarkFill ? btnOnColor : btnIdleColor), it.fav);",
    "            drawBtn(menuX, SymEllipsis, onDarkFill ? btnOnColor : WithAlpha(material_.textSecondary, 0.8f * settingsOpacity_), false);",
])

# ---- 4b. link card glyph ----
a = find_one('                    target_->DrawTextW(L"\\xE71B", 1, iconFormat_.Get(),')
assert "D2D1::RectF(bcx - br, bcy - br, bcx + br, bcy + br)," in lines[a + 1]
assert "AcquireBrush(D2D1::ColorF(1.0f, 1.0f, 1.0f, 0.95f" in lines[a + 2]
assert "DWRITE_TEXT_ALIGNMENT_LEADING" in lines[a + 3]
assert "DWRITE_PARAGRAPH_ALIGNMENT_NEAR" in lines[a + 4]
assert "iconFormat_) {" in lines[a - 3] and "SetTextAlignment" in lines[a - 2]
replace_span(a - 3, a + 5, [
    "                if (ID2D1SolidColorBrush* lb =",
    "                        AcquireBrush(D2D1::ColorF(1.0f, 1.0f, 1.0f, 0.95f * settingsOpacity_))) {",
    "                    DrawSymbol(D2D1::Point2F(bcx, bcy), br * 1.05f, SymLink, lb);",
    "                }",
])

# ---- 5a. chat header icon buttons (history clock / new chat) ----
a = find_one("        if (kind == 0) {\n            target_->DrawEllipse") if False else None
# locate within DrawChatIconButton via its unique first line
a = find_one("            target_->DrawEllipse(D2D1::Ellipse(D2D1::Point2F(cx, cy), s, s), ink, t);")
# walk back to the "if (kind == 0) {" line and forward to the closing brace of else
while lines[a].rstrip() != "        if (kind == 0) {":
    a -= 1
b = a
while lines[b].rstrip() != "        }":
    b += 1
assert b - a < 12
replace_span(a - 2, b, [
    "        DrawSymbol(D2D1::Point2F(cx, cy),",
    "                   std::min(r.right - r.left, r.bottom - r.top) * 0.46f,",
    "                   (kind == 0) ? SymClock : SymRestart, ink);",
])

# ---- 5b. send button: arrow.up at rest, stop.fill while streaming ----
a = find_one("                const float sq = discD * 0.20f;")
while lines[a].rstrip() != "            if (sending) {":
    a -= 1
b = a
depth = 0
while True:
    l = lines[b]
    depth += l.count("{") - l.count("}")
    if depth == 0 and b > a:
        break
    b += 1
replace_span(a, b, [
    "            DrawSymbol(D2D1::Point2F(ccx, midY), discD * (sending ? 0.56f : 0.50f),",
    "                       sending ? SymStopFill : SymArrowUp, ink);",
])

io.open(CPP, "w", encoding="utf-8", newline="").write("\n".join(lines))
print("cpp patched")
