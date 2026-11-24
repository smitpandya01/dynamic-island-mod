# -*- coding: utf-8 -*-
# FAIL-round fixes from the user's visual pass on the icon build:
#   1. clipboard card buttons (pin/star/menu) too small        -> btn*0.44 -> btn*0.60
#   2. dock clipboard icon optically small                      -> ink-bbox normalization
#      (systemic: re-normalize ALL 32 glyphs so ink max-dim = 800/960 = 83%)
#   3. Ask tab: sparkle.svg (singular), not sparkles.svg        -> re-extract slot 6
#   4. calendar nav: bigger icons, no container card            -> drop DrawCard, btn*0.66
#   5. dock hit boxes shifted right                             -> DockHitTest ids[6] -> ids[8]
import io, math, re

CPP = "DynamicIsland (1).cpp"
TARGET_INK = 800.0   # 83% of the 960 box

DOCK = [
    ("home",       "icons/house.fill.svg"),
    ("music_note", "icons/music.note.svg"),
    ("calendar",   "icons/calendar.svg"),
    ("clipboard",  "icons/list.clipboard.fill.svg"),
    ("stats",      "icons/cpu.fill.svg"),
    ("lyrics",     "icons/quote.bubble.fill.svg"),
    ("ask",        "icons/sparkle.svg"),
    ("timer",      "icons/clock-countdown-fill.svg"),
]
BADGES = [
    ("volume_up",      "icons/speaker.wave.2.fill.svg"),
    ("volume_off",     "icons/speaker.slash.fill.svg"),
    ("brightness",     "icons/sun.max.fill.svg"),
    ("clipboard",      "icons/list.clipboard.fill.svg"),
    ("notification",   "icons/bell.fill.svg"),
    ("keyboard",       "icons/keyboard.svg"),
    ("battery_low",    "icons/battery.25percent.svg"),
    ("timer",          "icons/clock-countdown-fill.svg"),
    ("device_usb",     "icons/cable.connector.svg"),
    ("bluetooth",      "icons/bluetooth-fill.svg"),
    ("do_not_disturb", "icons/moon.fill.svg"),
]
SYMS = [
    ("chevron.left",    "icons/chevron.left.svg"),
    ("chevron.right",   "icons/chevron.right.svg"),
    ("plus",            "icons/plus.svg"),
    ("link",            "icons/link.svg"),
    ("pin",             "icons/pin.svg"),
    ("pin.fill",        "icons/pin.fill.svg"),
    ("star",            "icons/star.svg"),
    ("star.fill",       "icons/star.fill.svg"),
    ("ellipsis",        "icons/ellipsis.svg"),
    ("clock",           "icons/clock.svg"),
    ("arrow.clockwise", "icons/arrow.clockwise.svg"),
    ("arrow.up",        "icons/arrow.up.svg"),
    ("stop.fill",       "icons/stop.fill.svg"),
]

exec(io.open("mkicons_ui.py", encoding="utf-8").read().split("# ---------------- patch the cpp ----------------")[0])

def ink_normalize(d, target=TARGET_INK):
    # d: absolute M/L/Q/C/Z path in the 960 box. Rescale so the ink bbox
    # max-dim == target, ink re-centred on the box centre (480, -480).
    toks = re.findall(r"([MLQCZ])|(-?\d+\.?\d*)", d)
    pts = []
    seq = []   # (cmd, n_points)
    i = 0
    while i < len(toks):
        cmd = toks[i][0]; i += 1
        n = {"M": 1, "L": 1, "Q": 2, "C": 3, "Z": 0}[cmd]
        p = []
        for _ in range(n):
            p.append((float(toks[i][1]), float(toks[i + 1][1]))); i += 2
        seq.append((cmd, p)); pts.extend(p)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    bw, bh = max(xs) - min(xs), max(ys) - min(ys)
    sc = target / max(bw, bh)
    icx, icy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
    out = []
    for cmd, p in seq:
        if cmd == "Z":
            out.append("Z"); continue
        parts = []
        for (x, y) in p:
            parts.append("%s %s" % (fmt(480.0 + (x - icx) * sc), fmt(-480.0 + (y - icy) * sc)))
        out.append(cmd + " " + " ".join(parts))
    d2 = "".join(out)
    vals = [float(t) for t in re.findall(r"-?\d+\.?\d*", d2)]
    xs2, ys2 = vals[0::2], vals[1::2]
    assert max(max(xs2) - min(xs2), max(ys2) - min(ys2)) <= TARGET_INK + 2, "ink norm failed"
    return d2

src = io.open(CPP, encoding="utf-8", newline="").read()
lines = src.split("\n")

def find_one(needle):
    hits = [i for i, l in enumerate(lines) if l == needle]
    if not hits:  # fall back to substring for markers that span content
        hits = [i for i, l in enumerate(lines) if needle in l]
    assert len(hits) == 1, "marker %r found %d times" % (needle, len(hits))
    return hits[0]

def replace_array(start_marker, entries, label):
    start = find_one(start_marker)
    end = start
    while lines[end].rstrip() != "        };":
        end += 1
    block = [start_marker]
    for name, f in entries:
        d = ink_normalize(convert(f))
        print("%-9s %-14s %6d chars" % (label, name, len(d)))
        block.append("            // %s" % name)
        block.append('            "%s",' % d)
    block.append("        };")
    lines[start:end + 1] = block

replace_array("        static const char* const kSvg[8] = {", DOCK, "dock")
replace_array("        static const char* const kSvg[11] = {", BADGES, "badge")
replace_array("        static const char* const kSymSvg[kSymCount] = {", SYMS, "sym")

# ---- 5. dock hit test: 7 tabs need 8 slots ----
i = find_one("    int ids[6]; int n = 0;")
assert "for (int t : DockLayout::kDockTabs)" in lines[i + 1]
assert "if (TabIndexOfId(settings, t) >= 0 && n < 6) ids[n++] = t;" in lines[i + 2]
lines[i] = "    int ids[8]; int n = 0;"
lines[i + 2] = "        if (TabIndexOfId(settings, t) >= 0 && n < 8) ids[n++] = t;"

# ---- 4. calendar nav: no container card, bigger glyph ----
i = find_one("            const D2D1_RECT_F b = D2D1::RectF(x, btnY, x + btn, btnY + btn);")
assert "DrawCard(b, 7.0f * scale);" in lines[i + 1]
assert "DrawSymbol(D2D1::Point2F(x + btn * 0.5f, btnY + btn * 0.5f), btn * 0.46f, sym, gb);" in lines[i + 4]
lines[i + 1] = "            // No container card: the glyph is the button (user request)."
lines[i + 4] = "                DrawSymbol(D2D1::Point2F(x + btn * 0.5f, btnY + btn * 0.5f), btn * 0.66f, sym, gb);"

# ---- 1. clipboard card buttons bigger ----
i = find_one("                    DrawSymbol(D2D1::Point2F(x + btn * 0.5f, btnY + btn * 0.5f), btn * 0.44f, sym, gb);")
lines[i] = "                    DrawSymbol(D2D1::Point2F(x + btn * 0.5f, btnY + btn * 0.5f), btn * 0.60f, sym, gb);"

io.open(CPP, "w", encoding="utf-8", newline="").write("\n".join(lines))
print("cpp patched")
