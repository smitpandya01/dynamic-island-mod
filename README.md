# Dynamic Island for Windows

A glanceable status island for Windows — media, timer, calendar, hardware and more in one quiet black pill at the top of your screen. A [Windhawk](https://windhawk.net/) mod for Windows 10/11 (64-bit).

Based on the original Dynamic Island for Windows mod by Himanshu ([devcode90](https://github.com/devcode90)). MIT licensed.

## Features

### Media
- Now-playing from any Windows media session (Spotify, YouTube Music, browsers, players) with play/pause, skip and scrub
- **Live 5-band spectrum bars** — a true frequency spectrum (Goertzel analysis of the system audio), each bar reacting to its own band
- **Animated album art** — Apple's motion artwork plays behind the expanded player, resolved automatically per album (see below), with an independent blur control and a static blurred-cover fallback
- Synced lyrics with provider fallbacks and on-disk caching
- Volume and brightness transient pills, plus a combined media + timer pill

### Animated artwork, resolved the Apple way
- Motion artwork is fetched from Apple's own catalog naming: the island asks Apple's iTunes catalog for the album of the exact artist + title song, then resolves that pair — so stale/wrong album metadata from the player never breaks the fetch
- Edition-aware: if an album only exists as a specific edition (e.g. a 2018 Remix), that edition is found and used
- Quality presets by bandwidth cap — **360p** (≤1.2 Mbps, tiny downloads), **480p** (≤2.5 Mbps), **720p** (≤5.5 Mbps) — one download per album, cached locally with a bounded 512 MB LRU cache
- Fetch starts the moment the track changes, even while the island is collapsed

### Focus timer
- Preset and custom durations, pause/resume/stop, live countdown that updates every second on every surface
- Started-at line (12:36 PM | 25:00) grouped above the countdown, progress ring/bar, finish alert

### Dashboard & widgets
- Idle clock with optional seconds, CPU/RAM/disk, battery, Bluetooth and to-do chips
- Calendar month view with to-dos (add/edit/delete, persisted)
- Transient pills for clipboard, notifications, battery, devices, Bluetooth and Do Not Disturb

### Clipboard, chat & lookup
- Clipboard history (Alt+V) with image entries and one-click restore
- Built-in chat panel, and Quick Lookup for instant answers without leaving the desktop

### Privacy & polish
- Microphone/camera active indicators
- Ctrl ghost mode, auto-hide (idle/fullscreen), hover-to-unhide, pin mode
- Full in-island settings popup plus Windhawk settings panel: appearance, themes/materials, colors, text scale, animations, monitors/offsets, per-tab control

## Performance
Built to run smooth on weak machines:
- Adaptive idle polling — the render loop backs off when nothing moves instead of waking 60x/second forever
- Redraws are change-gated: quiet passages while music plays don't force full repaints
- Settled animations cap at 30 fps; springs keep full rate while moving
- All background threads are event-driven; caches (lyrics, clips) are size-bounded

## Install
1. Install [Windhawk](https://windhawk.net/)
2. In Windhawk, add a custom mod and paste/open 'DynamicIsland.cpp' (or install from the Windhawk mod list if published there)
3. Save & start the mod — the island appears at the top-center of your primary display

Settings live in the mod's Windhawk settings panel and in the island's own settings popup (gear icon). Upgrading keeps your existing settings.

## Animated artwork note
Animated (motion) artwork is resolved per album from Apple's catalog via a public artwork resolver. Availability depends on the album having motion artwork in Apple's catalog; when it doesn't, the island falls back to the static blurred cover automatically. Downloads are cached per album/quality in Windhawk's mod storage.

## License
MIT — see the DynamicIsland.cpp header.
