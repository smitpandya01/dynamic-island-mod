# Icon Set Plan — SF Symbols set (user-imported)

> Status: **planned** — waiting on OpenCode's timer/redesign merge to land and be
> committed first. This task touches the icon system only, after that.
> Runtime background: `DYNAMIC-ISLAND-CONTEXT.md`.

## The icon source: `symbols/symbols/` (6,404 SVGs)

User-imported SF Symbols-style set, one file per icon, naming `name.svg` /
`name.fill.svg`. Technical facts that shape the implementation:

- Each file has its **own width/height** (no shared 960 viewBox like the current
  Material paths) and a `scale(1,-1)` flip (y-up coordinates).
- Fill rule is `nonzero` — matches what Material paths want; the dock parser's
  `ALTERNATE` fill gets replaced by `WINDING` for everything.
- **Extraction step (offline, script):** for each chosen icon, parse its path,
  normalize coordinates to a common square box, flip y to y-down, emit one
  single-line path string. The runtime parser then stays unchanged — we just
  swap the string table. Never read the SVG files at runtime; everything stays
  baked into the single .cpp.

## Final icon list — names only (user verifies against the set)

All names below were **verified to exist** in `symbols/symbols/` on 2026-11-24.

### A. Dock tabs (7)

| Slot | Symbol name | Variant |
|---|---|---|
| 0 Home | `house.fill` | fill |
| 1 Music | `music.note` | outline (no .fill exists) |
| 2 Calendar | `calendar` | outline (no .fill exists) |
| 3 Clipboard | `list.clipboard.fill` | fill (user pick) |
| 4 Stats | `cpu.fill` | fill (user pick) |
| 5 Lyrics (wheel only) | `quote.bubble` / `quote.bubble.fill` | both (user pick) |
| 6 Ask | ⚠️ `AiChat01Icon` NOT in set — provisional `sparkles` | — |
| 7 Timer | `timer` | outline (no .fill exists) |

### B. Status badges (11)

| Badge | Symbol name | Variant |
|---|---|---|
| Volume on | `speaker.wave.2.fill` | fill |
| Volume muted | `speaker.slash.fill` | fill |
| Brightness | `sun.max.fill` | fill |
| Clipboard alert | `clipboard` | outline (`.fill` doesn't exist in set) |
| Notification | `bell.fill` | fill |
| Device connect | `cable.connector` | outline |
| Bluetooth | ⚠️ **missing from set** — fallback: keep current Material path, or use `antenna.radiowaves.left.and.right` | — |
| Battery low | `battery.25percent` | outline (percent icons have no .fill) |
| Charging (optional) | `battery.100percent.bolt` | outline |
| Do Not Disturb | `moon.fill` | fill |
| Keyboard placeholder | `keyboard` | outline (index-stability only) |

### C. Replacing Segoe font glyphs (14 paths)

| Used for | Symbol name | Variant |
|---|---|---|
| Calendar prev / next | `chevron.left` / `chevron.right` | outline |
| Calendar add to-do | `plus` | outline |
| Clipboard link card | `link` | outline |
| Clipboard pin (off/on) | `pin` / `pin.fill` | both (toggle) |
| Clipboard favorite (off/on) | `star` / `star.fill` | both (toggle) |
| Clipboard more menu | `ellipsis` | outline |
| Media previous / next | `backward.end.fill` / `forward.end.fill` | fill |
| Media play / pause | `play.fill` / `pause.fill` | fill |

### D. Chat UI (8)

| Used for | Symbol name | Variant |
|---|---|---|
| Send button | `arrow.up` | outline |
| Stop streaming | `stop.fill` | fill |
| Close / dismiss | `xmark` | outline |
| History pill | `clock` | outline |
| New chat | `arrow.clockwise` | outline |
| Delete session | `trash` | outline |
| Search history (future) | `magnifyingglass` | outline |
| Scroll to latest | `arrow.down` | outline |

### E. Timer tab (4)

| Used for | Symbol name | Variant |
|---|---|---|
| Reset button | `arrow.counterclockwise` | outline |
| Break chip icon | `cup.and.saucer.fill` | fill |
| Big countdown empty state | `timer` | outline (shared with dock) |
| Start/Pause | `play.fill` / `pause.fill` | fill (shared with media) |

### F. Nice-to-have stash (optional)

`bell.slash.fill`, `wifi`, `bolt`, `checkmark`, `checkmark.circle`, `pencil`,
`chevron.up`, `chevron.down`, `arrow.left`, `arrow.up.forward`, `restart`,
`stop` (outline), `bell.badge.fill`

---

## Totals

- **Staged in `icons/`: 56 SVGs** copied from the set with the user's A-section
  replacements applied (2026-11-24). `symbols/` is gitignored; `icons/` is committed.
- Open decisions: Ask icon (`AiChat01Icon` not in set — where from?), bluetooth gap.

## Implementation checklist (for when we execute)

1. Write the extraction script: chosen `name.svg` → normalized single-line path
   (common box, y-down), output a C++ string table
2. Replace both `kSvg` arrays + hand-built sparkle with the named registry;
   parser fill rule → `WINDING`; `DrawDockIcon`/`DrawLevelIcon` merge into one
   `DrawSymbol(name, box)` using per-icon aspect ratio inside the size box
3. Port all Segoe call sites (calendar nav, clipboard buttons, media transport)
   to the registry; delete font-icon formats and fallback branches
4. Wire chat/timer surfaces to registry icons where they draw raw shapes
5. Compile check → user rebuild → visual pass on every surface at sizeScale 1.0 and 1.5
6. Update §14 changelog + §12 status in `DYNAMIC-ISLAND-CONTEXT.md`
