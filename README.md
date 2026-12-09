# Dynamic Island for Windows

A Dynamic-Island-style pill for Windows with media, timer, calendar and system status.

## Screenshots

### Expanded player

![Expanded media player](screenshots/media-active.jpg)

Animated artwork and live spectrum bars in the expanded player.

### Collapsed pill

![Collapsed media pill](screenshots/media-collapsed.jpg)

Track name and mini spectrum bars while collapsed.

### Media + timer pill

![Combined media and timer pill](screenshots/media-timer-collapsed.jpg)

Music and countdown in one pill.

### Lyrics

![Lyrics tab](screenshots/lyrics.jpg)

Synced lyrics in the Lyrics tab.

### Lyrics pill

![Lyric line on the collapsed pill](screenshots/lyrics-collapsed.jpg)

The current lyric line on the collapsed pill.

### Focus timer — running

![Running focus timer](screenshots/timer-active.jpg)

Started-at line, live countdown and progress bar.

### Focus timer — picker

![Timer picker at rest](screenshots/timer-inactive.jpg)

Ruler, presets and Start before a session begins.

### Dashboard

![Idle dashboard](screenshots/dashboard.jpg)

Clock and status chips at rest.

### Calendar & to-dos

![Calendar and to-do list](screenshots/calendar-todos.jpg)

Month view with persistent to-do lists.

### Clipboard history

![Clipboard history](screenshots/clipboard.jpg)

Text and image entries, click to copy back.

### Chat

![Ask chat tab](screenshots/chat.jpg)

Chat with model and thinking controls.

### Quick Lookup

![Quick Lookup panel](screenshots/quick-lookup.jpg)

Fast answers from the hotkey, without opening another app.

### Lookup panel

![Lookup while active](screenshots/lookup-active.jpg)

Lookup on the compact card while a question is active.

### Volume pill

![Volume pill](screenshots/volume-pill.jpg)

Transient volume pill with level bar.

### Brightness pill

![Brightness pill](screenshots/brightness-pill.jpg)

Transient brightness pill.

### Notification pill

![Notification pill](screenshots/dnd-notification.jpg)

Do Not Disturb and notification indicator.

### Right-click menu

![Right-click context menu](screenshots/context-menu.jpg)

Pin, media source, toggles and settings from one menu.

### Settings panel

![Island settings panel](screenshots/settings.jpg)

Categories on the left, search at the top — changes apply immediately.

## Features

### Media & lyrics

- Play, pause, skip and scrub any Windows media session (Spotify, YouTube Music, browsers, players)
- Pick which media app the island controls, right from the island
- Five live bars that show the real frequencies of the music — changing the Windows volume does not affect them
- Synced lyrics with automatic fallback; long song titles scroll instead of being cut off

### Animated artwork

- Apple's motion album art plays behind the expanded player
- The island asks Apple's own catalog for the right album — including the exact edition when needed (for example a remix) — so wrong or late album names from the player never break it
- Three quality levels: 360p (smallest download), 480p, 720p. Each album downloads once and is cached
- Starts downloading as soon as the song changes, even while the island is collapsed

### Focus timer

- Drag the ruler, use a preset, or tap the numbers and type a duration
- Start / pause / stop; the countdown stays live on the timer tab, the collapsed pill and the dock
- Shows when you started (for example: 12:36 PM | 25:00), with a progress ring and a finish alert

### Dashboard, calendar & to-dos

- Clock (with optional seconds), plus CPU, RAM, disk, battery and Bluetooth at a glance
- Calendar month with to-do lists you can add to, edit and complete

### Clipboard, chat & lookup

- Clipboard history with text and image entries — press Alt+V to open, click to copy back
- Built-in chat in a compact card and a full tab, with model choices and saved history — works with any OpenAI-compatible provider or a local model
- Quick Lookup for fast answers without opening another app

### Status pills & privacy

- Automatic transient pills for volume, brightness, notifications, low battery, Bluetooth devices, Do Not Disturb and progress, with optional countdown bars
- Microphone and camera indicators when they are in use

### Behavior & appearance

- Expand on hover, pin it open, or let it hide itself when idle or fullscreen
- Right-click menu for quick toggles; configurable hotkeys; multiple monitors supported
- Smooth pill animations, accent color taken from album art, notch or pill shapes, themes, fonts and text colors
- Settings in the island itself and in the Windhawk panel

## Requirements

Windows 10 or 11 (64-bit) and Windhawk.

## Installation

1. Install [Windhawk](https://windhawk.net/).
2. Add a custom mod in Windhawk and open 'DynamicIsland.cpp' from this repository.
3. Save the mod. The island appears at the top-center of your primary display.

## How to use

- **Open the island:** move the mouse to the pill at the top of the screen. Press Ctrl+Alt+D to show or hide it manually.
- **Switch views:** click an icon in the dock, or scroll the mouse wheel while hovering the island. Right-click the island for pin, expand-on-hover and other quick options.
- **Music:** click the pill to expand the player. Use the transport buttons and the seek bar; the five bars react to the music itself. If an album has motion artwork in Apple's catalog, it plays in the background automatically.
- **Timer:** open the Timer tab, drag the ruler or tap the numbers to type a time, then press Start. Pause and Stop are on the same pill. The countdown keeps updating even when the island collapses to the small pill.
- **Clipboard:** press Alt+V anywhere to see recent copies (text and images). Click one to copy it again.
- **Chat & lookup:** press Ctrl+Alt+Space for the compact card, or open the Ask tab from the dock for the full view. Pick the model under the message box.
- **Settings:** click the gear icon in the dock to open the island's settings panel — categories on the left, search at the top. You can also right-click the island and choose Settings, or use the Windhawk settings panel. Changes apply immediately, no restart needed. Hotkeys above can be changed there too (Shortcuts section).

## Settings you can change

Open Settings from the gear in the dock, the right-click menu, or the Windhawk panel. Everything below is optional and applies immediately:

- **Position** — which monitor to use (or follow the mouse), horizontal/vertical offsets, separate offset when expanded
- **Size & text** — island size, text size, font
- **Look** — themes and materials, accent and text colors, transparency, notch style and shoulder flare
- **Animated artwork** — on/off, blur amount, quality (360p / 480p / 720p), whether it also shows on other tabs, static cover blur and opacity
- **Behavior** — expand on hover, auto-hide after idle seconds, hide on fullscreen, hover-to-unhide, animations on/off, target FPS
- **Tabs & modules** — show, hide and reorder tabs; media, lyrics, calendar, timer, chat; media apps shown on the home pill
- **Indicators & countdowns** — microphone/camera dots, countdown bars on status pills
- **Chat & lookup** — provider address (OpenAI-compatible or local), API key, model, thinking level
- **Hotkeys** — show/hide island, chat/lookup and clipboard history: change the keys and the modifier combinations

## Performance

The island does nothing when nothing is happening: background work is event-driven, idle checks back off automatically, and repaints are skipped when nothing on screen has changed. Lyrics and animated clips are cached with size limits, so it stays light on weak machines.

## Limitations

Animated artwork is available only where Apple provides motion art for an album; otherwise the static blurred cover is shown.

## Credits

- **Original mod (foundation)** — Dynamic Island for Windows by [Himanshu (devcode90)](https://github.com/devcode90/Dynamic-Island-for-Windows).
- **This fork** — by [Smit Pandya](https://github.com/smitpandya01). Source: https://github.com/smitpandya01/dynamic-island-mod

License: MIT.
