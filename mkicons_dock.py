# -*- coding: utf-8 -*-
# Round 1 of the icon task: replace the dock tab glyphs (kSvg[7] Material +
# hand-built sparkle) with the staged icons/ set (kSvg[8], named entries).
# Extracts each SVG -> 960-box path string (x 0..960, y -960..0, y-down,
# centered, arcs converted to cubics) and patches the .cpp with count==1 checks.
import io, math, re

CPP = "DynamicIsland (1).cpp"

DOCK = [
    ("home",       "icons/house.fill.svg"),
    ("music_note", "icons/music.note.svg"),
    ("calendar",   "icons/calendar.svg"),
    ("clipboard",  "icons/list.clipboard.fill.svg"),
    ("stats",      "icons/cpu.fill.svg"),
    ("lyrics",     "icons/quote.bubble.fill.svg"),
    ("ask",        "icons/sparkles.svg"),
    ("timer",      "icons/clock-countdown-fill.svg"),
]

# ---------------- path machinery ----------------
TOK = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])|([-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?)")

def tokenize(d):
    toks = []
    for m in TOK.finditer(d):
        if m.group(1): toks.append(("cmd", m.group(1)))
        else: toks.append(("num", float(m.group(2))))
    return toks

def arc_to_cubics(x0, y0, rx, ry, phi_deg, fa, fs, x1, y1):
    # endpoint -> center parameterization (SVG spec appendix B), cubics <= 90 deg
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
        p1 = pt(cos0 - k * sin0, sin0 + k * cos0)
        p2 = pt(cos1 + k * sin1, sin1 - k * cos1)
        p3 = pt(cos1, sin1)
        out.append((p1, p2, p3))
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
    flip = "scale(1,-1)" in s  # SF set: raw coords are y-up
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
    prevQ = prevC = False   # whether previous command was Q/T resp. C/S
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
            cmd = "l" if rel else "L"   # implicit linetos follow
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
            _, Y = tx(cx, cy)
            X, _ = tx(x, cy)
            out.append("L%s %s" % (fmt(X), fmt(Y)))
            cx = x
            prevQ = prevC = False
        elif C == "V":
            (v, i) = nums(i, 1)
            y = v[0] + cy if rel else v[0]
            X, _ = tx(cx, cy)
            _, Y = tx(cx, y)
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
            if prevQ:
                ux, uy = 2 * cx - lqx, 2 * cy - lqy
            else:
                ux, uy = cx, cy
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
            if prevC:
                ux, uy = 2 * cx - lcx, 2 * cy - lcy
            else:
                ux, uy = cx, cy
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
                fs = 1 - fs          # reflection reverses sweep direction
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
    # bounds: everything must sit inside the 960 box (2dp rounding slack)
    vals = [float(t) for t in re.findall(r"-?\d+\.?\d*", d)]
    xs = vals[0::2]; ys = vals[1::2]
    assert min(xs) >= -1 and max(xs) <= 961, "x out of box in %s: %s..%s" % (svg_path, min(xs), max(xs))
    assert min(ys) >= -961 and max(ys) <= 1, "y out of box in %s: %s..%s" % (svg_path, min(ys), max(ys))
    return d

# ---------------- build the new array ----------------
entries = []
for name, f in DOCK:
    d = convert(f)
    print("%-14s %6d chars  ok" % (name, len(d)))
    entries.append((name, d))

# ---------------- patch the cpp ----------------
src = io.open(CPP, encoding="utf-8", newline="").read()
lines = src.split("\n")

def find_one(needle):
    hits = [i for i, l in enumerate(lines) if needle in l]
    assert len(hits) == 1, "marker %r found %d times" % (needle, len(hits))
    return hits[0]

# locate the dock kSvg block
start = find_one("        static const char* const kSvg[7] = {")
end = start
while lines[end].rstrip() != "        };":
    end += 1
assert end > start

new_block = ["        static const char* const kSvg[8] = {"]
for name, d in entries:
    new_block.append("            // %s" % name)
    new_block.append('            "%s",' % d)
new_block.append("        };")
lines[start:end + 1] = new_block

# loop header + slot mapping
i = find_one("        for (int idx = 0; idx < 7; ++idx) {")
assert "kSvg[6] is the timer glyph" in lines[i + 1] and "reserved for the sparkle" in lines[i + 2]
assert "const int slot = (idx == 6) ? 7 : idx;" in lines[i + 3]
lines[i:i + 4] = [
    "        for (int idx = 0; idx < 8; ++idx) {",
    "            const int slot = idx;",
]

# fill rule for the dock glyphs: font-derived outlines want nonzero
i = find_one("            sink->SetFillMode(D2D1_FILL_MODE_ALTERNATE);")
lines[i] = "            sink->SetFillMode(D2D1_FILL_MODE_WINDING);"

# drop the hand-built sparkle block (slot 6 now comes from kSvg)
c0 = find_one("        // Tab 6 (Ask) has no SVG source: it is a four-point sparkle built from")
assert "quadratics so it matches the rounded weight" in lines[c0 + 1]
c1 = c0
while lines[c1].rstrip() != "        }":
    c1 += 1
assert lines[c1 + 1].rstrip() == "    }", "expected function close after sparkle block"
del lines[c0:c1 + 1]

# builder comment (two lines) -> reflect the new source
i = find_one("    // Builds the six Material Design dock icons once, from SVG path data, into")
assert "nonzero winding, like the web" in lines[i + 1]
lines[i] = "    // Builds the eight dock icons once, from the staged icons/ set (see"
lines[i + 1] = "    // ICON-LIST.txt), into cached geometries in the 960-box space (y-down)."

io.open(CPP, "w", encoding="utf-8", newline="").write("\n".join(lines))
print("cpp patched")
