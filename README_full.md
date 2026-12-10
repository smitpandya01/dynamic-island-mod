# Dynamic Island for Windows

A Dynamic-Island-style pill for Windows with media, timer, calendar and system status.

## A complete redesign

This mod is a complete redesign and rebuild of the original Dynamic Island concept (see Credits): a brand-new in-island settings panel with search, a reorderable tab system, a redesigned renderer with a performance overhaul (vsync pacing, worker-side artwork processing), plus AI chat, a focus timer, to-dos, clipboard history and animated artwork. The original's weather tab, file tray, game overlay, theme picker and UI translations were dropped to keep the mod focused and fast. The feature set diverged so far that it ships as its own mod (dynamic-island) rather than as an update to the existing one.

## Screenshots

| View | Screenshot | Description |
| --- | --- | --- |
| Home dashboard | ![](screenshots/dashboard.jpg) | Clock and status chips at rest. |
| Media player | ![](screenshots/media-active.jpg) | Animated artwork and live spectrum bars in the expanded player. |
| Collapsed pill | ![](screenshots/media-collapsed.jpg) | Track name and mini spectrum bars while collapsed. |
| Media + timer pill | ![](screenshots/media-timer-collapsed.jpg) | Music and countdown in one pill. |
| Lyrics | ![](screenshots/lyrics.jpg) | Synced lyrics in the Lyrics tab. |
| Lyrics pill | ![](screenshots/lyrics-collapsed.jpg) | The current lyric line on the collapsed pill. |
| Calendar & to-dos | ![](screenshots/calendar-todos.jpg) | Month view with persistent to-do lists. |
| Clipboard history | ![](screenshots/clipboard.jpg) | Text and image entries, click to copy back. |
| Focus timer — running | ![](screenshots/timer-active.jpg) | Started-at line, live countdown and progress bar. |
| Focus timer — picker | ![](screenshots/timer-inactive.jpg) | Ruler, presets and Start before a session begins. |
| Chat | ![](screenshots/chat.jpg) | Chat with model and thinking controls. |
| Quick Lookup | ![](screenshots/quick-lookup.jpg) | Fast answers from the hotkey, without opening another app. |
| Lookup panel | ![](screenshots/lookup-active.jpg) | Lookup on the compact card while a question is active. |
| Volume pill | ![](screenshots/volume-pill.jpg) | Transient volume pill with level bar. |
| Brightness pill | ![](screenshots/brightness-pill.jpg) | Transient brightness pill. |
| Notification pill | ![](screenshots/dnd-notification.jpg) | Do Not Disturb and notification indicator. |
| Right-click menu | ![](screenshots/context-menu.jpg) | Pin, media source, toggles and settings from one menu. |
| Settings panel | ![](screenshots/settings.jpg) | Categories on the left, search at the top — changes apply immediately. |

## Features

### Media & lyrics

- Play, pause, skip and scrub any Windows media session (Spotify, YouTube Music, browsers, players)
- Pick which media app the island controls, right from the island
- Five live bars that show the real frequencies of the music — changing the Windows volume does not affect them
- Synced lyrics (LRCLIB, NetEase, KuGou, Genius) with automatic fallback and an off switch in Settings; long song titles scroll instead of being cut off

### Animated artwork

- Apple's motion album art plays behind the expanded player
- Matched through a third-party artwork search (artwork.m8tec.top) validated against Apple's iTunes catalog — including the exact edition when needed (for example a remix) — so wrong or late album names from the player never break it. Downloads are HTTPS-only from Apple CDNs; turn it off anytime in Settings → Animated backdrop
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

- Clipboard history with text and image entries — press Alt+V to open (when the Clipboard tab is enabled), click to copy back. History is stored unencrypted on disk (up to 50 entries: text, file lists, image thumbnails) in the mod storage folder; copies marked excluded by password managers are never saved
- Built-in chat in a compact card and a full tab, with model choices and saved history — works with any OpenAI-compatible provider or a local model
- Quick Lookup for fast answers without opening another app

### Status pills & privacy

- Automatic transient pills for volume, brightness, notifications, low battery, Bluetooth devices, Do Not Disturb and progress, with optional countdown bars
- Microphone and camera indicators when they are in use

### Behavior & appearance

- Expand on hover, pin it open, or let it hide itself when idle or fullscreen
- Right-click menu for quick toggles; configurable hotkeys; multiple monitors supported
- Smooth pill animations, accent color taken from album art, notch or pill shapes, fonts and text colors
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
- **Look** — accent and text colors, transparency, notch style and shoulder flare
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

## Privacy & network

Some features talk to the internet. Everything is HTTPS-only; each feature says what is sent, when, and how to turn it off.

| Feature | Sent to | What is sent | When | Off switch |
| --- | --- | --- | --- | --- |
| Animated artwork | artwork.m8tec.top, itunes.apple.com, Apple CDNs | artist + album, and artist + song title for matching; clip downloads restricted to HTTPS Apple CDN hosts | a new album starts playing (also while collapsed) | Settings → Animated backdrop (on by default) |
| Lyrics | lrclib.net, music.163.com, lyrics.kugou.com, genius.com | song title, artist, album, duration | each new track that is not already cached | Settings → Fetch lyrics online |
| Chat & AI lookup | the provider base URL you configure (api.openai.com by default) | your message, chat history, API key header | only when you send a message or submit a lookup | remove the API key or use a local server |
| Dictionary lookup | api.dictionaryapi.dev, en.wikipedia.org, en.wiktionary.org | the word or phrase you looked up | when you press Enter in dictionary mode | use the AI lookup source instead |

Chat requests also include a short context digest: the now-playing title and artist, focus timer state, Do Not Disturb state, and how many to-dos are open today. It goes only to the provider you configured.

Clipboard history is saved unencrypted in the Windhawk mod storage folder (up to 50 entries, with text, file lists and image thumbnails). Copies that password managers mark as excluded are never saved.

## Credits

- **Original mod (foundation)** — Dynamic Island for Windows by [Himanshu (devcode90)](https://github.com/devcode90/Dynamic-Island-for-Windows).
- **This fork** — by [Smit Pandya](https://github.com/smitpandya01). Source: https://github.com/smitpandya01/dynamic-island-mod

License: MIT.
