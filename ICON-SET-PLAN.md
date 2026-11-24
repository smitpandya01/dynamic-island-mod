# Icon Set Plan — Material Symbols Unification

> Status: **planned** — waiting on OpenCode's timer/redesign merge to land and be
> committed first. This task touches the icon system only, after that.
> Source of truth for how icons work today: `DYNAMIC-ISLAND-CONTEXT.md`.

## How icons work in this mod (background)

- No PNG, no `.svg` files. A Windhawk mod is a single source file, so every icon is
  the **SVG path data** (the `d="M..."` string from Google's icon SVG) pasted as a
  text string inside `DynamicIsland (1).cpp`.
- At startup a small built-in parser converts those strings into Direct2D path
  geometry and the renderer draws them (vector = scales cleanly, tintable by theme).
- Today there are **4 systems** mixed (the inconsistency):
  1. Dock icons — Material Symbols Rounded w400, parsed with `ALTERNATE` fill
  2. Status badge icons — second Material set, parsed with `WINDING` fill
  3. Segoe Fluent Icons / MDL2 **font glyphs** (different design language)
  4. Hand-built sparkle for the Ask tab

## Target state

One system: **Material Symbols Rounded, weight 400, Filled style** —
- one named icon registry (name → path string), no magic index numbers
- one parser, one fill rule (`WINDING` — the correct one for Material paths)
- sizes only from the existing `Ios::Icon` constants (kSmall 14 / kRow 16 / kControl 18)
- zero dependence on Segoe font glyph coverage

## Where to get icons

https://fonts.google.com/icons — filter: **Material Symbols Rounded · Weight 400 ·
Style: Filled** → open icon → **Copy SVG** → paste the whole SVG; only the
`d="..."` path is kept. For toggle icons (pin, star) grab **both** Filled and
Outlined variants.

---

## A. Dock tabs — 7

| # | Material name | Status |
|---|---|---|
| 1 | `home` | have |
| 2 | `music_note` | have |
| 3 | `calendar_month` | have |
| 4 | `content_paste` | have |
| 5 | `bar_chart` | have |
| 6 | `auto_awesome` | **GET** — replaces hand-built sparkle (Ask tab) |
| 7 | `timer` | have |

## B. Status badges — 11 (all present, no action)

`volume_up`, `volume_off`, `wb_sunny`, `content_paste`, `notifications`,
`keyboard` (placeholder, kept for index stability), `battery_alert`, `timer`,
`usb`, `bluetooth`, `do_not_disturb_on`

## C. Replacing Segoe font glyphs — 12 paths

| Used for | Material name | Notes |
|---|---|---|
| Calendar prev/next | `chevron_left` / `chevron_right` | 2 paths |
| Calendar add to-do | `add` | |
| Clipboard link card | `link` | |
| Clipboard pin button | `push_pin` | **filled + outline** (toggle) |
| Clipboard favorite | `star` | **filled + outline** (toggle) |
| Clipboard "more" menu | `more_horiz` | |
| Media previous | `skip_previous` | |
| Media play | `play_arrow` | |
| Media pause | `pause` | |
| Media next | `skip_next` | |

## D. Chat UI — 8 new

| Used for | Material name |
|---|---|
| Send button | `arrow_upward` |
| Stop streaming | `stop` |
| Close/dismiss | `close` |
| History pill | `history` |
| New chat | `restart_alt` |
| Delete session | `delete` |
| Search history (future) | `search` |
| Scroll to latest | `expand_more` |

## E. Timer tab — 3 (2 reused)

| Used for | Material name |
|---|---|
| Reset button | `restart_alt` (reuse) |
| Break chip icon (optional) | `coffee` |
| Empty state | `timer` (reuse) |

## F. Nice-to-have stash (optional, no commitment)

`content_copy`, `open_in_new`, `wifi`, `battery_charging_full`, `task_alt`,
`edit`, `check`, `expand_less`, `arrow_back`, `notifications_off`

---

## Totals

- **Essential: ~24 paths** (A: 1, C: 12, D: 8, E: 1 new + reuses)
- **Stash: ~10 paths**

## Implementation checklist (for when we execute)

1. Merge one `IconRegistry`: name → path string table, single parser instance
2. Switch both build functions to `WINDING` fill
3. Port all Segoe call sites (calendar nav, clipboard buttons, media transport)
   to registry lookups; delete the font-icon fallback branches
4. Replace hand-built sparkle with `auto_awesome` path
5. Wire chat/timer surfaces to registry icons where they currently draw raw shapes
6. Compile check → user rebuild → visual pass on every surface at sizeScale 1.0 and 1.5
7. Update §14 changelog + §12 status in `DYNAMIC-ISLAND-CONTEXT.md`
