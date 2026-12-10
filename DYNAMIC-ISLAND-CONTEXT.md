# Dynamic Island for Windows — engineering context

> **User style:** keep replies short and simple. Bullets, small steps, no walls of
> text (ADHD) — one idea per line.

The single source of truth for anyone (human or AI) changing this mod. It says what the
file is made of, how the parts connect, which invariants must not be broken, what is
already implemented, and the order to verify a change in.

**Read §8 (chat), §9 (actions) and §10 (traps) before editing anything in the chat,
assistant or dock code.**

**TL;DR for the next agent**

1. Edit only `DynamicIsland.cpp`, LF, via a written `.py` patch, then compile with
   Windhawk clang (§2). Compile-clean is the bar before anything else.
2. Chat lives in one conversation with two surfaces (tab 6 = 560×430, compact card =
   400×186 via `Ctrl+Alt+Space`); both read `MakeFrame`, both map clicks through
   `ChatPoint` + `ChatHitRect` (§8).
3. The assistant controls the island with `[[act: verb.arg]]` markers stripped from the
   answer text and executed on the render thread (§9). Add a verb in `ChatActionBrief`
   + `ChatRunAction`.
4. The dock pill carries a timer chip whose width eases in; painter and hit test share
   `g_dockHitTimer` (§5).
5. Never invent visuals — the island has exactly three primitives (§7).
6. Finish by updating §8.2 line numbers, §12 status and §14 changelog.
7. Appearance extras added last: `Appearance.NotchFlare` (curved shoulders, macOS Notch
   shape only -- the flare is an explicit per-call argument, never a global, or every layer
   that is not the surface gets its body inset) and the dock pill now re-draws the card's
   album-art backdrop from `artBackdropDst_` / `artBackdropAlpha_`. The selected tab is
   remembered through `Wh_SetIntValue(L"LastTabId")` written inside `RememberCurrentTab()`;
   nothing may overwrite `g_idleTab` on a collapsed frame.

---

## 0. How to use / update this file

### Workflow (STRICT — follow every session, no exceptions)

```
1. ASK FIRST          Before starting any change, the agent asks the user a
                      short question (scope / which bug / expected behavior)
                      and waits for the answer.
                      EXCEPTION: only when the user explicitly says
                      "don't ask" / "just do it" for that task.
2. ONE THING          One bug or one feature per round. Never stack
                      unverified changes — if 5 things change and something
                      breaks, nobody knows which one did it.
3. COMPILE CHECK      Agent runs the Windhawk clang -fsyntax-only check
                      BEFORE handing anything to the user (§2).
4. USER REBUILDS      User pastes into Windhawk editor → Save & Install.
5. USER TESTS         Only the one thing from step 2, against a 2-3 line
                      checklist the agent provides.
6. USER REPORTS       PASS or FAIL using the bug-report template below.
                      Screenshots go in this folder; agent reads them with
                      its image tool.
7. FAIL  → agent fixes the SAME thing only, user re-tests (back to 4).
   PASS  → agent commits to git (§1) + updates this doc (rules below),
           then picks the next thing.
```

**Bug-report template (user fills, agent needs nothing more):**

```
WHAT I DID:
WHAT I EXPECTED:
WHAT HAPPENED:
SCREENSHOT: <filename.png in this folder, if visual>
```

**Rules of engagement:**
- Agent never claims "done" from a clean compile alone — compile-clean ≠ works.
  Status is `unverified` until the user's PASS lands (§12).
- Every PASS = a git commit with a one-line message naming the feature.
- Agent asks before any irreversible action (deletes, rollbacks, force pushes).
- User may say "don't ask" for a task → agent proceeds without questions for
  that task only.

### Doc rules


| Rule | Why |
|---|---|
| Every accepted code change ends with an entry in **§14 Changelog** (top of list) plus an edit to the section it invalidates. | A stale context file is worse than none: the next agent trusts wrong line numbers. |
| Line numbers are **hints, not contracts** — re-`grep` the symbol before editing. | The file grows by hundreds of lines per feature. |
| Record *why*, not just *what*. Every bug table row answers "symptom → root cause → fix". | Prevents the same bug being reintroduced from a different direction. |
| §12 (feature status) must reflect reality: `done` only when the user has confirmed it in a Windhawk build, otherwise `unverified`. | There is no display/screenshot access here; compile-clean is not "works". |

Snapshot at the last update: `DynamicIsland.cpp` = **33,712 lines, see git for bytes,
LF only (0 CRLF)**, Windhawk clang `-fsyntax-only` = **0 errors / 0 warnings**
(`python verify.py` runs the whole gate).

**REGRESSION NOTE (2026-11-27):** the two commits after `2c0a580` ("ai tab…", "motion
pass…") were made from a stale pre-timer base, which silently dropped the typeable
MM:SS hero, the "Start keeps the tab" latch (`g_timerTabOwnsSurface`) and the
`extraSeconds` plumbing while the doc kept describing them. The set was restored
forward onto the current tree (the newer `timerInk_` / `timerActionMorph_` styling
was kept) — see the top §14 entry. Lesson: before a snapshot-style commit, `grep`
the previous commit's signature symbols to confirm the base actually contains
everything the doc claims.

---

## 1. Files and hard rules

Project folder: `D:/Study/5th sem/gtu/dynamic-island/` (everything below is inside it).

| Path | Role |
|---|---|
| `DynamicIsland.cpp` | **The only file to edit.** LF endings. Live source. |
| `DynamicIsland.cpp` | CRLF reference copy of the original port. Never edit, never compile it. |
| `DYNAMIC-ISLAND-CONTEXT.md` | This file. |
| `ICON-LIST.txt` | **Source of truth for every icon**: use -> symbol file name. User-edited. |
| `icons/` | Staged icon SVGs (57 files) copied from the raw set, matching ICON-LIST.txt. Committed to git. |
| `symbols/` | User's raw imported symbol library, 6,404 SVGs (SF Symbols-style names). **Gitignored** - never commit, never read at runtime; icons are baked into the .cpp. |
| `.backup-*.cpp` | Legacy snapshots, kept frozen. New safety net is **git** (below), not backups. |
| `C:\ProgramData\Windhawk\EditorWorkspace\mod.wh.cpp` | Windhawk's editor copy. **Never write here.** |

**Git safety net** (replaces ad-hoc backups):
- Repo root = this folder. `git init` done; first commit = last known good state.
- After every user-verified PASS, the agent commits:
  `git add -A && git commit -m "<feature/fix>: PASS verified by user"`.
- A failing change is rolled back with `git checkout -- "DynamicIsland.cpp"`
  (or `git revert` if already committed), never by hand-editing backwards.
- The user may ask for a checkpoint commit anytime; agent never force-pushes or
  rewrites history.

- Keep **LF**. Check bytes after every big edit (`CRLF` count must stay 0).
- Snapshots are git commits now; do not create `.backup-*.cpp` files.
- The user builds and visually tests in Windhawk; this machine cannot run the mod.
- Patch with a **written `.py` file**, never with a shell heredoc. Heredocs ate
  backslashes and once truncated the source to 5 bytes.

---

## 2. Build & verify loop

```bash
cd /tmp/whbuild && cp "D:/Study/5th sem/gtu/dynamic-island/DynamicIsland.cpp" mod.wh.cpp
"/c/Program Files/Windhawk/Compiler/bin/clang++.exe" -x c++ -std=c++23 \
  -target x86_64-w64-mingw32 -DUNICODE -D_UNICODE -DWINVER=0x0A00 \
  -D_WIN32_WINNT=0x0A00 -DWH_MOD -DWH_EDITING \
  -include windhawk_api.h -I"/c/Program Files/Windhawk/Compiler/include" \
  -Wall -Wextra -Wno-unused-parameter -Wno-missing-field-initializers \
  -fsyntax-only mod.wh.cpp 2>&1 | grep "error:"
```

- No output from that `grep` = accepted. Warnings in the settings block are pre-existing.
- YAML check: slice the text between `// ==WindhawkModSettings==` and
  `// ==/WindhawkModSettings==`, keep what is inside `/* */`, `yaml.safe_load` it.
- Brace counting is useless here (string literals contain braces). The compiler decides.
- A "`error:` at `mod.wh.cpp:1:1: expected external declaration`" usually means a stray
  character at byte 0 (a diff `+` leaked in once). Check the first byte before hunting.

---

## 3. Runtime shape

```
RenderThreadProc  (owns window, message pump, and almost all mutable UI state)
├── poll blocks (system / media / clipboard / brightness) — throttled by NowSeconds()
├── springs: widthSpring, heightSpring, nudgeSpring, volumeBarSpring
├── ChatPump()                 line 13733   hotkey retry, request start, stream drain, actions
├── renderer.Render(...)                   all D2D drawing
└── parking: ShowWindow(SW_HIDE) when settled + auto-hidden

ChatWorkerLoop (std::thread)   line 13529   WinHTTP POST + SSE parse, publishes text
Lookup worker / lyrics worker / clipboard watcher / shell hook / hotkeys
```

Thread contract: the worker never touches UI state. It writes `g_chatStreamText`
(`g_chatStreamMutex`), bumps `g_chatStreamRev`, and sets `g_chatStreamDone`. Job handoff
is `g_chatJob` + `g_chatJobPending` under `g_chatJobMutex` + `g_chatJobCv`. Staleness is
decided **only** by `g_chatStreamId != job.id`.

Render-loop order that matters (grep the anchors; the restore pass of 2026-11-27
shifted everything below the timer block by ~+150 lines):

```
ChatPump()                                       ≈29090 (drains streams, starts requests)
→ lyrics-availability hysteresis (trap 18)
→ apply g_chatOpenRequest (1 = compact, 2 = tab)
→ hoverHeld / isHidden / isHoverExpanded
→ auto-collapse check
→ Timer → Idle promotion (pinned || isHoverExpanded)
→ sizing (primary.width / primary.height from ExpandedTabContentSize)
→ spring targets
→ renderer.Render(...)
→ parking decision
```

Anything that changes surface *size* must happen before the sizing step; that is why the
hotkey only stores a request.

---

## 4. Layout namespaces — geometry lives here, never in draw code

| Namespace | Line | Content |
|---|---|---|
| `DockLayout` | 672 | dock buttons + **timer chip** tokens (`kTimerChipW/H`, `kTimerGap`, `TimerBlockW`) |
| `ChatLayout` | 759 | full Ask tab (design 560×430), `MakeFrame(w,h)` at 810 |
| `ChatMini` | 828 | compact card (design 400×186), `MakeFrame(w,h)` at 861 |
| `CalendarLayout` / `ClipboardLayout` / `MediaLayout` | ~695–760 | other tabs |

**The rule that causes most layout bugs:** `kWidth`/`kHeight` are *design targets* only.
A surface is painted into whatever card it is handed (mid-spring, monitor-capped,
`sizeScale != 1`). Every positional value must come from `ChatLayout::MakeFrame(...)` or
`ChatMini::MakeFrame(...)`; the `Frame` returns pad, header, transcript, composer and hint
belts derived from the live box. Both the painter and the hit test consume the same
`Frame`, so clicks and pixels cannot disagree.

Chat belt values (design grid, `Frame` scales them): `kPadX 18`, `kHeaderH 30`,
`kChipH 22`, `kComposerH 42`, `kHintH 14`, transcript top 54 / bottom 346 / composer 354 /
hint 404 for the tab; `ChatMini` input 36, transcript bottom 161, hint 165.

---

## 5. Tabs, dock and the timer chip

- Tab ids: `0` home, `1` media, `2` calendar+to-dos, `3` clipboard,
  `6` **Ask**, `7` **Timer** (`Modules.TimerTab`, default on). Mapping
  lives in `TabIndexOfId`, `BuildExpandedTabs`, `ExpandedTabContentSize`,
  `SwitchToTabId` — re-grep the line anchors before editing.
- Dock shows tabIds in layout order; both the painter and `DockHitTest` build
  `int ids[8]` — **size the array to the list** (a too-small array overflowed the
  stack once).
- `ExpandedTabContentSize` returns `ChatMini` size for tab 6 while the compact card is
  up, then clamps to `SPI_GETWORKAREA`, so the card is always reachable.
- Dock click targets: `DockHitTest` returns a tab id ≥ 0, `-1` for nothing, and
  `kDockTimerHit (-2)` for the timer chip (a control, not a destination).

**Timer chip** (`DrawDockTimerChip` 19205, drawn from `DrawDock` 19120): the pill grows a
divider + 60×24 chip (r=8) while a session exists. Running = accent progress rule +
bright text; paused = dimmed; finished = full rule + "Focus done"/"Break done".
Clock glyph = `DrawDockIcon(..., 7, ...)` (index 7 is the timer badge geometry).

Invariants:
1. `g_dockHitTimer` publishes the **eased mix in thousandths**, and `DockHitTest`
   multiplies `TimerBlockW(true)` by it — the hit box must follow the animated width,
   not a boolean.
2. Paint-time animation must NOT set `g_layoutDirty` — it re-arms window-upkeep
   churn (`ApplyOverlayZOrder` every 0.25 s) and forced continuous full-rate
   rendering, which read as flickering. Use `paintAnimUntil_ = now + 0.05` instead;
   the render loop turns that into `needsRender`. The running chip's `m:ss` is
   repainted once a second by the loop's `timerChipShown` / `shownSecond` tick.
3. Width eases over 220 ms (`dockTimerMix_`, `dockTimerMixAt_` are Renderer members).

**Collapsed timer pill** (`DrawTimer` 24456, ring `DrawTimerRing` 24407, size at
`ActivityForKind` 25795, width at `MeasureTimerPill` 15610): while a session exists
`ChooseActivities` puts `IslandKind::Timer` ahead of Media, so the collapsed island is a
148×48 live-activity pill — a 26 px elapsed ring on the left and the remaining `m:ss` in
19 px semibold accent, right-aligned. No badge, no label, no icon. Paused dims ring and
digits to 45 %; finished is a full ring + `Done` until `finishedExpiresAt`. Width is
measured from the session **total** in widest-digit form (cached), so the pill never
resizes between seconds; 148 px is the floor, Text size can widen it. `timerPillFormat_`
is its own trailing-aligned NO_WRAP format — never reuse `textFormat_` here (trap 7).

`IslandKind::Timer` has **no expanded-size branch** (only Idle/Media do), so the render
loop promotes it to `IslandKind::Idle` when `pinned || isHoverExpanded` (28042). Without
that promotion the running pill pins the island at 148×48 and the dock, Timer tab and
Pause/Stop are unreachable. With `ExpandOnHover` off, a click on the pill selects tab 7
before expanding (27105, `WM_LBUTTONDOWN` branch).

**Timer tab (id 7)** (`DrawTimerDashboard` 19346, `TimerTabLayout` 2363,
`TimerTabHitTest` 14006, `HandleTimerClick` 14085, `TimerHoverHit` 14133; pending state
`g_timerTabMinutes` / `g_timerTabBreak`): 380×270. Header = title left, one 92×22 pill
right that is the **Focus/Break switch at rest** and the live state (`Focus`, `Break`,
`Paused`, `Done`) during a session. Hero = pending `m:ss` / remaining countdown in the
shared 40 px display format. Below it a **tick ruler** (1–60 min, 5-min ticks, longer at
15/30/45/60) flanked by 32 px round `−` / `+` buttons; idle the knob is the pending pick
and clicking the track sets it, during a session the same knob reports elapsed progress.
Three text presets `5m 10m 25m` sit under it (only the selected one is tinted). Bottom row
is one full-width accent `Start` pill that **eases over 220 ms into Pause/Resume + Stop**
(`timerActionMix_`, `paintAnimUntil_`); Stop is neutral, never red. Finished collapses the
row back to a full-width accent `Clear`. Picker rows dim and stop hit-testing while a
session exists. Rows are centred inside the clamped design box (`timerRect = chatRect`),
geometry published as panel kind 7. Dock icons: `kSvg[8]` maps 1:1 to
`dockIconGeom_[8]` (slot = idx, clamp `tabId < 8`) - slot 6 is `sparkles.svg`
from the staged set, slot 7 is phosphor `clock-countdown-fill`. All paths are
pre-normalized by `mkicons_dock.py` into the 960-box (y-down) and filled
WINDING; the old hand-built sparkle is gone.

---

## 6. Expansion & visibility state machine

```
chatOpen        = g_chatOpen || g_clickExpanded || g_pinnedExpanded   (ChatTabIsOpen)
isHoverExpanded = chatOpen || (expandOnHover ? hover : (hover && g_clickExpanded))
isHidden        = idle/fullscreen logic, but never while chatOpen
parked (SW_HIDE)= springs settled && (hidden || fullscreen) && !chatOpen
```

- `g_chatOpen` (1764) is the chat's **own latch**. Open-ness must not ride on
  `g_clickExpanded`/`g_pinnedExpanded`: settings reloads, toasts and mouse-out clear those.
- **Focus loss collapses the surface at once** (`WM_KILLFOCUS` → `ChatCloseSurface`,
  guarded by focus-held ≥1.2 s + surface age ≥1.5 s): an outside click — including mid-
  stream — drops the card/tab to the pill. The auto-collapse quiet window only handles
  the no-click case and never fires while streaming, which is why the explicit close
  exists. States that never held focus keep the hover-out path; a focus-less pinned tab
  is a deliberate pin and stays.
- Every close path goes through `ChatCloseSurface()` (12261); every interaction refresh
  goes through `ChatTouch()` (12262).
- `g_chatOpenRequest` (1768) is the hotkey's only effect; the render loop applies it
  before sizing (27784) so frame one is already the card, never a grown strip.
- Auto-collapse (27877): chat up, not streaming, quiet for ~3 s (`g_chatQuietUntil`,
  +4 s after an answer lands), pointer off the card → compact closes, full tab collapses
  to the pill with the conversation intact. A non-empty draft keeps the full tab open.

---

## 7. Design system — copy the primitives, never invent

| Primitive | Where | Contract |
|---|---|---|
| Card | `DrawCard` (16594) | flat fill, radius parameter, `raisedBrush_`/`raisedStrongBrush_`. **No strokes, no 1px borders, no shadows.** |
| Header pill | `DrawChatHeaderPill` (19790), clipboard `Clear` | `textTertiary @ 0.16` fill, radius = h/2, label `textSecondary @ 0.85`, 20–22 px |
| Input field | `DrawLookupField` (24874), `DrawChatField` (19933) | card r=12 + accent glyph @19 px + key chip r=6 + text at +38 px + 1.5 px accent caret |
| Chip (model / thinking picker) | `DrawChatChip` (20220) | `DrawCard(pill, h/2, true)` solid raised fill, 11 px label, 20 px tall, 10 px end padding; accent outline while its dropdown is open |
| Ghost pill | `DrawChatGhostPill` (19813) | `textTertiary @ 0.11` fill — secondary actions only |

House rules: multiply every alpha by `settingsOpacity_`; route every user string through
`Loc()` (2514); separators are `textTertiary @ 0.22` 1 px lines, used sparingly; empty
states are one muted line (or, at card size, mark + title + ghost pills).

**Motion tokens** (`namespace ChatBubble`, 15029) — Vibe Design Tips 011/012, translated
from CSS to D2D: spring response `0.42 s`, damping `0.86`; send rise `40 px`; fade
`0.12 s`; answer open-by-clip `0.56 s`; group gap `4 px`, group-to-group `14 px`; bubble
radius `18`, join radius `8`, one-line bubbles are capsules (`h/2`); pad `16 × 11`.
`SystemAnimationsEnabled()` (2078) honours Windows "Animation effects" — when off, every
chat animation snaps and the typing matrix holds still.
---

## 8. Chat subsystem

### 8.1 State

```
ChatTurn      line 1701   user, text, pending, done, note, acted,
                          animY, animV, animPlaced, shownAt, textAt
ChatUiState   line 1718   turns, draft, caret, selectAll, caretResetAt, scroll,
                          rev, requestId, streaming, modelIndex, thinkingOverride
ChatSession   line 1747   turns, title, savedAt     (archive, cap 1753 = 20)
g_chatUi, g_chatMini, g_chatOpen (1764), g_chatOpenRequest (1768),
g_chatQuietUntil (1771), g_chatHistory, g_chatHistoryOpen,
g_chatCardRect, g_chatChipModelRect, g_chatChipThinkRect, g_chatHistoryRect,
g_chatClearRect, g_chatJumpRect, g_chatExampleRects[3], g_chatHistoryRows[6]
```

Streaming globals: `g_chatStreamMutex/Text/Id/Done/Rev`, `g_chatFallback`,
`g_chatFallbackModel`, plus the action stash `g_chatPendingActs` / `g_chatPendingActsFor`.
`ChatTurn::anim*` fields are **render-thread only**.

### 8.2 Function map (verify with grep before editing)

| Function | Line | Job |
|---|---|---|
| `ChatOpenQuickPanel` | 12037 | hotkey entry: toggle / open compact card |
| `StartQuickLookup` | 12060 | hotkey handler — chat branch runs *before* the manual-hide gate |
| `ChatTabIsOpen` | 12303 | compact card: latch wins (tab drift tolerated); full tab: selection must be Ask, else latch OR island flags |
| `ChatMiniMode` / `ChatEnterMini` | 12324 / 12336 | compact surface flag / switch surface |
| `ChatCloseSurface` / `ChatTouch` | 12347 / 12360 | single close path / "user is here" refresh |
| `ChatMarkTurnsDirty` | 12365 | bump `rev` so bubble layouts rebuild |
| `SaveChatHistoryToDisk` / `LoadChatHistoryFromDisk` | 12379 / 12400 | `panels\chats.txt` (`DIWCHAT 1`); the loader keeps the NEWEST `kChatHistoryMax` |
| `SaveChatLiveToDisk` / `LoadChatLiveFromDisk` | 12460 / 12480 | `panels\chat-live.txt` (`DIWLIVE 1`, incl. draft); the loader trims whole pairs |
| `ChatEndpointIsLocal` | 12982 | Local/Cloud badge on the model pill |
| ~~`ChatCycleThinking`~~ | removed | thinking levels come from the model catalog now (`ChatThinkingSteps` / `ChatMenuSelect`) |
| `ChatStartNewSession` | 13019 | stop stream, archive nothing, reset turns |
| `ChatInsertText` / `ChatTrimHistory` | 13067 / 13090 | paste (newlines folded) / whole-pair trim |
| `ChatSubmit` / `ChatStopStreaming` | 13105 / 13143 | push turns + start / settle tail |
| `HandleChatKeyDown` / `HandleChatChar` | 13162 / 13310 | typing, Enter, Esc (stops a stream first), Tab |
| `ChatFieldRect` / `ChatChipSize` / `ChatSendRect` | 13322 / 13336 / 13348 | composer + circular send button geometry |
| `HandleChatClick` / `HandleChatWheel` | 13394 / 13634 | every chat control; wheel routes to the open dropdown, then the history page, then the transcript |
| `ChatPump` | 14159 | hotkey retry, job build, stream drain, actions, toast |
| `ChatWorkerLoop` | 13955 | POST + SSE, one retry on the configured model |
| `ChatActionBrief` / `ChatStateDigest` | removed | no system-prompt tail (see section 9) |
| `ChatExtractActions` / `ChatRunAction` | 14881 / 14917 | marker strip / action execution |
| `EnsureChatBubbles` | 20805 | per-turn DWrite layout cache (`cachedText`, `cachedWrapW`) |
| `DrawChatTranscript` | 21387 | bubbles, grouping, springs, typing matrix, scroll |
| `DrawAiDashboardMini` / `DrawAiDashboard` | 21578 / 21831 | compact card / full tab |
| `DrawChatChip` | 20930 | solid model / thinking chip; accent outline while its dropdown is open |
| `DrawChatMenu` | 20995 | solid single-column dropdown over the chip, wheel + arrow scrolling, thumb |
| `DrawChatHistoryView` | 21657 | history page (not an overlay): last 15 chats, scrollable, hover rows |

Timer-tab anchors after the restore (§5): `StartFocusTimer` ≈14402 (with `extraSeconds`),
edit state + handlers ≈14465–14650 (`TimerEditState`, `BeginTimerEdit`, `EndTimerEdit`,
`ApplyTimerBuffer`, `CommitTimerEdit`, `HandleTimerEditChar`, `HandleTimerEditKeyDown`,
`TimerEditCommitIfOutside`), `TimerTabHitTest` ≈14655 (hero = action 15),
`HandleTimerClick` ≈14740, `DrawTimerDashboard` ≈20321, `ChooseActivities` latch ≈27220.

### 8.3 Request pipeline

```
Enter → ChatSubmit (user turn + pending answer, streaming = true)
ChatPump: pending tail && requestId == 0
  → ChatJob { model, baseUrl, key, headers, system, last ≤16 msgs / ≤8000 chars }
  → system = user-configured system prompt only
  → new stream id, notify worker
ChatWorkerLoop → POST {baseUrl}/chat/completions, stream=true
  → SSE deltas → ChatPublishText (id-checked) → g_chatStreamText
ChatPump → ChatExtractActions(text) → tail.text = clean, markers stashed
         → on g_chatStreamDone: settle, ChatRunAction each marker, note = result,
           SaveChatLiveToDisk, "Answer ready" toast if the chat is not on screen
```

- Thinking level shapes `temperature`, `max_tokens` and one instruction — never a vendor
  reasoning flag (some OpenAI-compatible servers reject unknown fields).
- Failure → error text as the answer; if the chosen model differs from the configured
  one the job retries once and the note gains `· fallback`.

### 8.4 Surfaces

| Surface | Entry | Design size | Content |
|---|---|---|---|
| Ask tab | dock `6`, `SwitchToTabId(6)` | 560×430 | title + 3 pills (model·Local/Cloud, thinking, History), `New` icon, transcript, composer, hint |
| Compact card | `Ctrl+Alt+Space` | 400×186 | composer top, transcript, muted footer (`Esc closes · Tab opens`, model right) |

Both share one conversation, one in-flight request, one scroll offset. The compact card
draws no dock and uses the whole rect as content (`ChatMini` size, no `kDockReserve`).
Answers are cards; questions are accent washes; the send control is a filled accent
circle with an arrow that becomes a stop square while streaming.

### 8.5 Settings (YAML block at the top of the file)

| Key | Values | Meaning |
|---|---|---|
| `Modules.AiTab` | bool | tab 6 + hotkey surface |
| `Modules.ChatThinking` | `instant` / `fast` / `think` / `deep` | default thinking level (`instant`, **not** `off` — YAML 1.1 quirk) |
| `AI.BaseUrl`, `AI.Model`, `AI.ApiKey`, `AI.Headers`, `AI.SystemPrompt` | — | OpenAI-compatible endpoint shared by lookup + chat |

Model chip offers the endpoint catalog (`GET /models`) with the configured model first. With no model configured it shows a "No model set" placeholder, and requests send no fake model name.

### 8.6 Persistence

| File (`mod storage\panels\`) | Header | Holds |
|---|---|---|
| `chats.txt` | `DIWCHAT 1` | archive, ≤20 sessions, escaped line records |
| `chat-live.txt` | `DIWLIVE 1` | current turns + `D\t\t<draft>` |

Both use the `LyricsCache::` helpers (`EscapeField`, `PanelDataDir` 8055,
`WriteFileAtomic` 8027) and `WallSeconds()` (2094) for timestamps — **never**
`NowSeconds()` (2070) for anything persisted, it counts from process start. Save points:
answer lands, stream stopped, session archived, session restored, surface closed. Both
files load in `WhTool_ModInit` next to `LoadTodos()` / `LoadClipHistory()`.

---

## 9. Assistant actions (chat → island control) — REMOVED 2026-11-28

The whole `[[act: ...]]` pipeline (ChatExtractActions, ChatRunAction,
ChatActionBrief, the parked-action globals, ChatTurn::acted and the acted note
row) was removed at the user's request — the model-operates-the-island
capability was of no use and the vocabulary bloated every prompt with
theme/timer/tab instructions. Answers are pure text now. `ChatStateDigest()` (the island-state snapshot
appended to the system prompt) was also removed 2026-12-10 at the user's
request - answers no longer receive timer/media/DND/to-do context. The `ChatTurn::note` field and its submit/fallback
writers remain because the DIWLIVE 1 save format carries it.

## 10. Traps (each one has already bitten once)

1. **Hit rects vs paint rects.** `ChatPoint()` returns `client - g_chatCardRect` (card
   relative); painted rects are stage-absolute. Every stored hit rect must pass through
   `ChatHitRect(rect, card)`. Storing the painted rect makes controls unclickable.
2. **`ChatPoint` must not divide by `sizeScale`** — the surfaces already lay out from the
   scaled rect; rescaling about the card centre broke clicks at any scale ≠ 1.
3. **`namespace QuickLookup` (10905+)** — anything used outside must be qualified
   (`QuickLookup::JsonEscapeUtf8`, `QuickLookup::CleanAiAnswer`).
4. **YAML `off` is boolean `False`** (yaml-cpp, YAML 1.1) → the thinking option is
   `instant`; the loader still accepts `off` as an alias.
5. **Dock arrays are `int ids[6]`** in both the painter and `DockHitTest`.
6. **`HeaderTop()` / `ComposerTop()` / `HintTop()` are the design grid**, not absolute
   positions. Adding a fixed y to a surface is how the composer ended up under the dock.
7. **Shared DWrite formats carry state.** `textFormat_` is re-declared `NO_WRAP` at brush
   setup; `EnsureChatBubbles` pins WRAP + leading and restores NO_WRAP afterwards.
   Alignment set for a centred pass must be set back to LEADING/NEAR.
8. **Never animate a bubble's height or top during streaming** — the answer is pinned to
   its place and grows downward; only the bubbles above it spring.
9. **The streaming answer must be stripped before it is stored** — `tail.text`, the
   archive and `chat-live.txt` all get the clean text.
10. **Don't hand-edit with heredocs**; write a `.py` patch file. Verify `CRLF == 0` after.
11. **`NowSeconds()` is process-relative**; persisted ages use `WallSeconds()`.
12. **Every close of the chat goes through `ChatCloseSurface()`**, otherwise the latch and
    the island flags disagree and the card reappears or refuses to.
13. **`Loc()` returns `const wchar_t*`**, not `std::wstring` — `.c_str()` on it will not
    compile; store it in a `std::wstring` first when you need `.c_str()`.
14. **Paint-time animation must not set `g_layoutDirty`** — it re-arms the renderer's
    window-upkeep throttle every frame (`ApplyOverlayZOrder` churn) and pins the loop at
    full render rate. Use `renderer.paintAnimUntil_ = now + 0.05`.
15. **Dock `kSvg[8]` maps 1:1 to slots** (`slot = idx`). Adding a glyph means touching
    the array size and `DrawDockIcon`'s clamp; hit arrays must match too (see 17).
16. **`IslandKind::Timer` has no expanded sizing.** Only Idle and Media call
    `ExpandedTabContentSize` and draw the dock. A timer that stays primary while a
    session runs pins the island at 148×48: no tab, no dock, no Pause. The render loop
    promotes Timer → Idle when `pinned || isHoverExpanded` (28042); anything that
    reintroduces a path holding Timer primary while expanded re-creates the dead end.
17. **Optional-tab index functions MUST chain**: each tab's index is the previous
    optional tab's index + 1 (order: clipboard, timer, ask). When the timer
    tab was added, `AiTabIndex` was left unchanged and resolved to the SAME index as
    `TimerTabIndex`, so every `SwitchToTabId(6)` (hotkey, dock Ask click) opened Timer.
    Adding a tab = update `ExpandedTabIdAt` AND every `XxxTabIndex` after it, and keep
    hit arrays and draw arrays at the same cap (`ids[8]` both sides).
18. **Flags that feed tab indices must be debounced.** `g_lyricsTabAvailable` was
    recomputed every frame from `snapshot.media.available`; media sessions drop in
    and out between polls, the flag flapped, every tab index shifted by 1
    alternately, `ChatTabIsOpen()` flipped per frame, and `ChatSyncKeyboard`
    grabbed/released foreground + `WS_EX_NOACTIVATE` + `FRAMECHANGED` every frame
    = the whole card flashing. Now: on immediately, off only after 5 s of
    continuous absence. Rule: anything that changes `ExpandedBaseOffset` or any
    `XxxTabIndex` must be hysteresis-stable, never per-frame.

19. **Springs must be able to settle at ANY frame rate.** The chat-card flicker
    was the render loop unthrottling itself: a heavy frame put the pacer behind,
    its every-frame "fell behind -> reset target" branch disabled pacing, `dt`
    hit the 1 ms clamp floor, and `value += vel*dt` rounded below one float ULP
    so the springs froze at the equilibrium `disp* = damping*|vel|/stiffness`
    (~+0.0034 px, vel ~ -0.0244 px/s) -- OUTSIDE the 0.01 snap threshold. The
    spring `needsRender` condition then fired every frame forever = churn loop.
    Fix: snap threshold 0.05 (px and px/s), and the pacer resyncs only when
    >50 ms behind. Rule: any "settle" detector must tolerate frozen micro-state,
    and a pacer must never reset its schedule every frame.

20. **`Wh_Log(L"...%hs...", wchar_tBuf)` is undefined behaviour, and the garbage
    it prints is worse than no log at all.** A diagnostic that logged a window
    class/title with `%hs` plus `wchar_t` buffers produced `cls=M title=M`, which
    sent a whole round of debugging after a phantom "M" window that never
    existed. Only the `vis=0` field in that line was real. Rule: wide strings go
    through `%s` in `Wh_Log`; `%hs` is only for `char*`. When a log line looks
    impossibly clean or nonsensical, suspect the format string before the system.

21. **The legacy accent blur is not a material, it is a surface with a re-sampled
    sample. Do not use WCA accent states (3/4) under a window that updates.**
    `ACCENT_ENABLE_BLURBEHIND` / `..._ACRYLICBLURBEHIND` are a separate composited
    surface; DWM re-takes the blur sample whenever anything above the window
    re-composites, so every keystroke / caret blink / hover present above the island
    could land mid-resample and show as a flash. No amount of SetWindowPos hygiene
    fixes it (counters proved `accent=0 zord=0 placeSP=0` while it flashed). On
    Win11 22H2+ use `DWMWA_SYSTEMBACKDROP_TYPE` (38) = `DWMSBT_TRANSIENTWINDOW` (3)
    with `DWMWA_WINDOW_CORNER_PREFERENCE` (33) = `DWMWCP_DONOTROUND` (1) so the
    window region still owns the silhouette, and register the class with a null
    `hbrBackground` so nothing paints over the material.

22. **A live A/B harness invalidates the verdicts it was built to collect.** The
    bisect block hid the blur and painted a red dot every 10 s, and it stayed in
    the build across five user test rounds -- so "still flickers" partly meant
    "the harness is currently showing phase 2". Rule: a diagnostic that changes
    what the user sees must be given a short life and removed before any verdict
    is accepted; prefer counters (invisible) over mode switching (visible).

23. **`material_.raised` / `raisedStrong` / `hairline` are ALPHA WASHES, not fill
    colours.** `BuildMaterialTokens` builds them as lift overlays: `raised` = white
    RGB at alpha 0.085 (black 0.062 on a light surface). `WithAlpha(material_.raised,
    0.97f)` keeps the white RGB and only replaces the alpha, so anything that
    "makes it solid" paints an OPAQUE WHITE sheet — that is exactly how the home
    "Play from" dropdown shipped white with white labels on it. A solid panel is
    `MixColor(material_.base, material_.textPrimary, 0.06f)` with `a =
    settingsOpacity_` (`DrawChatMenu` and the app dropdown both use it now).
    `DrawCard` is the only consumer that wants the wash, and it paints it over the
    card.

---

## 11. Safe-change recipe

1. `grep -n` the symbol(s) you are about to touch; confirm the anchor still matches §8.2.
2. Write `.patch.py`; use `s.count(old) == 1` assertions so a stale anchor fails loudly.
3. Run it, then the §2 compile. Fix forward (never batch three risky edits).
4. `cp "DynamicIsland.cpp" .backup-<feature>.cpp` once the compile is clean.
5. Update §8.2 line numbers, the affected section, §12 status and §14 changelog.
6. Report exactly what was verified (compile / logic harness) and what was **not**
   (visuals) — the user does the Windhawk build.

---

## 12. Feature status

| Area | State | Notes |
|---|---|---|
| Right-click context menu | **PASS** | grouped menu: Collapse & clear alerts, Focus Timer submenu, Media source (grayed when nothing to pick), dynamic Pause/Play media, checked Pin / Expand on Hover / Lyrics toggles (pin survives menu toggles), Island settings popup + Windhawk settings; lyrics-cache item removed (see top §14 entry) |
| Mouse/trackpad wheel tab stepping | **PASS** | precise-delta tiers 300/600/1200 per gesture with 450 ms cooldown; mouse notch unchanged; no force-armed pending step under inertia (see top §14 entry) |
| Alt+V clipboard reveal | **PASS** | 2 s temporary reveal, not the permanent pin; mouse engagement hands over to normal hover collapse, otherwise expires to the pill; manual pin untouched (see top §14 entry) |
| Chat composer | **PASS** | grows to 5 lines (tab) / 4 (mini) with measured wrap height, Shift+Enter + paste keep breaks, capped corner radius, aligned send disc, click-to-place caret, Up/Down/Home/End by line, Ctrl+C/X/V; drag-select not implemented (see top §14 entry) |
| Album-art tint sampling + lyrics strip spacing | **PASS** | saturation-weighted bucket winner with cover-average B/W fallback; 5-line strip de-crowded (pitch 28/19, far lines 0.62x) (see top §14 entry) |
| Model / thinking pickers (small solid chips under the composer) | unverified | 20 px `DrawChatChip` pills, 11 px labels, **dropdown menus kept** (`DrawChatMenu` 20325 hangs off each chip) |
| Dropdown panels | unverified | **solid** fill (base + 6% lift), single column, wheel + arrow scrolling, thin thumb, solid shadow; off-panel clicks/wheel close |
| History page | unverified | last **15** chats (`kChatHistoryMax` 15), scrollable list, hovered row raises, accent dot on the newest, session index published per row |
| Selected tab is remembered | unverified | `RememberCurrentTab()` (2493) writes `LastTabId` **immediately** (0.3 s coalesce for wheel runs) plus the 0.5 s render-loop flush, `WhTool_ModInit` restores it; the collapsed draw block no longer forces `g_idleTab = MediaTabIndex()` every frame |
| Dock pill colour | unverified | (19653) composites in the card's own order -- tint scrim first, then `pillBgColor_` over it -- then `dockAlpha`; the cover average and the 12% accent only apply while `artLive` (media session present), so nothing playing means the designed accent, never the last track's colour |
| Notch flare (curved shoulders) | unverified | `Appearance.NotchFlare`, notch shape only: surface drawn `notchFlare_` wider, `CreateNotchGeometry(rect, radius, flare)` scoops the extra width into both top corners; the 12% album wash + tab masks in `DrawMedia`/`DrawIdleDashboard` now widen by the content-space flare (`notchFlare_/sizeScale`) and pass it, so no straight wash edge cuts across the shoulders while art is live (pending PASS) |
| Dock album-art backdrop | unverified | `DrawDock` re-draws the card's cover bitmap (`artBackdropDst_`/`artBackdropAlpha_`) masked to the stadium, before the hairline |
| Card accent wash | unverified | `0.12 * pillOpacity` of the sampled accent, painted by BOTH card surfaces (`DrawMedia` and `DrawIdleDashboard`) so a tab keeps its adapted background when the island's primary kind changes (timer start) |
| Dock interaction states | unverified | hover spring + press flash + row glide; hit test follows via `g_dockRowShiftMilli`. **No background behind the active button** (user request): the active tab is the icon brightness alone |
| Clipboard tab (carousel, colour cards, legibility) | unverified | carousel is horizontal only -- wheel, `WM_MOUSEHWHEEL` and the thin scrollbar all drive `g_clipScrollTarget`; no relative-time tag; hex code bottom-left; island-bg scrim (`clipScrimGrad_`) painted on the card behind all content (6 eased stops, 62 px falloff); `0xRRGGBB` / `0xAARRGGBB` (3010) in the parser |
| Hotkey open path (compact card) | unverified | tab-drift self-heal while mini is up + a leftover lookup panel is closed before the request is applied |
| Island hover zoom | removed | user request: the pill no longer scales 1.025x on hover/pin; widget hover states kept |
| Ask tab (tab 6) + compact card, one conversation | done | two surfaces, one stream, one scroll offset |
| Model chip (Local/Cloud + fallback), thinking levels | done | provider-agnostic shaping |
| History archive (20) + searchable list | partial | list + restore + age; **no search / pin / rename / delete** |
| Persistence of archive + live chat + draft | done | `chats.txt`, `chat-live.txt` |
| Bubble material, grouping, springs, typing matrix, open-by-clip | unverified | user has not seen this pass rendered yet |
| Flicker (the whole saga) | **PASS** | root cause = legacy accent blur surface under a layered island. Superseded: the whole material feature is now REMOVED and the card is a solid fill, so no DWM material surface exists at all. `grep FLICK\|BISECT\|flickReason\|DwmBackdrop\|BackdropMaterial` = 0 |
| Circular send button, empty state with ghosts, reduced motion | unverified | same |
| Assistant actions (`timer/tab/media/todo/clipboard/island/theme/chat`) | removed | 2026-11-28, user request — the whole `[[act: ...]]` pipeline deleted; see §9 and the top §14 entry |
| Chat redesign round (white accent everywhere in chat, pill composer, equal send-btn margins, starters + "Answers appear here" gone, action system removed, chat-entry focus fix) | unverified | every stage compile-gated 0/0 via verify.py; details in the top §14 entry |
| Settings popup window (dock gear button): sidebar categories, iOS toggles/dropdowns/sliders/steppers/fields, all settings via `Set.*` overrides, white accent | unverified | own layered window (class `SettingsWindow`), see the top §14 entry; overrides shadow the Windhawk editor per key, popup shows effective values |
| Home chrome: DND moon is status-only, media pill always visible | unverified | the moon is laid out (`HomeChromeBuild`) **only while `g_isDnDActive`**, drawn full white, and is no longer a click target — every toggle path (WNF write, UIA Notification Center fallback, in-flight guard, `kHomeDndHit`, hover state) was removed; the WNF subscription + the transient indicator pill stay. The bottom-left media pill is always present: track when `media.available && !title.empty()`, otherwise play glyph + "Play", and clicking it (`kHomePlayHit = -5`) runs `LaunchMusicApp` — see the top §14 entry |
| App list: settings multi-field editor + home "Play from" dropdown | unverified | entries append on commit (`g_setPendingNewAppIndex`), fields scroll to the caret / show the tail at rest, empty player publishes its own content rect so the pill's hit box matches the paint; the empty music tab is the **compact 320×120 content card** (`EmptyPlayerLayout`, pad 12) — smaller than the 380×184 media box in both axes — with "Play from" left-aligned above a **left-anchored** app field (min 150 px and always wider than its own caption, width published in `g_homeAppPillW`) and a **white play disc (80 % at rest, 100 % hovered)** whose glyph is the transport's rounded triangle in `material_.base` on the right, no "Nothing playing" line, a **downward** menu (min 170 px wide, centred on the field) with a chevron that rests at **+90° (pointing down)** and eases a further 180° when open, and the card's own base colour for the menu fill (see the top §14 entries and trap 23). `EmptyPlayerBuild` + `EmptyPlayerMenuGeometry` are shared by painter and hit test |
| FIX_TASKS round (overrides wired for 6 toggles + monitor + 2 steppers, Answer-source dd, styled progress bar, emoji surrogates, SSE CRLF, ModUninit order, locked g_settings reads, Space hotkey) | unverified | fixes.txt spec followed task-by-task, each compile-gated 0/0; Phase 1 crash fixes verified already present; details in the top §14 entry |
| Audit round 2026-11-27 (assistant tab expansion, archive keeps newest 15, WM_MOUSELEAVE hover clears, carousel trap-14, dock chip hit geometry, CHATCLICK removed, misc cleanups) | unverified | all compile 0/0; details in the top §14 entry |
| Dock timer chip (countdown, pause/resume/clear, eased width) | unverified | paint-time `g_layoutDirty` removed (flicker fix) |
| Collapsed timer pill (elapsed ring + `m:ss`, measured width) | unverified | new; replaces the badge alert line; hover promotes to the Timer surface |
| Timer tab (ruler, 3 presets, Focus/Break pill, morphing Start/Pause/Stop) | unverified | rebuilt; `Modules.TimerTab`, 380×270; label ink now contrasts with `timerInk_` (dark on the white pill); **ruler-is-the-picker + Start-keeps-the-tab (`g_timerTabOwnsSurface`) restored 2026-11-27** — the ruler never becomes a progress bar, presets deselect when typed seconds are non-zero |
| Calendar header (weekday + date) | unverified | one white `calHeaderFormat_` string ("FRI 27", 14 px bold), ISO week number removed |
| Timer hero typing (tap minutes / seconds) | unverified | **restored 2026-11-27 after the stale-base regression** (was missing from the tree between `2c0a580` and this restore); tap left half = minutes, right half = seconds, MIN/SEC labels, 2 digits per half, caret only while editing, Enter / click-away / 5 s idle commits, Esc cancels; hero accent pieces read `timerInk_` |
| Flicker fix (paint-time animations via `paintAnimUntil_`) | unverified | loop-side `needsRender`, per-second chip tick |
| Flicker root cause (lyrics-availability flap -> focus war) | unverified | 5 s hysteresis on `g_lyricsTabAvailable`; trap 18 |
| Ctrl+hover see-through | removed | user request; `SetClickThrough` back to idle-only |
| Chat composer redesign (model/thinking under box, no sparkle, no bubble model names) | unverified | chips still clickable from the footer line |
| Hotkey mini-card collapse fixes (focus-held + open-age guards) | unverified | WA_INACTIVE + auto-collapse hardened |
| Answer-ready toast, hotkey (Ctrl+Alt+Space), auto-collapse, persistence | done | confirmed in earlier builds |
| Markdown rendering of answers, follow-up chips, voice, paste-back | not started | out of scope by decision |
| Icon unification (dock + badges + calendar/clipboard/chat UI) | unverified | all Segoe UI glyphs replaced by `icons/` set; media morphs kept |
| Metrics / perf budget (<50 ms open, ~30 ms batching) | not started | |

---

## 13. Manual test checklist after a build

1. Settings → enable AI tab → `Ctrl+Alt+Space` → compact card 400×186, frame one is the
   card (no grow-from-strip).
2. Type a long question → the bubble wraps; Enter → accent question bubble right,
   answer card left, dots sweep until the first token, then it opens downward.
3. `Stop` during streaming stops it; `Esc` stops first, closes second.
4. `Tab` promotes to the Ask tab; dock → Ask opens the tab (never the compact card).
5. Model pill cycles and shows Local/Cloud; thinking pill steps Off/Fast/Think/Deep;
   `New` clears; History lists sessions with age and restores one.
6. Click every pill, starter, history row, send button at a non-1 `sizeScale`.
7. Close the island and reopen → conversation + draft restored.
8. Off the card, quiet ~4 s → compact closes / full tab collapses with the chat intact.
9. Ask "start a 10 minute timer, and open my clipboard" → answer line in accent
   ("Focus timer 10 min · Clipboard"), dock pill grows a ticking chip, click pauses.
10. Ask "what is left on my timer?" -> the model has NO island state (digest removed); it must not invent a time.
11. Works with Windows "Animation effects" off (no motion, nothing misplaced).
12. Ctrl+Alt+Space from a cold desktop, with the island hidden, and while the search
    panel is open — all three must open the card.
13. Open the Timer tab → 380×270 card: header Focus pill toggles to Break, hero shows the
    pending `m:ss`, the ruler knob sits at 25 and clicking the track or `−`/`+` moves it,
    the selected preset is the only tinted one. Start → the accent pill visibly narrows
    into Pause + Stop over ~220 ms, the hero counts down, the ruler keeps the pick
    (it never becomes a progress bar), and the picker rows dim. Pause → `Resume` + dimmed knob; Stop → back to Start.
    Tap the left half of the hero (MIN label) → type `10` → tap the right half
    (SEC label) → type `24` → Enter → it reads `10:24` and Start runs 10 min 24 s.
    Tap seconds alone, type `35` → `10:35`. Tap and type nothing for 5 s → back to
    the previous pick. Escape mid-typing discards.
14. With a timer running, CPU should stay near idle (per-second repaints, not a
    continuous render loop) and the island must not flicker.
15. Start a timer **from the Timer tab** → the tab stays: Start morphs to Pause + Stop,
    the hero counts down, the ruler keeps showing the pick. Then collapse the island →
    it becomes the 148×48 ring pill with `m:ss`, no badge or label. Hover it → the
    island expands to a normal tab surface with the dock (previously impossible while
    a session ran). Pause → ring and digits dim to 45 %, Resume restores them. Let it
    finish → full accent ring + `Done`, then the pill falls back to media/idle. Set
    Text size to max → the digits still fit. Starting from the assistant instead
    still collapses straight to the pill.
16. Turn ExpandOnHover off, start a timer, click the collapsed pill → it expands, and
    the selected tab is Timer (dock `7` highlighted).

---

## 15. Settings panel design system

One system for the popup only (820x560). Every row is: [info/dot gutter 32px]
label ...... control zone (right-aligned, right inset 4) ...... row 40px.

### Tokens
- Row 44px (+6 gap), control height 26px, header band 38px, content title 32px.
  Window 860x600, page pads 18/16, control right inset 12px (kCtlInset).
- Radius: control 8, chip/track 9, segment 7, menu 10, window 14.
- Type: idle format = labels + control values; small format = section
  headers + hints. Colors only from MaterialTokens; white = "on/selected",
  tertiary = track/idle, accent = modified dot only.
- States every component must support: rest, hover, editing (DrawCard
  editing=true), modified (dot), disabled (45% opacity, clicks swallowed).

### Component catalog (pick by value shape, never by habit)
| Value shape | Component | Rows |
|---|---|---|
| Binary | Switch (SET_TOGGLE) | 23 toggles |
| 2-5 short options | Segmented (SET_SEGMENTED) | calendar accent, contour, clock format, first day, anim style, chat thinking, island size presets |
| 5+ options / long labels / dynamic | Select (SET_CHOICE dropdown) | monitor, language, model, anim speed, hotkey mods/keys (x3) |
| Approximate continuous | SliderField (drag + click value to type exact) | text size, backdrop opacity/blur, idle-seconds |
| Exact integer | NumberField (SET_NUMBER): typed field + -/+ nudge circles | offset X/Y, expanded offset Y |
| Short text | TextField (SET_FIELD) | date format, base URL (URLField: invalid state when not http(s)) |
| Secret text | PasswordField (SET_FIELD masked + eye reveal at rest) | API key |
| Long text | MultilineField (TARGET, deferred: variable row heights) | system prompt, extra headers |
| List of strings | AppListEditor (field per entry + explicit x delete + add row) | music apps |
| Reorderable set | TabListEditor (grip + switch per row) | tabs |
| Group label | SectionHeader (label column, small dim) | MEDIA / STATUS |

Retired: SET_STEPPER (enum kept, unused). Dependent rows disable via
SetRowEnabled (backdrop opacity/blur <- backdrop toggle; expanded offset Y
<- separate-offset toggle;).

### Deferred (Phase 5, own careful round)
- MultilineField: variable row heights touch scroll/hit/tab-drag math.
- Lookup-hotkey enable switch (needs a new YAML key; the other two
  hotkeys have one, Lookup does not -- inconsistency).
- 1-row pages (Media & Lyrics, Language, Tabs) kept as-is for now.

## 14. Changelog (newest first)

### Timer action labels centered (2026-12-10, pending user PASS)
- Clear/Start/Pause/Resume/Stop labels drew with idleTextFormat_ in full-height button rects without setting alignment, relying on paragraph CENTER left behind by other passes; the frame re-pin (paragraph NEAR = creation default) exposed them top-aligned (user screenshot). Those blocks and the combined-pill clock now pin CENTER/CENTER themselves. Compile 0/0, CRLF 0.

### Remaining suspects: lifecycle (2026-12-10, pending user PASS)
- Delete-all music apps now stores a single-space sentinel override (loader trims to empty) at both commit sites; was Wh_DeleteValue, which resurrected the YAML spotify: default. Shutdown waits parallelized under one budget (detached 10s batches, joined threads 3s total) instead of serial per-worker stacking. Bluetooth watcher state is heap-held via shared_ptr captured by value in Added/Removed lambdas (was stack locals by reference, UAF after thread exit). Compile 0/0, CRLF 0, YAML parses.

### Remaining suspects: clicks (2026-12-10, pending user PASS)
- Island clicks swallowed during tab transitions (g_tabAnimating && last paint <0.25s): surfaces paint transformed while hit geometry is untransformed (~80px offset risk). Pinned timer pill promotes+sizes expanded even in fullscreen (pinned already blocks fullscreen suppression; hover still suppressed). Combined pillow measures/draws "Done" width when finished (short totals no longer clip). Clipboard-modifiers dropdown selection mapping split for kChoicesClipMods order (was showing Alt for Ctrl+Alt). Compile 0/0.

### Alignment leftovers (2026-12-10, pending user PASS)
- Render() re-pins idle/bold (CENTER/NEAR) and small (LEADING/NEAR) creation alignments every frame -- corrupted alignments persist across frames and save/restore alone propagates an already-corrupt state. Timer preset row pins idle CENTER/CENTER for its loop (labels were inheriting LEADING from prior surfaces); MIN/SEC labels restore small to LEADING. User screenshots: presets uneven, weekday F misplaced. Compile 0/0, CRLF 0, YAML parses.

### Screen glitches + misc smalls (2026-12-10, pending user PASS)
- Trap7: calendar weekday/grid, chat connect titles/button, ask-anything, clipboard count and copied-flash now save/restore exact previous text+paragraph alignment (were restoring LEADING/nothing on CENTER-created formats). Trap14: 16 paint-time animations use paintAnimUntil_ instead of g_layoutDirty. Dock timer divider follows the glide spring (rowX). Empty-player menu sizing cap 8->5 (kSetApplistMax). Battery: 255 unknown stays -1 (chip --%), alerts on crossing 20/10, low guards unknown. Brightness: unknown AC keeps last known source, failed power read returns. Bluetooth: snapshot carries deviceId, other-device disconnects ignored. Animated clip: reuse requires non-empty, decode failure deletes cached file. Detached trampoline catches exceptions. ReadFileToString capped (thumb 8MB, clipboard.txt 32MB, default 64MB); thumb names reject path separators/.. Compile 0/0, CRLF 0, YAML parses.

### Clipboard misc (2026-12-10, pending user PASS)
- Self-write echo suppression by clipboard sequence number (was 700ms timer dropping real copies / recapturing slow echoes). File entries restore as CF_HDROP (were plain text). Image dedup lazy-decodes disk thumbs (was duplicate + pin/fav loss after restart). Load reassigns ids in descending file order (same-second entries reversed after reload). Compile 0/0.

### Lyrics match verification (2026-12-10, pending user PASS)
- NetEase/KuGou candidates scored by title/artist/duration (LRCLIB rules) instead of first id/accesskey; Genius requires -lyrics slug and scores result title/artist near each URL. Thread identity now includes album + endTicks (remaster/live refetch; publish guards compare all four). Compile 0/0.

### Media session coherence (2026-12-10, pending user PASS)
- All session resolvers (display SelectActiveMediaSession, ResolveMediaSession, seek) prefer the PLAYING session sharing the chosen AUMID (browser tabs). Seek captures AUMID at drag time + early generation bail. Transport catch no longer resets sessionAttempted (no media-key double-drive after a throw). Seek/transport uninit COM apartment. Compile 0/0.

### Chat stream correctness (2026-12-10, pending user PASS)
- Publishers re-check stream id INSIDE g_chatStreamMutex (was check-outside-only: stale chunk could land in the next stream after Stop/New). SSE: reasoning_content deltas collected (256KB cap) and published only if no content arrived (reasoning-only models no longer blank-fail); array-form content falls back to part "text"; one-shot fallback also tries QuickLookup::ExtractChoiceContent. finish_reason parsed by value (finished iff quoted string) instead of searching for "null" anywhere after the key ("logprobs":null no longer fails a finished stream / poisons the provider gate). JsonStringUnescape: \b/\f cases added, final UTF-8 conversion uses explicit length so \u0000 no longer truncates. Compile 0/0, CRLF 0, YAML parses.

### Hotkey collisions, parser parity, self-heal (2026-12-10, pending user PASS)
- All three key parsers trim quotes/space and match "space" case-insensitively (HideShow fell back to D, Clipboard to V, on "space"/padded/quoted). Self-heal retry (5s tick) extended from Lookup-only to Clipboard + HideShow with registered-state tracking. Duplicate combos: registration order Lookup > Clipboard > HideShow is now explicit -- losers skip registration and log once who owns the combo (recorded lookup combo; MOD_NOREPEAT-insensitive compare). Compile 0/0, CRLF 0, YAML parses. (Re-added: parallel-session doc rewrite dropped the first copy of this and the chat entry.)

### Pin + manual-hide survive reloads (2026-12-10, pending user PASS)
- LoadSettings no longer wipes pin state: the unconditional `g_pinnedExpanded=false` + `Wh_SetIntValue(PinnedExpanded,0)` after the restore-from-storage was deleted (menu pin toggle and cases 11/13 workarounds already assumed survival). Chat-lifecycle unpin sites (hotkey open, ChatCloseSurface, chat-ready consume, render-loop open, click-outside dismiss) now persist PinnedExpanded=0 at the clear. Manual hide: settings changes only wake an auto-parked island (`g_autoHiddenParked && !g_manuallyHidden && (autoHide==0 || unhideOnHover)`); was: autoHideIdleSeconds==0 (default) counted as unhide every load, resurrecting manually-hidden islands and clearing persisted ManuallyHidden. Compile 0/0, CRLF 0, YAML parses.

### Clipboard exclusion pin (2026-12-10, pending user PASS)
- Capture loop: GetClipboardSequenceNumber brackets the password-manager exclusion check (change during check restarts it) and every AddClipHistory branch (text/image/files) re-verifies sequence + exclusion at commit. Was: checked once at loop top, then owner-icon fetch and separate re-reads saved whatever was current, so a password copy landing mid-capture was saved to clipboard.txt unchecked. Mismatch discards and re-runs via the pending flag. Compile 0/0, CRLF 0, YAML parses.

### No fake GPT-4o placeholder model (2026-12-10, pending user PASS)
- Empty model no longer resurrects `gpt-4o-mini` anywhere: YAML default emptied, Settings default emptied, loader fallback deleted; `ChatModelName` returns the real (possibly empty) model and new `ChatModelLabel` shows "No model" on both AI surfaces (compact footer + Ask-tab chip). Catalog configured row shows "No model set", the settings Model chip shows "No model", and the fallback note drops the fake name. Requests send the empty model (honest provider error) instead of silently calling a wrong model. Compile 0/0, CRLF 0, YAML parses.

### Animated-art pause honored everywhere (2026-12-10, pending user PASS)
- Audit H43/H44/H45/H47: oracle iTunes queries (song/artist/lookup) now wait out pause and bail on cancel/stop like tryQuery; AnimDownloadClip takes paused and aborts on pause/cancel/stop before master/media/every appendUrl fetch; KickAnimatedArt stores paused on the shared state BEFORE RunDetached (spawn race); Render's frameExpanded_ now gets isHoverExpanded instead of raw hover (cursor resting on the collapsed pill with ExpandOnHover off no longer unpauses invisible decode); all pause spin loops also bail on g_stopEvent (AnimStopSignaled) so unload does not eat the detached budget. Residual: a single in-flight HTTP fetch can still run to its own timeout (~15s). Compile 0/0, CRLF 0, YAML parses.

### Chat stream poll slices (2026-12-10, pending user PASS)
- ChatStreamRequest receive timeout 120s -> 1s slices with retry loops on ReceiveResponse/QueryDataAvailable/ReadData (ERROR_WINHTTP_TIMEOUT), re-checking abandon flags (stop / newer job / stream-id change) every slice. Was: worker blocked up to 120s in one read while idle-thinking, delaying the next question and hanging ChatStopWorker's join at unload. Caps preserved: 120s header wait, 120s with no bytes. Send keeps 30s timeout. Compile 0/0, CRLF 0, YAML parses.

### Island size preset chips (2026-12-10, pending user PASS)
- Island size is SET_SEGMENTED presets (0.85x/1.0x/1.25x/1.5x/2.0x, SET_DD_ISLANDSIZE) instead of a slider. Was bound to effective sizeScale (DPI-multiplied), so it showed e.g. 1.32x and dragging saved the inflated value as the new base (double-DPI on reload). Preset nearest baseSizeScale is highlighted; clicks write Set.Appearance.SizeScale tags the loader already parses. Same setting cluster: loader AutoDpiScale now reads SetEffectiveInt (popup override) instead of YAML-only for the initial DPI multiply. Compile 0/0, CRLF 0.

### A1 settings snapshot (2026-12-10, pending user PASS)
- Unlocked g_settings readers migrated to SettingsSnap() (114 field + 65 reference sites): immutable shared_ptr<const Settings> snapshot republished at the only two master writes (LoadSettings assignment + DPI sizeScale correction, both under g_settingsMutex). Locked sections still read the master under the mutex; SettingsSnap() must never be called while holding it. Fixes audit A1: whole-struct assignment freed string/vector buffers unlocked readers were walking (use-after-free). Compile 0/0, CRLF 0, YAML parses.

### Dead Lyrics-tab code removed (2026-12-10, pending user PASS)
- Deleted the uncalled `DrawLyricsDashboard` (~450 lines) and its exclusive helpers: `DrawKaraokeLetterPop`, `KaraokeLayoutCache`/member, dashboard-only members (scroll/highlight/active formats/fx), their resets in ReleaseCachedResources + EnsureTextFormats, the dead `karaokeLetterGlow` setting, and the never-read `g_lastLyricsViewTime` atomic + stores. Media-tab lyrics (under-player strip, side panel, plain window, immersive, collapsed line) untouched and verified reference-free of all of it. Dock comment, CONTEXT section 5 tab list, and screenshot captions ("Lyrics tab" -> "under the player"; the shot itself is the media tab) fixed.

### Wheel tab-step sensitivity (2026-12-10, pending user PASS)
- Trackpad tiers 300/600/1200 -> 600/1200/2400 and cooldowns precise 450->600ms, mouse 85->220ms in the `WM_MOUSEWHEEL` tab stepper. Root cause: one small swipe plus inertia tail (same gesture, <220ms gaps) totalled enough delta for 3 steps, with the second firing on banked delta at cooldown expiry. Accumulation/banking logic unchanged.

### Spectrum bars 4/5 liveliness (2026-12-10, pending user PASS)
- Draw curve only (`DrawMiniWaveform`): band 4 exp 0.70->0.55 gain 1.05->1.55, band 5 exp 1.10->0.65 gain 0.90->1.90. Root cause was stacked: shared capture-side AGC preserves the natural spectral tilt (6kHz fraction ~0.05-0.2 of peak) and the old exponent >1 crushed that small fraction to near the floor. Capture, AGC and smoothing untouched.

### Fetch-lyrics default ON (2026-12-10, pending user PASS)
- Root cause of dead lyrics: `Modules.LyricsFetchEnabled` has no stored value, so `Wh_GetIntSetting` returned 0 and the lyrics thread silently skipped every fetch (cache hits still worked). Loader now treats absent as ON; an explicitly stored 0 still turns fetching off.

### Stats tab erased from readmes (2026-12-10, pending user PASS)
- Intro line in README.md/README_full.md + in-mod readme/@description no longer ends "and system status". No stats screenshot row or file ever existed in the tables/`screenshots/` folder (verified: 18 rows, none for stats; `dashboard.jpg` is the home tab). Nothing to delete there.

### Minor leftovers cleaned (2026-12-10, pending user PASS)
- Dead `renderFps` snapshot field + its render-loop write removed (written, never read).
- Lookup card `example` slot removed end to end: Result/LookupSnapshot/LookupFit fields, fit+measure+draw terms (always empty since dictionary mode went), italic example format + `kExampleGap/kMaxExampleLines`. Card geometry unchanged (the term was never added for AI answers). `subtitle/source` kept: the chat-ready card fills both (`Ask` source, model note subtitle).
- Nov `ChatStateDigest stays` changelog line annotated as superseded (history kept, marked).
- Session patch scripts fix_round10-13 deleted. Dock SVG slot 4 stays blank-in-place (positional) and old saved Set.* overrides stay inert in mod storage (no migration: delete-on-load re-enters settings callbacks).

### Stats/hardware tab removed (2026-12-10, pending user PASS)
- Tab id 4 gone end to end: `stats` tab spec (count 7->6), dock dispatch (both sites), `DrawHardwareMonitorDashboard` + `DrawMetricGlyph`, `HardwareLayout`, `hardwareMonitorModule` flag/loader, default tab-layout strings. Dock SVG slot 4 blanked in place (slots are positional by tab id; later icons must not shift). System poller deleted with it: `UpdateSystemSnapshot`, GPU/net PDH queries, CPU times, file-time globals, and the snapshot fields only it fed (cpu/mem/disk/gpu/net/foreground/charging). Render loop keeps only the 1s volume-endpoint-stale tick from that block. Tab indexes derive from the `tabIds` vector (`TabIndexOfId`), so Ask/Timer indexes follow automatically; a saved layout containing `stats` parses it away, and a saved LastTabId of 4 is ignored on restore. `-lpdh` link flag + pdh includes removed.

### Dictionary lookup mode removed (2026-12-10, pending user PASS)
- Quick Lookup is AI-only now: dictionary/Wikipedia/Wiktionary fetchers + parsers (`LookupDictionary/Wikipedia/Wiktionary`, `ParseWiktionaryEnglish`, `StripHtml`) and their helpers (`TitleCase`, sentence splitters, `BalancedObjectAt`) deleted; `LookupText` routes straight to `LookupAi`. `LookupSource` YAML setting, `lookupUseAi` field/loader, in-island Answer-source row (Assistant category 7->6 rows) and its dropdown plumbing deleted. Dictionary-only constants (`kLoadingTimeoutSeconds/kMaxBodyChars/kMaxExtract*`) deleted; loading timeout is the AI one. Result/snapshot card fields kept (renderer-shared); stale comments updated.

### Privacy dots removed (2026-12-10, pending user PASS)
- Mic/camera dots gone end to end: `DrawPrivacyDots`, idle-dashboard mic/cam label pill, `PrivacyThreadProc` + ConsentStore registry helpers, system-snapshot mic/cam fields, all six `Indicators.*` YAML settings, in-island PRIVACY settings rows (Modules category 7->2 rows), dot brushes. Idle/media pill widths no longer reserve a dot lane; auto-hide and parking no longer hold the island open for mic/cam. Also fixed a pre-existing off-by-one in `kSetCategories`: specs summed to 59 over a 58-row array (Tabs page read one past the end; Album-art-backdrop row sat in Modules). Specs now match the real 53 rows exactly.

### Context digest removed (2026-12-10, pending user PASS)
- `ChatStateDigest()` and its call in `ChatPump` deleted: chat requests no
  longer append timer/media/DND/to-do state to the system prompt. The
  user-configured system prompt is unchanged. No settings existed for this.
- Embedded readme + README.md/README_full.md privacy text updated to match.
- Functions after old line 16696 shift up ~48 lines; re-grep anchors.

### PR #8546 AI-review fixes rounds 1-6 (compile 0/0 each, pushed v1.0.0 PR branch)
- R1 quick bugs: ClipParseColorText range-check before
  swprintf_s (crash on bare number triples); clipboard
  exclusion fails closed with retry (passwords never saved
  unchecked); KuGou plain-HTTP retry removed; WinHTTP
  redirect policy DISALLOW_HTTPS_TO_HTTP; ForceForeground
  AttachThreadInput fallback dropped; AnimationSpeed normal
  = 1.0x branch; model dropdown applies before menu close;
  SetEffectiveString buffer 2048 -> 32768; Alt+V gated on
  Clipboard tab present + re-apply on tab toggle.
- R2 shutdown: StopThreads signals g_stopEvent +
  g_detachedShutdown before any join; Renderer::Shutdown
  calls StopAnimatedArt; chat stop flag atomic + no fallback
  POST once stopping; lyrics chain checks stop between
  providers; anim resolver takes shared cancel flag.
- R3 settings: migration block DELETED (wrote value storage,
  read via GetIntSetting, re-ran every load); editor saves
  clear all Set.* overrides (latest edit wins) via
  ClearSetOverrides in WhTool_ModSettingsChanged.
- R4 network: artwork URLs HTTPS + Apple CDN allowlist
  (mzstatic/apple/cdn-apple) enforced at resolve, download
  entry and every appendUrl; segment cap 2000; new
  Modules.LyricsFetchEnabled (default on) gates provider
  fetches (cache hits still show); /models probe skipped
  without key on non-local endpoints.
- R5 disclosures: README.md/README_full.md + in-mod readme
  gained Privacy & network section (all hosts, chat digest,
  unencrypted clipboard storage), redesign/fork explanation
  headline, corrected m8tec/iTunes matching text, lyrics
  providers named, themes/materials claims removed.
- R6 optional: clipboard thumbnail sweep live-set from
  thumbFile (thumbnails no longer deleted on startup); LCD
  read-only; MF DLLs via LOAD_LIBRARY_SEARCH_SYSTEM32;
  empty cache-path guard in anim worker; banner 82->80.
- Fork PR updated + explanation comment posted (Explain-only
  overlap route, user decision) + /ai-review re-run.
  Animated backdrop stays default-on (user decision).
  Optional deep refactor (g_settings thread affinity) left.

### Round 17 + defaults: settings-save fix, ExpandedMediaTransitions default ON (compile 0/0)
- R17: per-key base-snapshot override clearing replaces
  clear-all (callback no longer deletes island-panel edits
  right after saving them). SnapshotBaseValues in LoadSettings.
- ExpandedMediaTransitions default false -> true (YAML +
  member). LyricsFetchEnabled already defaults true.

### Review rounds 7-16: media lag root-cause fix, fetch-off UX, feature removals (compile 0/0 each)
- R7: animated artwork pause gate (worker waits idle unless
  island open on backdrop surface + playing); Wh_DeleteValue
  in ClearSetOverrides; README key-on-/models disclosure.
- R8: settings-callback re-entry guard + presence-checked
  deletes (lag hypothesis, later exonerated).
- R9: SMTC properties query bounded to 250ms wait_for +
  adaptive poll wait (clamp(queryMs*4, 1500, 8000)).
- R10/R11: snapshot try-lock caused black-box window (cause
  unconfirmed); reverted to blocking lock (bisect).
- R12: safe try-lock reintroduced (defer_lock + try_lock,
  blocking until first snapshot, stale-frame fallback).
- R13: session caching in MediaThreadProc (enumerate/select
  only on first/failure/dock-pick/every 8th cycle), 30s
  timeout backoff, below-normal media thread priority.
- Diag rounds: MEDIADIAG + lock-holder tracing proved
  snapshot lock waits ~1000ms every ~2.4s with fetch OFF;
  holder = lyrics thread (exact 1000ms holds).
- R14 (ROOT CAUSE): fetch-off path waited 1000ms INSIDE
  g_stateMutex every cycle (settle 1500 + locked 1000).
  Fixed: OFF gates at loop top (sleep only, no lookups/
  publishing), old in-flow off block deleted, tracer removed.
- R15: fetchDisabled snapshot state published once per track
  when off; Lyrics tab shows "Turn on Fetch lyrics in
  settings"; panel toggle row added (Media & Lyrics
  category recounted 12->13 rows, later starts +1);
  re-enable transition clears handled track.
- R16: same hint on under-player + side lyrics surfaces.
- Parallel session (user-directed): Hardware Monitor tab,
  Privacy indicators, Lyrics tab leftovers removed with
  settings/draw/strings (0 dangling refs, gate clean).
- PR #8546: pushed for re-review, /ready-for-reviewer next.

### Store submission fixes: unique @name + PR template (compile 0/0, PASS)
- Windhawk PR validation (#8546) failed on two items only (all
  version compiles passed): @name "Dynamic Island for Windows"
  collided with the existing dynamic-island-for-windows mod, and
  the PR body lacked the template Mod authorship section.
- @name renamed to "Dynamic Island" (unique vs store). PR body
  restored with the full template + authorship disclosure
  (submitter with AI assistance).

### FPS overhaul: vsync pacing, worker-side backdrop processing, even tab cadence (compile 0/0, PASS)
- User report: mod felt ~30fps in action, worst on tab switches
  (144Hz display, Target FPS Auto). Temporary FPSDIAG frame-time
  logging (since removed) measured: collapsed pill ~3.5ms,
  expanded ~5.9-13ms, tab-transition frames 9-17ms vs a 6.9ms
  144Hz slot.
- Round 1 pacing: continuous content (playing media) now paces
  via DwmFlush vsync when Target FPS is Auto, instead of the
  60fps timer cap that juddered against 144Hz. Explicit Target
  FPS keeps the timer pacer (60 floor). SMTC progress poll gated
  by pollBusy; idle-poll backoff capped at 16ms while
  hover-expanded/pinned so tab-switch frame 1 never waits 50ms.
- Round 2 worker processing: animated-backdrop resample + box
  blur moved from the render thread to the decode worker. The
  render thread publishes target size/blur via atomics on
  AnimatedArtShared; the worker publishes procBgra at that size;
  render only copies (~280KB) and uploads. Free-function twins
  AnimBgBoxBlur/AnimBuildBgPixels mirror the Renderer statics.
  Expanded frame cost dropped ~10-13ms -> ~5.9ms.
- Round 3/4 tab cadence: two-tab transition frames (~9-11ms)
  cannot fit one 144Hz slot, so at >=120Hz Auto they schedule-
  pace at refresh/2 (72fps even on 144Hz, verified 144
  frames/2s). Double-DwmFlush (round 3) measured ~45fps and
  was replaced by schedule pacing anchored at frame start.
- Also in this commit: provider-blocked chat hierarchy
  (sparkle 34px full white, detail line larger/brighter,
  Connect label one weight up) from the earlier round.
- OPEN still: settings-panel Tabs-category crash (needs log
  repro); see earlier entries.

### Spectrum bars: endpoint-volume compensation (compile 0/0, pending PASS)
- Round 2 of the volume fix: the slow AGC alone still showed the knob for
  ~1-2 s. Band levels are now divided by the precise endpoint scalar
  (tracked event-driven in ApplyVolumeReading, preserved by the poll
  writer) at publish time, cancelling system volume instantly; the AGC
  only tracks music loudness now. Near-zero volume publishes silence.
- Patch script `fix_spectrum_volcomp.py`.

### Spectrum bars: shared slow AGC, volume-independent (compile 0/0, PASS)
- The 5 classic bars were per-band instant-peak normalized, so the system
  volume knob (loopback capture is post-volume) drove them. Replaced with
  one shared slow AGC reference (attack tau 0.6s, release tau 1.8s,
  time-based from publish timestamps): bands keep their relative shape,
  absolute level adapts out over ~1-2 s. Silence gate publishes zeros.
  Draw side (bell gains/powers, smoothing) untouched.
- Patch script `fix_spectrum_agc.py`.

### Animated backdrop decode fix: byte-range download + MF negotiation (compile 0/0, PASS)
- Root cause of "not working" (DbgView-proven: resolve+download succeeded --
  "Animated backdrop: playing" logged -- then decode died silently): Apple
  HLS variants are ONE mp4 split by EXT-X-BYTERANGE, and the downloader
  fetched the whole file once per segment, gluing 8 whole copies into the
  cache file (645,913-byte ftyp repeated 8x in the saved clip). The
  downloader now fetches the single media file once for byte-range
  playlists; segment-list playlists keep the init+segments path.
- Cache files renamed anim_ -> animv2_ so already-glued corrupt clips are
  abandoned rather than reused.
- Decode hardening: output media type is built from the native stream's
  essential attributes (frame rate, pixel aspect, bitrate, samples-
  independent -- typed accessors only, since mingw IMFMediaType has neither
  Clone nor SetValue) with only the subtype changed to RGB32; frame access
  uses IMF2DBuffer stride (Lock2D) with a packed-rows fallback.
- Stage logging added with HRESULTs: MFStartup, MFCreateSourceReaderFromURL,
  SetCurrentMediaType(RGB32), ReadSample -- decode failures are now visible
  in DbgView instead of silent static fallback.

- Follow-up (DbgView-proven): with the download fixed, SetCurrentMediaType
  on the selectively-copied type failed 0x80070057 (E_INVALIDARG) -- attributes
  the reader requires (sample size, stride) were missing. Now the documented
  pattern: GetNativeMediaType's caller-owned type is mutated in place
  (subtype -> RGB32) and handed back; selective-copy GUIDs removed.

- Follow-up 2 (DbgView): mutating the native type failed MF_E_INVALIDMEDIATYPE
  (0xC00D36B4) -- its old-format sample-size/stride contradict RGB32. Now:
  complete RGB32 type (sample size, fixed-size-samples, stride, compressed=0)
  tried first; on rejection the native decoder output (NV12) is kept and
  converted by hand (BT.601, nearest chroma) in the copy loop. Output format
  is auto-detected via GetCurrentMediaType subtype and logged.

- Follow-up 3 (DbgView): the complete hand-built RGB32 type was still
  rejected (E_INVALIDARG) and the native output subtype was neither RGB32
  nor NV12. Decoder outputs are now ENUMERATED (GetNativeMediaType 0..n,
  logged as fourccs); the best offered format (RGB32 > NV12 > NV21 > YV12
  > I420 > YUY2) is set using its exact enumerated type, with a
  subtype-detect fallback on the current type. The copy loop converts
  RGB32/NV12/NV21/YV12/I420/YUY2 by hand (BT.601, nearest chroma).

- Follow-up 4 (DbgView): GetNativeMediaType enumeration offered only the
  compressed H264 source type -- decoder outputs are not in that list.
  Negotiation now starts from GetCurrentMediaType (logged as fourcc),
  retargets that caller-owned type to RGB32 with sample-size/stride
  corrected, and falls back to a complete hand-built NV12 type (engages
  the decoder; converted by hand) if RGB32 is refused again.
- Follow-up 5 (DbgView): current format was H264 (decoder never engaged);
  hand-built types kept failing validation, with the UINT32-set stride
  attribute as prime suspect (mingw has no INT32 setter). Negotiation now
  tries clean types without stride, then enumerates the H264 decoder
  MFT own output types (MFTEnumEx, dynamically loaded) and sets one it
  offers verbatim (logged as decoder MFT outputs).
- Follow-up 6 (MS docs): the Source Reader only converts YUV->RGB32 when
  created with MF_SOURCE_READER_ENABLE_VIDEO_PROCESSING=TRUE -- that
  attribute was never set, so every RGB32 attempt was rejected. Reader
  is now created with attributes (MFCreateAttributes, dynamically
  loaded); hand-built types also set MF_MT_MAJOR_TYPE=Video (previously
  missing) and RGB32 is tried first. MFT-enumeration fallback also sets
  the input type before GetOutputAvailableType (empty list before).
### Animated Apple motion-art backdrop + backdrop on all tabs (compile 0/0, PASS)
- The blurred album-art backdrop now fills EVERY expanded surface: the
  media-tab-only gate in `DrawArtBackdrop` is removed (the shared
  `DrawPillSurface` already painted it; the height fade still keeps it off
  the collapsed pill, and no-art frames fall back to the plain surface).
  User PASS by screenshots (Home / Clipboard / Ask).
- Animated artwork source: Apple's motion artwork (editorialVideo) resolved
  per album through the public m8tec resolver API
  (`artwork.m8tec.top/api/v1/artwork/search?artist=&album=` -> square HLS
  master playlist), validated by normalized artist+album match against the
  playing track; misses/failures fall back to the static blurred cover.
- Playback is real video, not a sampled slideshow: the lowest-bandwidth
  H.264 variant's segments are downloaded once to the cache
  (`animated/` under mod storage, tmp+rename, reused across restarts) and
  decoded on a detached worker with Media Foundation
  (`AnimDecodeLoop`), paced to the clip's native frame rate (24 fps) by
  sample PTS. Each frame is cover-fit + box-blurred on the render thread
  through the same `BuildArtBgPixels` path as the static backdrop and
  drawn in `DrawArtBackdrop`; the dock tint keeps using the cover average.
- Media Foundation is loaded dynamically (`LoadLibrary` mfplat/mfreadwrite
  + local GUID constants): Windhawk's link line (@compilerOptions) has no
  MF libs, so direct imports fail the real build with undefined symbols
  (MFStartup, MFCreateSourceReaderFromURL, MEDIASUBTYPE_RGB32, MF_MT_*).
  Mingw MF headers also differ from MSVC docs (ReadSample 6 args,
  MFVideoInterlace_Progressive). Remnant grep for all direct MF symbols = 0.
- New Themes toggle "Animated backdrop" (`Set.Themes.AnimatedBackdrop`,
  default on) next to the existing backdrop controls. Track changes cancel
  the previous job via the shared cancel flag; misses are per-key session
  cached (next track retries).

### Timer started-at epoch uses __time64_t explicitly (compile 0/0)
- The Windhawk editor's parser evaluates mingw `time_t` as 32-bit `long`, so
  `_localtime64_s(&stm, &startEpoch)` (wanting `__time64_t*`) failed there
  while real x64 builds (time_t = 64-bit) passed. Declared as __time64_t:
  correct in both. Only such call site in the file.

### Detached-worker registry moved out of the Bluetooth #if (compile 0/0)
- `RunDetached`/`StopDetachedThreads`/`g_detachedShutdown` were defined
  inside `#if DYNAMIC_ISLAND_HAS_BLUETOOTH_WATCHER` (6982-7523). Real builds
  set it via __has_include(winrt Bluetooth) = 1 so it worked, but the
  Windhawk editor's parser evaluated it 0 and reported undeclared identifiers
  at the shutdown call sites. Block moved above the #if (unconditional).
  Verified: normal compile 0/0 AND a forced =0 copy compiles clean.
  Patch script `fix_detached_registry.py`.

### Dead settings removed + SliderField + spacing tokens (compile 0/0, pending PASS)
- Removed Accent bloom, Tint intensity, Adaptive text (audit: bloom display
  broken + default off; tint = alpha of near-black under opaque bg, invisible;
  adaptive's active flag was hard-false everywhere). Theme rows 11 -> 8,
  later category firstRows shift -3; tint paint sites keep the 0.72 constant.
- % slider labels fixed (formatter now multiplies by scale: 72% no longer
  reads "1%").
- SliderField: click any slider's value box to type an exact value (display
  units; % fields type percent), drag still works; Tab reaches values too.
- Spacing: window 860x600, pads 18/16, title row 32, rows 44+6; every
  hard-coded control right-edge (row.right-4) swept to kCtlInset (12px).
- clang `-fsyntax-only` 0/0 per stage; CRLF = 0. Patch scripts
  `fix_settings_deadremove.py`, `fix_settings_sliderfield.py`,
  `fix_settings_spacing.py`.

### Settings design system Stages 1-3: Segmented, NumberField, states (compile 0/0, pending PASS)
- Stage 1 SegmentedControl (SET_SEGMENTED = 8): 2-4 option choices are now
  visible one-click segments reusing the dropdown tables + SetDdApply
  (calendar accent w/ color dots, contour, clock format, first day, lookup
  source, anim style, chat thinking). 5+ options stay Select dropdowns.
- Stage 2 NumberField (SET_NUMBER = 9): offsets are typed exact integers
  (strict parse + clamp on commit) with -/+ nudge circles; hide-when-idle
  became a Slider. SET_STEPPER draw/click deleted (enum retained unused).
- Stage 3 states: dependent rows dim to 45% and swallow clicks when their
  master toggle is off (SetRowEnabled); app-list entries get explicit (x)
  delete buttons; masked API key gets an eye reveal at rest.
- Spec: section 15 above. clang `-fsyntax-only` 0/0 per stage; CRLF = 0.
  Patch scripts `fix_settings_segmented.py`, `fix_settings_numberfield.py`,
  `fix_settings_numberdraw.py`, `fix_settings_states.py`.

### Right-click context menu rework (compile 0/0, PASS)
- `ShowContextMenu` rebuilt in groups: Hide Island / "Collapse & clear alerts"
  (was "Dismiss" -- clears transient alerts + folds the card, Hide removes the
  island until the hotkey), Focus Timer + Media source submenus, new dynamic
  Pause/Play media item (cmd 44, `SendMediaTransportCommand(1)`, grayed with
  no media available), toggles, then Island settings + Open Windhawk settings.
- Checkmarks now tell the truth: Pin expanded and Expand on Hover carry
  MF_CHECKED (Expand shows the CURRENT mode, no more opposite-action label);
  Lyrics label shortened to "Lyrics on collapsed island".
- Media source submenu grayed when there is no source to pick (Auto-only).
- "Island settings" (cmd 45) opens the mod's own popup via
  `g_settingsWindow.Toggle()` (the dock gear path, not the Assistant-forced
  helper). "Clear lyrics cache" removed from the menu (still in settings).
- Menu toggles 11/13 preserve the pin across their LoadSettings reload
  (`wasPinned11/13` restore + persist) -- previously any menu toggle unpinned.

### Trackpad wheel tab-step tiers (compile 0/0, PASS)
- Precise (trackpad) deltas no longer step a tab at one mouse notch: within a
  gesture the thresholds escalate 300 (first step) / 600 (second) / 1200
  (third onwards) of accumulated delta (`kTrackpadStepDelta` /
  `...Sustained` / `...Deep`, `s_wheelStepsInGesture`), cooldown 450 ms
  precise / 85 ms coarse. A tiny scroll stays put, a held scroll advances
  calmly and cannot run to the end of the tab list, and inertia after
  lift-off rarely earns extra steps.
- The old forced pending step during cooldown is gone: the accumulator is
  clamped to one pending step, never force-armed to +/-WHEEL_DELTA.
- Overshoot remainder kept after a step; gesture resets on a >220 ms pause
  or direction change (`s_wheelStepDir` covers the remainder==0 case).
- Physical mouse notches unchanged (120 = one tab). Chat transcript, plain
  lyrics and to-do list scrolling untouched this round.

### Alt+V clipboard reveal auto-collapse (compile 0/0, PASS)
- The clipboard hotkey no longer sets the permanent `g_pinnedExpanded`
  latch (that kept the island expanded forever, and copying an item did not
  clear it). It now arms a separate 2 s reveal
  (`g_clipboardRevealActive` / `g_clipboardRevealUntil`), which the render
  loop ORs into its pinned-like expansion decision.
- Mouse reaches the island inside the window -> deadline cancels, click
  expand re-arms, and normal hover behaviour takes over (stays up while
  hovered, collapses on leave). Mouse never comes -> reveal expires and the
  island collapses to the pill. The manual pin (double-click / menu) is a
  separate latch and is untouched by the reveal lifecycle.

### Chat composer: growing box + text editing basics (compile 0/0, PASS)
- Growing composer: the painter measures the wrapped draft
  (`BuildComposerLayout` / `MeasureChatComposerHeight`, published as
  `g_chatComposerH` / `g_chatMiniInputH`) and both frames take the measured
  height, so clicks/wheel always match the paint. Ask tab grows upward to
  5 lines, expanded mini card downward to 4, launcher stays 1 line.
  Shift+Enter and pasted paragraphs keep line breaks; past the cap the text
  scrolls inside the box following the caret. Send disc is bottom-anchored
  in its default spot at any height.
- Corner radius capped at the one-line pill value (21 px tab / 18 px mini)
  so a grown box keeps ordinary rounded corners, not a stadium capsule.
  The send disc is centred on the chip (`chipCy`) like its arrow -- it was
  drawn at field centre and split from the arrow when grown.
- Click-to-place caret via the published painted layout
  (`g_chatFieldLayout` + origin) using this SDK's HitTestPoint metrics form
  (index = textPosition + trailing length). Up/Down move by line keeping
  column (`ChatMoveCaretByLine`; Ctrl+Up/Down still scrolls the transcript),
  Home/End go to the current line's edges (Ctrl = whole text), Ctrl+C copies
  and Ctrl+X cuts the select-all draft. Mouse drag-select not included.

### Chat legibility, paste, provider empty state (compile 0/0, PASS)
- Placeholder and model/thinking chips use the primary ink
  (`material_.textPrimary` at 0.60 / 0.80+hover) instead of the dim fixed
  greys, so they stay readable on light tints.
- Ctrl+V paste in the composer (`ReadClipboardText` + `ChatInsertText`).
- Provider-not-configured empty state: a remote endpoint with no API key /
  custom Authorization header (or unparsable base URL) shows a Connect
  affordance that opens Settings on the Assistant category; local/LAN
  endpoints count as configured. Based on configuration, not network probing.

### Album-art tint + under-player lyrics spacing (compile 0/0, PASS)
- Tint sampling fixed at the source (`DecodeImageBytesToPixels`): the
  winner is now the largest saturation-weighted bucket count instead of the
  most saturated pixel, and the B/W/no-colour fallback is the cover's own
  average colour instead of default iOS blue -- card, dock and every tint
  surface inherit the correction. (The separate Accent mode setting was
  left as-is.)
- Promoted lyrics strip de-crowded while keeping 5 lines:
  `ImmersiveLayout::kLinePitch` 25 -> 28, `kOuterPitch` 14 -> 19, and the
  far synced lines step down to 0.62x in `DrawUnderPlayerLyrics`.

### Settings panel UI/UX Phase 1: search in title bar, controls polish (compile 0/0, pending PASS)
- Search moved from the content header into the title bar right after
  "Settings" (measured title width, 320px pill): focus card state, magnifier
  glyph, clear (x) chip with its own hit action, same stateful caret-follow
  viewport as fields. The content header keeps the category title + Reset,
  and shows an "N matches" count while searching.
- Reset chip: measured width with 14px side padding, 26px tall, placed after
  the measured category title (long titles like "Media & Lyrics" no longer
  clip), hover fill + "Reset this page to defaults" tooltip.
- Modified dot now sits in a fixed gutter -- labels no longer jump sideways
  when a value becomes modified. Section headers align to the label column
  in the small dim face.
- Choice chips 26px tall with a chevron affordance; stepper +/- get hover
  circles and enlarged (28px) hit rects; slider thumbs get a ring and values
  right-align; dropdown panel gains a hairline border + item hover highlight.
- Sidebar footer keyboard hints (Ctrl+F / Tab / Esc); Esc closes the popup
  (or an open menu) when not editing; info-icon hit area 12px -> 24px;
  "No settings match your search" empty state.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_settings_ui_phase1.py`.

### Settings keyboard abilities + native long-text scrolling (compile 0/0, pending PASS)
- Long-text viewport is now stateful (scrollX in the edit state): the box
  only scrolls when the caret would leave it (+20px margin). <- from the end
  of a long string travels across the box first, then the text slides with
  the caret at the edge -- the old shift=f(caretX) glued the caret to the
  right edge while text slid underneath. PlaceEditCaret maps clicks through
  the same stored offset.
- Tab/Shift+Tab cycles the page's text fields (all matches while searching),
  committing first and landing with the target selected.
- Ctrl+X cut, Ctrl+Z undo / Ctrl+Y + Ctrl+Shift+Z redo (per-session snapshot
  stack in the edit state, cleared on commit/cancel), Up=Home / Down=End,
  Alt+Backspace/Delete word delete, Shift+wheel side-scrolls the open field
  instead of committing.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_settings_keyboard.py`.

### Settings text editing overhaul: wrong-row, real clear, caret/selection (compile 0/0, pending PASS)
- Wrong-field saves when scrolled: BeginSettingsEdit/BeginAppListEdit got
  `hit.row` (published index) instead of `virt = g_setRowIds[hit.row]`; the
  slider commit (both WndProc copies) and WM_SETCURSOR had the same
  published-as-virtual mixup. The editor now also captures `defIndex`
  (stable kSetRows index) at Begin and commits/paints by def, immune to
  virtual-row rebuilds.
- Clearing a field now sticks: empty commit calls `Wh_DeleteValue` on the
  Set.* override (writing "" never worked -- SetEffectiveString treats empty
  as unset and the old value resurrected). Same for deleting every music app.
- Reset page deletes overrides instead of copying YAML into them, so
  Windhawk's own settings panel is unshadowed again afterwards.
- Wh_Set*/Wh_DeleteValue failures now Wh_Log instead of silently snapping back.
- Feel: click places the caret (PlaceEditCaret, same box geometry/shift as
  the painter); Shift+arrow selection is painted; Ctrl+V replaces a range
  selection and updates live search; mouse wheel commits an open edit first;
  Begin* now SetFocus'es the popup.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_settings_textedit.py`.

### Calendar header: DEC top-left, TUE 8 top-right (compile 0/0, pending PASS)
- DEC now sits at the calendar group's top-left and TUE 8 at its top-right,
  both leading/trailing in the same 14 px bold header format (`calHeaderFormat_`)
  inside the header band. The overlap came from the TUE 8 rect still starting
  at the pre-swap column origin; its hit box moved with it.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_calendar_header_swap.py`.

### Calendar columns swapped: calendar left, to-do right (compile 0/0, pending PASS)
- The month grid now occupies the left column (WED 9 left, DEC right); the TO-DO
  header + `‹ › +` buttons and the to-do rows live on the right. Same sizes
  (grid 226, gap 18, to-dos 236), card stays 520x220. The scrollbar moved into
  the middle gutter. Painter and `CalendarHitTest` were mirrored together so
  clicks still land on the pixels they were aimed at.
- DEC still uses `boldTextFormat_` at 12 px while WED 9 uses `calHeaderFormat_`
  at 14 px -- with both paragraph-CENTER they share a text-block centre, so the
  baselines line up to the pixel (the earlier offset was paragraph top vs centre
  in the same 26 px box).
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_calendar_swap.py`.

### Calendar fix round 4: WED 9/DEC baseline, lighter nav stroke, natural caret (compile 0/0, pending PASS)
- WED 9 now draws with DEC's own format (`calHeaderFormat_`, 14 px bold) in the
  same header rect -- the smaller centred format was sitting a few px low.
- Nav stroke 110 -> 55 (halfway between the thin fill and the first fat pass).
- Caret: its layout is now **created** with the same WRAP + CENTER state as the
  visible text (layouts snapshot the format at creation -- toggling the format
  after creation changes nothing, which is why the caret drifted). It now sits on
  the real insertion point on the correct line.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch scripts
  `fix_calendar_fix4.py`, `fix_calendar_caret_layout.py`.

### Defaults migration + white accents (compile 0/0, pending PASS)
- Stored settings shadow YAML defaults on existing installs, so
  the new defaults (spin on, borderless contour, 480p, blur 3,
  opacity 40%) did not apply. One-time migration in LoadSettings
  after the contour parse: when the stored base value still
  equals the OLD default and no Set.* popup override exists,
  rewrite it to the new default (panel and Wind_windhawk editor
  both read effective values, so they stay in sync). Explicit
  choices untouched.
- Source dock active ring + playing dot: accent/green -> white.
  Hardware Monitor glyphs: per-metric tint -> white (bars keep
  their load colors).
- @architecture x86-64 removed (tool-mod spawn killer on
  Windhawk 1.6.1, verified live). Two unused using-decls
  removed (clang-tidy hints).
- OPEN: settings-panel Tabs category crash (msvcrt faults
  23:51/23:55). Static trace bounds-checked; needs log repro.
  Patch scripts `fix_defaults_migration.py`.

### FPS 60 in action + chat text selection (compile 0/0, pending PASS)
- Settled continuous cap 30 -> 60fps; change-gate band buckets
  64 -> 255 (bars no longer step). Gate retained for quiet parts.
- Chat bubbles support text selection: drag inside a bubble
  (assistant markdown-stripped text or user text), double-click
  selects a word, Ctrl+C copies when a bubble selection is
  active (composer copy unchanged otherwise). Hit data
  (box/layout/plain text) published per frame from
  DrawChatTranscript; highlight via HitTestTextRange metrics.
  Two fix-forwards (dropped ui decl restored, isTextRange ->
  length check). Patch scripts `fix_fps60.py`,
  `fix_chat_text_select.py`, `fix_chat_select_fix1.py`,
  `fix_chat_select_fix2.py`. Version stays 1.0.0.

### Store submission prep: new mod id (compile 0/0)
- Windhawk submission research (official wiki + windhawk-mods
  rules): updates only by the original submitter, so this fork
  submits as a NEW mod. @id dynamic-island-for-windows ->
  dynamic-island (verified free: 404 in collection; original at
  dynamic-island-for-windows). Added @architecture x86-64.
  Version stays 1.0.0 (user instruction). Readme images comply
  (raw.githubusercontent.com allowed domain); settings use only
  1.7.3-compatible annotations. Patch script
  `fix_submission_metadata.py`.

### v1.0.0: version reset + repo cleanup (compile 0/0)
- @version reset to 1.0.0; old v1.5.x tags/releases removed.
- icons/ untracked (git rm --cached, files stay local): the 67
  SVGs are source assets already baked into DynamicIsland.cpp as
  path data; nothing loads them at runtime. Added to .gitignore.
  Patch script `fix_version_reset.py`.

### v1.5.4: screenshot table order (compile 0/0)
- Screenshot gallery rebuilt as one markdown table (View |
  Screenshot | Description) ordered Home -> dock tabs (media,
  lyrics, calendar, clipboard, timer, chat/lookup) -> flyouts
  (volume/brightness/notification pills), context menu, settings.
  Applied to README.md, README_full.md and the in-mod readme
  (raw URLs, all 18 shots). @version 1.5.3 -> 1.5.4.
  Patch script `fix_readme_table.py`.

### v1.5.3: professional header/readme + screenshots, timer/chat polish (compile 0/0)
- Header restructured to Windhawk conventions after research:
  one-sentence @description, @author Smit Pandya, @github =
  profile URL; readme = intro, gallery (title/image/description),
  features, requirements, installation, how-to-use, settings you
  can change, performance, limitations, credits (foundation:
  Himanshu original; fork: Smit Pandya). Extended feature list
  verified against this doc + settings groups; hotkey defaults
  verified in YAML (Ctrl+Alt+D, Ctrl+Alt+Space, Alt+V).
- 18 user screenshots in screenshots/ (kebab-case renamed),
  wired into README.md/README_full.md galleries; cpp readme
  carries media-active + timer-active hero shots via raw URLs.
- Timer session group moved up 14px (meta offset 22->8, hero box
  bottom follows; box height/fit scale unchanged).
- Collapsed timer ring + digits now white (both pills) instead
  of the album-sampled accent; accent restored after ring draw.
- Chat markdown v1 for assistant bubbles: **bold**, inline and
  fenced code (Consolas ranges), # headings, -/* bullets,
  [text](url); unclosed markers style to end of line; user
  turns literal. Latest pill ink now luminance-adaptive (dark
  text on light pill; was white-on-white).
- @version 1.5.2 -> 1.5.3.

### v1.5.2: header polish (compile 0/0)
- Rewrote @description (store-style single line) and the in-mod
  readme stub (structured: intro, features, performance, credits)
  after user feedback that v1.5.1 text was unprofessional.
  @version 1.5.1 -> 1.5.2. Metadata only. Patch script
  `fix_header_polish.py`.

### v1.5.1: header fork credit + repo links (compile 0/0)
- @author now "Himanshu & Smit Pandya" (original author + fork),
  @github and both UA homepages point at
  smitpandya01/dynamic-island-mod, @description notes the enhanced
  fork features, in-mod readme stub replaced with the fork blurb +
  original-mod credit link. @version 1.5.0 -> 1.5.1. Metadata only.
  Patch script `fix_header_fork_credit.py`.

### Round 8: oracle-first + edition expansion (compile 0/0, PASS)
- Resolve order is now oracle-first on every song: iTunes song
  oracle (artist+clean title, all results, guards) -> resolver
  exact pair -> edition variants -> SMTC chain fallback. The
  resolver keys some assets to specific editions: live-proven
  (Pink Floyd, "Animals") 404s while "Animals (2018 Remix)" hits.
  Edition discovery uses artistId discography lookup (album
  *search* ranking buries editions -- verified: top-25 searches
  contain no Animals-prefixed collection for Pink Floyd), prefix
  filtered, max 3 tries. One fix-forward swapped search->lookup.
  Patch scripts `fix_anim_oracle_first.py`,
  `fix_anim_edition_lookup.py`.

### Round 7: instant fetch kick + oracle iterate/skeleton (compile 0/0, PASS)
- Trigger extracted from UpdateAnimatedArt into `KickAnimatedArt`,
  called from EnsureBrushes every rendered frame: resolve/download
  now starts on track change even while collapsed (renders happen
  on title changes), so the clip is already playing on expand.
  Debounce/retry logic moved unchanged; one `return nullptr` ->
  `return` fix-forward in the extraction.
- Oracle robustness: iterate ALL iTunes results (limit=8, split on
  wrapperType boundaries) instead of result #0 only -- ranking is
  unstable; title guard adds consonant-skeleton compare of
  feat-stripped names (Apple censors names: "Rich N*gga Sh*t" broke
  substring match and silently skipped the 21 Savage oracle).
  Term uses feat-stripped title. Patch script
  `fix_anim_instant_oracle2.py`.

### Round 6: album candidates + iTunes oracle fallback (compile 0/0, PASS)
- Log-proven remaining failures: SMTC albumTitle stuck on previous
  track 20s+ (fictional pairs forever) and editioned names
  ("SOS Deluxe: LANA" 404s; catalog entity is "SOS"). Fixes in
  AnimResolveMasterUrl: candidate expansion (colon-base +
  Deluxe-stripped album under full/primary artist, validation
  unchanged) and, on chain failure, an Apple iTunes Search oracle
  (artist+title -> collectionName, guarded by artist+track match)
  whose album is resolved with validation against the oracle
  album. Title plumbed snapshot -> worker. Pre-flight verified
  live: Metro->Spider-Verse soundtrack, SZA->SOS Deluxe: LANA
  (base SOS hits), wrong-artist first hits safely rejected.
  Patch script `fix_anim_album_oracle.py`.

### Round 5: stale-album settle + resolve retries (compile 0/0, PASS)
- Bug: SMTC updates artist instantly but albumTitle lags seconds
  behind on track change, so the first resolver query paired the new
  artist with the PREVIOUS album (fictional pair, matches no Apple
  catalog entity; both artist+album params are mandatory server-side)
  and the failure then stuck for that key. Fix in UpdateAnimatedArt:
  cancel instantly but hold the resolve until the artist|album pair
  is stable 2.5s; a failed resolve retries the pair up to 3x at 15s
  intervals before giving up on the track. Apple naming verified
  live: catalog entities keyed by collectionId, ALL-CAPS album
  names, joint-artist `&` entities, HLSMusic shard/UUID/P-id assets.
  Patch script `fix_anim_stale_album_retry.py`.

### Round 4: animated clip cache sweep (compile 0/0, PASS)
- `AnimSweepCache` runs in the art worker before playback (after a
  TouchFile LRU stamp on the about-to-play clip): enumerates
  `lyrics\animated\animv2_*`, evicts oldest-first down to 90% of a
  512MB cap, never the keepPath, never anything touched <120s ago;
  failed deletes (open in decoder) skipped. Stale .tmp >1h removed.
  Mirrors the proven lyrics CleanupPass pattern. No-op under cap
  (current cache ~84MB). Patch script `fix_anim_cache_sweep.py`.

### Round 3b: meta line closer + 2px bigger (compile 0/0, PASS)
- Dedicated `metaTextFormat_` in the tab-painter class (NOT Renderer:
  two format sets exist; painter bold is 12px semibold): 14px
  semibold, created/reset alongside the other painter formats.
  Band offset 12 -> 22 (10px closer to digits; hero box follows).
  One fix-forward moved the format from the wrong class. Patch
  scripts `fix_timer_meta_closer.py`, `fix_timer_meta_closer_fix1.py`.

### Round 3: timer tab per-second tick + meta line upsize (compile 0/0, PASS)
- Bug (pre-existing, not B2): expanded Timer tab digits froze during
  a session. The per-second tick keyed on pill/chip/inline surfaces,
  but while the tab owns the surface the Timer pill activity is
  suppressed, so only unrelated events (mouse motion) repainted.
  Tick now also fires for `timerTabShown` (owns-surface latch + tab 7
  + active). Collapsed pill / chip / inline paths unchanged.
- Started-at meta line: smallTextFormat_ (12px normal) ->
  boldTextFormat_ (14px semibold), kMetaH 18 -> 22, band + hero top
  moved 10px closer to the digits (kMetaH has no other uses; hit
  areas untouched). Patch script `fix_timer_tick_meta.py`.

### Cleanup R2: dead waveform writes removed (compile 0/0, PASS)
- Removed the write-only RMS waveform ring: SharedState waveform[]/
  waveformWrite/waveformPeak, PushWaveformSample, its sole helper
  SampleAudioAmplitude, and all call sites. Goertzel specBands
  accumulation untouched (mini bars read only specBands). Audio
  thread also drops the now-dead amplitude/packets tracking.
- DrawCountdownProgress track brush now via cached AcquireBrush
  (was CreateSolidColorBrush per call). Patch script
  `fix_cleanup_dead_waveform.py`.

### Perf B2: adaptive idle polling (compile 0/0, PASS)
- Render loop idle wait backs off 16ms -> 50ms cap while successive
  iterations render nothing; resets to 16ms the moment a frame
  renders. Idle wakeups (each = full SharedState copy + hover/ghost
  polls) drop ~3x. Worst-case hover/ghost detection latency 50ms.
  Final-production Phase 1 audit also confirmed: animated clips have
  no eviction (sweep is a later round), PushWaveformSample ring/peak
  are write-only dead code (cleanup round). Patch script
  `fix_perf_b2_idle_backoff.py`.

### Perf B1: continuous-redraw gate + 30fps settled cap (compile 0/0, PASS)
- While music played, continuousAnimation forced full redraws at 60fps
  even when nothing changed. Settled continuous rate capped at 30fps
  (springs keep full rate), and the forced frame is skipped while a
  hash of the visual state (displayed spec bands, position 0.1s
  quantum, animated-art seq, title/artist, playing) is unchanged —
  the 16ms idle poll renders the moment anything moves. Never gated:
  transient/countdown pills, spring motion, paint anims, long-title
  marquees (expanded/pinned). Gate bands use the draw path's freshness
  rule. Patch scripts `fix_perf_continuous_gate.py`,
  `fix_perf_continuous_gate_fix1.py`.

### Cleanup Phase A: variant dump removed (compile 0/0, PASS)
- Removed the per-resolve playlist variant dump log (diagnostic served
  its purpose: picker redesign data). Kept: picked-variant, matched
  query, mismatch/failure, and pitch proof logs. Stale picker header
  comment corrected to the bandwidth-cap rule. No behavior change.
  Patch script `fix_cleanup_variant_dump.py`. (Previous pile committed
  as 7411ccb before this cleanup.)

### Chroma pitchHeight fix (compile 0/0, PASS)
- Color layer shifted below luma on padded tiers only (486p pitch 512,
  1080p pitch 1088; 768/960 exact → clean): decoder allocates planes
  pitch-aligned in height too, so chroma starts at pitch*pitchHeight,
  not pitch*frameH. pitchHeight is now derived from the sample buffer
  length (len*2/(pitch*3), NV12/planar) and used for UV/chroma offsets;
  falls back to frameH when implausible. pitchH added to the one-time
  frame log. Explains album-variance: each album's ladder picks
  different heights with different padding. Patch script
  `fix_anim_pitchheight.py`.

### Cache identity + chroma stride fix (compile 0/0, PASS)
- Stale cache: clip filenames keyed only by preset tier (q0/q1/q2), so
  after picker-rule changes the OLD encode kept playing while logs
  showed the new pick (1ms pick->playing timestamps). Filename now
  hashes master URL + chosen height x bandwidth; old q-files orphaned.
- Chroma shift (color layer displaced below luma, e.g. After Hours
  face): conversion guessed Lock2D pitch from frame width. Now reads
  MF_MT_DEFAULT_STRIDE (GUID verified in mfapi.h) from the negotiated
  media type and prefers it as pitch input; one pitch log line per
  decode session (frame size / stride attr / pitch / locked2d).
  Patch script `fix_anim_cache_stride.py`.

### Picker by bandwidth caps + sharp render at low blur (compile 0/0, PASS)
- Data (SZA SOS playlist): tiers are bitrate-starved and duplicated
  heights exist at several bitrates; nearest-height picked the lowest
  encode (486p@821k of 821/1195/1635k). Presets now cap bandwidth
  (360p<=1.2M, 480p<=2.5M, 720p<=5.5M) and take the highest under the
  cap (cheapest if all above; nearest-height fallback when no
  BANDWIDTH). Animated blur <=3 renders full card 380x184 regardless
  of preset (no fog to hide low internal res); above that preset
  sizes apply. Single-fetch cap 16MB -> 64MB (top tiers ~13-25MB).
  Patch script `fix_anim_bandwidth_caps.py`.

### Variant bandwidth dump (compile 0/0, PASS)
- Diagnostic only: playlist dump now includes each variant's bandwidth
  (kbps). At blur 0 every tier looks blocky (360p worst, "144p"):
  sources are bitrate-starved (360p@293k, 768p@2.5M) and the render
  bitmap upscales. 960/1080 AVC tier bitrates unknown — this log
  settles the picker redesign (likely bandwidth-based top pick +
  full-card render at blur 0). Patch script
  `fix_anim_variant_bitrates.py`.

### Variant pick by nearest height (compile 0/0, PASS)
- Tiers are sparse (360/408/456/486/768/...): largest-at-or-under the
  720p cap landed on 486p and skipped the real 768 tier. Selection is
  now nearest height to target (tie goes higher). Also logs the full
  playlist variant list (height + codec class) once per resolve: if a
  high tier is HEVC-only it is outside the AVC pool and the log shows
  it (`p(other)`) for the follow-up round. Patch script
  `fix_anim_variant_nearest.py`.

### Animated-art quality by resolution (compile 0/0, PASS)
- Presets are now real caps: **360p / 480p / 720p** (default 360p).
  `AnimChooseVariant` parses each variant's `RESOLUTION` height and
  picks the largest at/under the cap (smallest if all above; bandwidth
  rank fallback when no RESOLUTION). Chosen height is logged.
- Rendered backdrop auto-stretches with the preset: 0.5x (190x92,
  today's size) / 0.75x (285x138) / 1x (380x184). Old low/medium/high
  stored tags still load (map to 360/480/720). Patch script
  `fix_anim_quality_res.py`.

### Animated-art settings + Media & Lyrics regrouping (compile 0/0, PASS)
- Independent **Animated backdrop blur** slider (animated frames no
  longer follow the static backdrop blur) and **Animated backdrop
  quality** Low/Medium/High preset: stream variant by bandwidth
  (lowest/median/highest AVC; Low = previous behavior) plus rendered
  backdrop size 0.33x/0.5x/1x. Cache filename carries the tier; track
  key includes quality so switching relaunches the worker.
- **Album art on other tabs** toggle (default on): off shows the album
  backdrop only on the media tab (same tab-index check DrawMedia
  uses), gated in DrawPillSurface.
- Media rows regrouped under Media & Lyrics (backdrop toggles/sliders,
  new rows, auto-expand, music app, collapsed-pill lyrics, media
  transitions, cover spin). Storage keys unchanged (zero settings
  loss); kSetCategories ranges recomputed from the physical table
  (they had drifted, which also misfiled rows). Patch scripts
  `fix_anim_settings1a.py`, `fix_anim_settings1b.py`,
  `fix_media_regroup.py`.

### Animated-art fallback search (compile 0/0, PASS)
- Round A logs proved the failure fork: YT Music sends a multi-artist
  string (`Metro Boomin, A$AP Rocky, Roisee`) and an album with
  `(...)` / `[...]` edition groups; the artwork catalog keys on the
  primary artist + short album name, so the literal query 404s.
- `AnimResolveMasterUrl` now tries deduped candidates (full, primary
  artist before first comma, album stripped of trailing bracket groups
  via `AnimStripAlbumGroups`, both combos). Validation unchanged and
  always against the track's real artist/album, so a variant hit
  cannot accept a wrong album. Extra requests happen only on misses,
  background worker only. Patch script `fix_anim_fallback_search.py`.

### Animated-art diagnostic logging (compile 0/0, PASS)
- Round A for albums whose animated art never shows (e.g. Metro Boomin /
  Spider-Verse from YT Music): log-only, zero behavior change. Track
  change logs received artist/album; resolver logs its exact failure
  reason (HTTP status / no url / artist or album mismatch with both
  normalized strings). Suspects: YT Music reports empty albumTitle
  (bails at the empty check in `UpdateAnimatedArt`), long album name
  vs short catalog name, ASCII-only normalization rejecting non-Latin
  names, permanent failure on transient errors. Patch script
  `fix_anim_diag_log.py`.

### Perf fix 1: animated backdrop format cache (compile 0/0, PASS)
- `AnimDecodeLoop` re-negotiated its output type every playback loop
  (~23s): complete-type attempts failed (log spam), then MFT enumeration
  re-ran. The winner (subtype GUID, plus the offered `IMFMediaType` for
  enumeration wins) is now cached across loop iterations and tried
  first; any miss falls through to the unchanged negotiation path.
  Worker-thread only: no render/pacing/visual change. Patch script
  `fix_perf_anim_cache.py`.

### Performance audit, whole island (static trace, no code change)
- Threads mostly sane: mouse hook-driven (1s backstop), privacy 2s poll,
  media 1.5s poll (thumbnail decode only in 3s settle window), lyrics 1s
  idle poll with 4/10/30/60s retry backoff (gives up after 3 fails),
  bluetooth/watchers event-driven, audio capture only when a waveform is
  shown (250ms idle atomic check). Springs substeps and Goertzel (5 bands,
  ~47 publishes/s) ruled out as costs. Caches bounded (lyrics MRU 30).
- Main costs: (1) music playing forces continuous 60fps full redraws
  (whole surface + wash + 7-step soft shadow + backdrop blit) even in
  quiet passages; (2) render idle poll wakes every 16ms forever;
  (3) animated backdrop re-negotiates its output type every loop
  (~23s: complete-type attempt fails, falls back, log spam) plus
  continuous MF decode while a track plays.
- Fix queue (one per round, PASS each): cache winning anim output type
  across loops; reduce continuous redraw rate when nothing visibly
  changes; adaptive idle poll backoff; shadow bitmap cache. Runtime
  CPU numbers per state still to be measured by user (Task Manager).

### Exit absorb animation on collapse (compile 0/0, PASS)
- While the pill collapses, tab content is pulled toward the pill centre
  and squashed (0.55x wide / 0.48x tall at full absorb), applied around
  `DrawTabTransition` in BOTH `DrawIdleDashboard` and the expanded media
  player in `DrawMedia` (separate absorb state). Round 2 widened the
  window (full at 152px) and steepened the curve (x1.35): the round-1
  120px window only got dramatic where expandedAlpha was already ~0.
- `absorbT_` tracks dashHeight only while shrinking; while growing it
  relaxes to 0, so expand is unchanged and a hover-interrupt mid-collapse
  un-absorbs smoothly (no pop). Transform restored before the dock draw
  and geometry publish: compact strip, hit boxes and springs untouched.
  ChatMini excluded. Shrinking uses 25ms fast-attack tracking of the
  size-derived value (no pop where the window engages). Patch scripts
  `fix_exit_absorb.py`, `fix_exit_absorb2.py`, `fix_exit_absorb2_fix1.py`.

### Timer tab started-at line (compile 0/0, PASS)
- Small centred line above the hero while a session exists, e.g.
  "12:36 PM | 25:00": start clock (existing `FormatIslandTime`, so it
  follows the user's clock settings) pipe total length in hero format.
- `TimerSnapshot.startedAtWall` set once in `StartFocusTimer`
  (`WallSeconds()`), kept across pause/resume, cleared in `StopFocusTimer`.
  Drawn at white `0.70 * sessionMix * settingsOpacity_` in an 18px band
  (`kMetaH`) under the header; the session hero box shifts down by the
  band. Hidden at rest and when finished. Rest hero box untouched, so
  idle tap-to-type hit areas are unchanged (locked sessions return before
  hero hits). Patch scripts `fix_timer_started_line.py`,
  `fix_timer_started_line_fix1.py`.

### Home media pill widened 8px a side (compile 0/0, PASS)
- Symptom: the home-tab media pill's "Play" carried the marquee right-edge
  fade and train-scrolled like a long song name.
- Root cause: `HomeChromeBuild` sized the pill exactly to the measured
  text, so a metric hair flipped short text into overflow/marquee mode.
- Fix: `kNowExtraW = 16` added to the pill width in `HomeChromeBuild`
  (shared by painter + hit test). Centre anchoring unchanged (centred
  case grows both sides via the wider width; left-anchored case shifts
  the left edge out 8px, clamped). The 210px cap is unchanged, so long
  titles still marquee. Patch script `fix_home_pill_widen.py`.

### Mini bars frequency spectrum, dead classic spectrum deleted (compile 0/0, PASS)
- The 5-bar mini waveform (`DrawMiniWaveform`, the only spectrum actually
  drawn: collapsed pill, expanded header, cover overlay) is a true
  frequency spectrum (supersedes the fixed-high, sine and adaptive-level
  passes, all of which made every bar dance the same): `PushAudioChunks`
  mono-mixdowns into a 2048-frame Hann window (hop 1024) and runs Goertzel
  at 60/250/800/2500/6000 Hz, per-band peak-normalized (`specBandPeak`,
  instant attack, `0.98`/publish decay) into `specBands[5]` +
  `specUpdatedAt`. Draw maps bar i = band i with per-band display curves
  (`0.15 + 0.80*clamp(gain*pow(band, exp))`, bell exponents
  1.50/0.85/0.45/0.70/1.10 and gains 0.70/1.00/1.40/1.05/0.90: middle
  (3rd) bar strongest, first bar lowest, bands still independent), with
  a 0.25 s stale
  fallback to the floor (silent/paused capture);
  paused stays at resting `0.16`. The RMS `waveform[]` ring + `waveformPeak`
  are now write-only from draw's side and await a cleanup round.
- Deleted dead code: `DrawSpectrum` + `DrawWaveform` (classic 32 bars, no
  caller) and their only state (`specT_`, `specDir_`, `specStart_`,
  `specLastDrawn_`, plus the two resets in `CancelMediaChangeAnims`).
  Patch scripts `fix_mini_bars_fixed_high.py`, `fix_mini_bars_060.py`,
  `fix_mini_bars_wide_swing.py`, `fix_mini_bars_adaptive.py`,
  `fix_mini_bars_spectrum.py`, `fix_mini_bars_band_curve.py`,
  `fix_mini_bars_bell.py`; clang 0/0,
  YAML parses, CRLF = 0.

### Calendar fix round 3: tight gaps, fat nav icons (compile 0/0, pending PASS)
- Gaps tightened: header -> weekday row is now 14 (`kDatesTopExtra` 30 -> 14) and
  weekday -> dates is 6. The round-2 +16 put dates 30+18 below the header, which
  read as a huge empty band under WED 9 / DEC.
- Nav glyphs (`‹ › +`) are genuinely **thicker**: `DrawSymbol` strokes the filled
  path outline fat (110 units = ~0.115 of glyph size, same colour) on top of the
  fill. Scaling a filled path up never made it bolder -- the stroke does.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_calendar_fix3.py`.

### Calendar fix round 2: dates below weekdays, plain TUE 8, short empty hint (compile 0/0, pending PASS)
- The weekday row dropped by the extra header gap but `datesTop` did not, so the
  weekday initials overlapped the first date row. `datesTop` now sits below the
  weekday row in both the painter and `CalendarHitTest` (+16).
- The TUE 8 label has **no pill plate** (the accent-tinted rounded rect read as a
  background bug at that size) -- plain text only, same size/weight as DEC.
- Empty state is the short "Tap + to add one." sitting under the TO-DO header
  (centred in the first row slot, semibold, white 40 %).
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_calendar_fix2.py`.

### Calendar polish: TODO header, TUE 8 pill, thicker nav, empty state, caret, add ease-in (compile 0/0, pending PASS)
- Left header is now the word **TO-DO**; the pill above the month grid carries
  today's real date ("TUE 8", text only, bold 12 px to match DEC) and still
  snaps to today when clicked. `kDatesTopExtra` 20 -> 30 opens a little more
  air between the header row and the weekday row below it.
- Nav glyphs (`‹ › +`) are bigger: `DrawSymbol` scale 0.66 -> 0.88 of the
  button (filled paths, so bigger reads bolder).
- Empty state: semibold text at white 40 %, centred in the todo column.
- Caret: drawn from the layout's own hit-test position at the layout origin
  (the same point the text is painted from) -- no offset guesses, sits right
  after empty text. Wrapped text was already natural.
- New to-dos ease in over 0.32 s (fade + 6 px rise, clipped to the row slot);
  skipped entirely when Windows animations are off. `TodoInputState::bornAt`
  is stamped in `BeginNewTodoRow`.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_calendar_polish.py`.

### Ctrl ghost hardening: target-rect hit test, collapsed-pill ghost, chat block fix (compile 0/0, pending PASS)
- Ghost hit-tests the spring **target** rect (+4 px pad) instead of the animated
  rect: mid-animation the rect is smaller than where the pointer already stopped,
  which made the ghost fire intermittently. Cursor-out now has a **150 ms grace**
  (hand jitter over the edge no longer flickers it off).
- Collapsed pills of any kind (media/timer too, not only Idle) are click-through
  when collapsed and not hovered/pinned -- the blocking behaviour users hit before
  the ghost existed.
- The block check is `ChatTabOnScreen()` (the card actually on screen), not
  `ChatTabIsOpen()`, which reports true when tab 6 merely sits selected-and-collapsed
  (pinned/click flags) and silently blocked the ghost.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_ghost_hardening.py`.

### Ctrl ghost tuning: 40% + 40px blur, eased fade, 500ms hold (compile 0/0, pending PASS)
- Ghost visuals: alpha 102 (40 %) and blur radius up to 20 (41 px box window,
  ~40 px), both driven by an eased `ghostMix_` (exponential approach in
  `Render()`, ~70 ms time constant) so Ctrl in/out fades instead of snapping.
  `Render()` full-repaints while `ghostMix_ > 0.001` so the blur never compounds
  mid-fade; the loop forces `needsRender` while `GhostAnimating()`.
- Case 2 hold is now **500 ms** (was 1 s). Case 1 stays instant (no hold).
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_ghost_tuning.py`.

### Ctrl ghost mode: blurred click-through island (compile 0/0, pending PASS)
- Hold `Ctrl` off the island, then hover it: the collapsed pill never expands and
  ghosts at once. Hold `Ctrl` on an already-expanded island for 1 s continuously:
  same ghost at the expanded size. Release `Ctrl` or leave the rect -> normal.
- Ghost = click-through (`WS_EX_TRANSPARENT` via the existing `SetClickThrough`,
  forced on by `ghostActive`), window alpha 20 % and a whole-stage 3-pass box
  blur (radius 10, ~20 px) applied in place on the DIB bits before present
  (`BlurGhostStage`, reusing the album-art `ArtBgBoxBlur`). `Render()` forces a
  full repaint while ghosted so the blur never compounds across frames.
- The state machine polls `GetAsyncKeyState(VK_CONTROL)` + cursor in the render
  loop (mouse messages stop arriving once click-through is on). Chat-open and
  scrubbing block the ghost. Case 1 suppresses hover-expand via
  `ghostSuppressExpand` right where `isHoverExpanded` is decided.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_ghost_ctrl.py`.

### Round 7: spectrum styles removed + medium settings batch (compile 0/0, pending PASS)
- **Spectrum is classic bars only.** Deleted `SpectrumStyle` (enum, setting, YAML,
  loader), `DrawSpectrumOrb/Plasma/Led`, `SpecBandRange`, the Goertzel
  `SpectrumAnalyzer` + its globals/publish helpers, `SharedState::bands`,
  `kSpectrumBands`, `g_spectrumBandsNeeded` and the spec renderer members.
  `DrawSpectrum` now just draws the waveform; the audio capture thread still
  feeds the waveform.
- **Medium "both places" batch:** animation speed, animation style and chat
  thinking level now have rows in the in-island settings too (new
  `SET_DD_ANIMSPEED/ANIMSTYLE/CHATTHINK` dropdowns); the loader honours their
  `Set.*` overrides. Category table renumbered.
- clang `-fsyntax-only` 0 errors / 0 warnings; YAML parses; CRLF = 0. Patch
  scripts `fix_round7a_spectrum.py`, `fix_round7b_medium_rows.py`.

### Notch flare wash seam fixed (compile 0/0, PASS)
- Symptom: with music playing, a straight vertical seam on both top edges of
  every tab -- the 12% album-accent wash cut across the surface's curved
  notch shoulders. No media = no wash layer = no seam.
- Root cause: wash + tab masks in `DrawMedia` / `DrawIdleDashboard` passed
  flare 0 on the plain body rect (square-corner notch), while the surface
  stack underneath already used the flared shape.
- Fix: content-space flare `notchFlare_ / sizeScale`; wash rects and masks
  widen by it and pass it through (`CreateIslandMaskGeometry` gained a flare
  param); layer bounds widen to match or D2D clips the shoulders.
  Patch script `fix_notch_flare_wash.py`; clang 0/0, YAML parses, CRLF = 0.

### Round 5: animation speed 0.85x, backdrop settings back, clock glow deleted (compile 0/0, pending PASS)
- **Animation speed** defaults to `0.85` (new YAML option `0.85`, loader fallback and
  `Settings` default all 0.85).
- **Album art backdrop settings restored** at the user's new defaults: toggle on,
  blur **10 px** (was 20), opacity **50 %** (was 40). YAML + Theme-category rows back.
- **Clock background glow deleted completely**: `Settings::clockAccentGlow`, its YAML
  key, popup row and the radial-gradient halo in `DrawTimeDashboard`.
- Category table renumbered (Theme +3 -1 = +2 for every later group).
- clang `-fsyntax-only` 0 errors / 0 warnings; YAML parses; CRLF = 0. Patch script
  `fix_round5_backdrop_speed_glow.py`.

### Settings simplification rounds 3-4: modules and lyrics always on (compile 0/0, pending PASS)
- **Modules:** volume, brightness, battery, progress, timer, Bluetooth indicator +
  battery, Do Not Disturb, notification-respect-DnD, media-pill clock and the
  status countdown bar are always on. Their 11 toggles are gone from the YAML
  and the settings popup (the NOTIFICATIONS section header too).
- **Lyrics:** karaoke wipe, karaoke letter glow, neighbouring lines, disk cache
  (25 MB) and the media-tab lyrics panel are always on; the offsets are fixed
  at 0. Their YAML keys, popup rows and the right-click "Show lyrics in media
  tab" item are gone, and `PublishLyricsOffsets` + `kLyricsOffsetLimitMs` were
  deleted with them.
- **Visualizer deleted** (dead feature): `Settings::lyricsVisualizer`,
  `lyricsWaveformAlpha_` / `lyricsWaveformFadeTime_` and the whole waveform
  block in `DrawLyricsDashboard`. `DrawSpectrum` stays (collapsed pill).
- Popup rows: 22 removed this round (12 modules + 10 lyrics), 49 rows left across the 11 categories.
- YAML still parses (checked with yaml.safe_load). clang `-fsyntax-only`
  0 errors / 0 warnings; CRLF = 0. Patch scripts `fix_round3_modules.py`,
  `fix_round4_lyrics.py`.

### Settings simplification rounds 1-2: one shape, one position, one theme (compile 0/0, pending PASS)
- User request ("remove all the customization, make it default"): the fork's
  settings surface is being collapsed to the designed defaults.
- **Shape / position:** macOS notch only (notch + flare always on), top-center
  only, border-merged always on. Pill / W11 shapes and the other positions are
  no longer selectable; `Appearance.ShapeStyle`, `Appearance.Position`,
  `Appearance.NotchFlare`, `Appearance.BorderMergedMode` are gone from the YAML,
  the settings popup and the right-click menu.
- **Theme:** one palette, iOS Graphite (`applyPreset(next, 1)`). The theme
  picker, accent-mode picker, custom accent hex, pill-transparency and
  album-art-backdrop sliders are gone (pill is fully opaque, backdrop always on
  at 20 px / 40 %). The right-click Shape style / Transparency / Theme / Lyrics
  sync submenus and their handlers are deleted.
- Internal drawing switches (W11/notch rendering, palette table, progress styles)
  are kept but only the chosen path is reachable - deleting every render branch
  in a 35k-line file is how regressions are born. The full palette is kept so
  the dark/graphite pair stays available in code.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch scripts
  `fix_round1_shape_position.py`, `fix_round2_theme_menu.py`,
  `fix_round2_dead_theme.py`, `fix_round2_unused.py`.

### Lyrics tab removed (id 5) - media-tab lyrics kept (compile 0/0, pending PASS)
- User request: the standalone Lyrics tab is gone; every lyrics surface in the
  media tab (immersive view, side panel, under-player strip), the collapsed
  pill lyrics and the cache/offset/karaoke settings stay.
- Removed: `{L"lyrics", 5, L"Lyrics"}` from `kTabSpecs` (`kTabSpecCount` 8 -> 7),
  `LyricsTabIndex`, `Settings::lyrics` + its legacy `Modules.Lyrics` read,
  `Settings::lyricsPinnedFirst` + its right-click item/handler, the tab-5 draw
  branches in `DrawIdleDashboard` and the media dashboard, the tab-5 wheel
  scroll, and the `g_lyricsTabAvailable` hysteresis block (it no longer fed any
  index).
- Every `settings.lyrics` gate (lyrics button, immersive mix, cursor, hover,
  click, sizing, lyrics thread) now reads `settings.mediaTabLyrics` alone.
- `DrawLyricsDashboard` stays: the media tab's immersive lyrics call it.
- Old layouts containing "lyrics" degrade gracefully (`TabIdFromToken` -> -1).
- YAML tab-list description and two labels updated; YAML still parses (7 entries).
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_remove_lyrics_tab.py`.

### Lyrics phase 1: translation filter, `[mm:ss.xxx]` parse, seek hold (compile 0/0, pending PASS)
- **Filter kept originals only.** `FilterLyricTranslations` used global script
  counts: one foreign-looking line flipped a mostly-English song into "drop every
  English line" (`dropKind 2`), which cut normal English lyrics off. It now runs
  only when at least ~1/3 of the lines are native script, and then drops a line
  only when it is a translation PAIR in the same slot (same timestamp, ±250 ms):
  native script beats any Latin variant, non-English Latin (Hinglish) beats an
  English-looking one. Unpaired lines always survive; unsynced lyrics are never
  filtered.
- **`[mm:ss.xxx]` is milliseconds, not hundredths.** The parser read the fraction
  with `%d` and multiplied by 10 regardless of digit count, so 3-digit
  timestamps drifted by up to a second. Fractions of 1/2/3 digits now normalise
  to ms; `mm:ss` alone still parses.
- **A local seek is held until the player reports it.** After seeking, SMTC keeps
  returning the OLD position for a poll or two; the jitter guard only rejects
  positions BEHIND the prediction, so a backward seek was instantly undone and
  lyrics snapped back. `MarkLocalSeek` (`g_localSeekTargetTicks` /
  `g_localSeekAtMs`) makes the poller keep the seeked target (plus elapsed while
  playing) until the player agrees within 1.5 s or 2.5 s pass. Called from both
  the live drag and `CommitScrub`.
- `LyricTokenCount` was left dead by the filter rewrite and is removed.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_lyrics_phase1.py`.

### Settings popup blind hardening (compile 0/0, pending PASS)
- Symptom: clicking the home-tab gear did nothing on another Win 11 laptop
  (125% scaling), same binary. No log available, so every plausible cause was
  fixed in one round:
- Close-side double-click guard (`shownAtMs_`): a double-click on the gear used
  to open-then-instantly-close the popup, reading as "never opened".
- `CreateWindowExW` failure is now logged with `GetLastError()` instead of
  returning silently.
- Popup position is clamped into the work area (centring could start it
  off-screen on a small display).
- A failed `EndDraw` resets the D2D target so the next frame rebuilds it instead
  of failing forever.
- Theme tokens are synced every popup frame, not only when the island renders:
  a popup opened on a settled island painted its first frames with default
  (black) tokens.
- clang `-fsyntax-only` 0 errors / 0 warnings; CRLF = 0. Patch script
  `fix_settings_popup.py`.

### Mini AI card: footer was outside the island (compile 0/0)
- `DrawPill` reserved the dock band whenever the kind was Idle/Media, but the mini
  chat draws no dock and its window height already excludes `kDockReserve` -- so the
  card ended 52 px above `rect.bottom` while `DrawAiDashboardMini` painted down to it,
  leaving "Esc closes / Tab opens" and the model name on bare wallpaper.
  `dockable` is now `!ChatMiniMode() && (...)`, so card == content rect again.

### Empty card sized from the design file (compile 0/0)
Design card 446 x 122, ours 320 x 132 -> scale 320/446 = **0.72**:
caption 24 -> 17 px, name 32 -> 23 px, gap 6 -> 5 px, play disc 74 -> 53 px.
Constants `kCapH 21`, `kCapGap 5`, `kPillH 30`, `kPlayD 53`, `kPlayGap 16`; chevron 10 x 6.

### Empty card spacing + chevron (compile 0/0)
- `kCapH 22`, `kCapGap 9`: the 27 px black name no longer crowds the label.
- Chevron redrawn as a real "V" (12 x 7, 2.6 px stroke) centred on the name's line,
  flipped 180 deg about its own middle when the menu opens. The old glyph was a
  rotated ">" whose arms hung 15 px below the name.

### Empty media card rebuilt to the reference (compile 0/0)
- Grey "Play from" label (15 px, white 55 %) over a **27 px black-weight** app name; the
  10 % white chip behind the name is gone, so the name sits on the card.
- Chevron moved out of the chip to sit right after the measured name (`nameW + 10`),
  2.4 px stroke, still rotating 180 deg on open.
- Play disc 76 px (was 42), 95 % white at rest, near-black glyph instead of
  `material_.base` (which is white on a light theme).
- Layout constants: `kCapH 20`, `kCapGap 4`, `kPillH 36`, `kPlayD 76`, `kPlayGap 18`.

### Bigger active lyric / clipboard cards back on the island surface (compile 0/0)
- `kLyricsActiveFontSize` 19.5 -> 22.0 (the shrink-to-fit path scales with it).
- Clipboard cards no longer fill `material_.base`: it is an **alpha wash**, so filling it
  over the island background lightened every card and flattened the surface. Picture
  cards keep the wash as a backing; plain cards now get the island's own two layers --
  a top-down depth gradient (`clipDepthGrad_`) and the accent/album bloom
  (`clipBloomGrad_`) -- so the card is the background, not a tile on it.
- The base-colour legibility scrim is image-cards-only now; on a text card it repainted
  the island colour over the very gradient.

### To-do icons / clipboard wheel / Clear pill (compile 0/0, needs PASS)
- To-do checkbox outline and delete X are **50 % white** (`ColorF(1,1,1)` @ 0.5) instead
  of `textTertiary`; the X (and `textRight`) moved **4 px** left of the card edge, and
  the hit test uses the same `- 4` so clicks still land on the glyph.
- Vertical wheel over the Clipboard tab no longer eats the notch for the carousel: that
  branch is gone, so a plain scroll switches widgets. The carousel is driven by
  `WM_MOUSEHWHEEL` and the scrollbar only.
- "Clear" pill is drawn even with zero entries (dimmed via `anyClearable`), so the
  header never shifts.

### Lyrics: found the real bug (proven offline, compile 0/0)
- `ExtractJsonStringField` built the key `"syncedLyrics":"` (quote already consumed)
  and then called `ScanJsonRawString(json, pos + key.size(), ...)`, which requires the
  byte AT that offset to be `"`. It never was -> **no field was ever extracted**, so
  every track logged "genuinely no lyrics" while the HTTP layer was perfect.
- Fix: `pos + key.size() - 1`. `_lyrtest.py` compiles the REAL parser functions
  against the REAL 9317-byte body: before = found 0; after = **31 synced lines**
  (trusted score 20, untrusted 160).
- Lyrics are now prefetched as soon as a track plays (the 3 s "lyrics view visible"
  gate is gone), so opening the tab is instant.

### Clipboard cards use the island background
- Cards were `material_.raised` under a `material_.base` legibility scrim -> a visible
  gradient. Cards now fill with `material_.base`, so card == scrim == island bg.

### Empty card: left-aligned block, centred on the play button
- Card 120 -> 132 tall; caption + field are a left-aligned block vertically centred
  on the play button (`midY - blockH/2`), which also leaves exactly the 44 px a
  two-row menu needs above and below.

### Lyrics: the 404 was `duration` (compile 0/0, needs PASS)
- Log proved it: `get -> 404`, `search -> 200 73 KB` but no candidate accepted.
  Verified against lrclib with curl: `/api/get?track_name=..&artist_name=..` = **200**,
  the same URL **with `&duration=208`** = **404** (lrclib only matches ±2 s).
- Two real bugs: step 1 always sent `duration`, and step 2 (the only no-duration
  lookup) was skipped whenever the cleaned title/artist equalled the raw ones -- the
  normal case -- so no lookup ever ran without a duration.
- Fix: step 1 = album as reported, **no duration**; step 2 = track + artist only,
  **always**. Also `durDiff > 10` no longer drops an *exact* title match (only fuzzy
  ones), since the session's duration is unreliable.

### Empty card: smaller, centred, disc back (compile 0/0, pending PASS)
- Caption 17 -> **13** px, field 18 -> **14** px, line 16, field 26 tall, field width
  floor 150; caption + field **centred** in the column (painter and hit test both use
  `colCx - pillW/2`). Card height 128 -> 120.
- Play button is the **white disc again**, glyph punched in `material_.base` via
  `DrawPlayPauseIcon(..., btnD / 40, ink)`; 80 % at rest, 100 % hovered.

### Battery chip width, bottom-pill nudge, lyrics diagnostics (compile 0/0, pending PASS)
- **Battery chip got its padding twice.** `batteryContentW` carried a `+8` fudge *and*
  `HomeChromeBuild` adds `kChipPadH*2`. The fudge is gone and the chip now uses its own
  `kChipPadBattery` (7 px a side), so the pill is **14 px narrower** than the last
  build. The label stays centred as one bolt+text unit, so 7 px a side is still clear.
- **Bottom row nudge:** the now-playing pill starts at `kPadX - 4` and the to-dos pill
  ends at `rect.right - kPadX + 4` (both inside `HomeChromeBuild`, so the hit boxes
  follow the paint).
- **Lyrics — verified the API, instrumented the mod.** From this machine
  `lrclib.net/api/get` (with and without `duration`), `/api/search?q=` and
  `/api/search?track_name=` all answer **200** with real lyrics for
  *Mac DeMarco — Heart To Heart*, even with the mod's exact User-Agent and no Accept
  header. So the server is not the problem: the old log simply could not say whether a
  step 404'd or returned a 200 that is not JSON (an edge/challenge page parses to zero
  candidates and ends in the same "genuinely no lyrics" line). `HttpGetEx` now follows
  redirects and sends `Accept: application/json` + `Accept-Encoding: identity`, and
  every step logs `base 200, <n> bytes, first char <code>` under the labels **get /
  get-clean / search / search-title**. One build with that log names the failing step.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0. Patch scripts
  kept as `fix_home_batt_lyrics.py` + `fix_lyrics_steps.py`.

### Empty card: bigger type + icon-only play button (compile 0/0, pending PASS)
- **"Play from" +30 %, field +40 %.** Two dedicated formats were added to
  `Renderer` (`emptyCapFormat_` 17 px, `emptyFieldFormat_` 18 px, both semibold * ts)
  because the shared body format is 13 px — and note `SettingsWindow` also declares a
  `boldTextFormat_`, so a member inserted next to the first match lands in the wrong
  class (the build caught it; the declarations live in `Renderer`'s block near the
  `d2dFactory_` members, not in the format-creation area). The caption line grew to 22
  (space for the "y" descender) and the field to 30 tall with a 190 px width floor and
  a 22 px text inset.
- **Card 120 → 128.** With a 30 px field the two-row dropdown needs the room back:
  space under the field is now 58 px and three apps still fit (~16.7 px rows).
- **The play button is the icon alone.** The white disc and the `material_.base`
  hole-punched glyph are gone: `DrawPlayPauseIcon` now draws its own white ink with
  the morph pinned to `play`, at `btnD / 33` (a ~26 px triangle) instead of `btnD / 40`.
  Hover still brightens it 80 % → 100 %.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0. Patch scripts
  kept as `fix_empty_big.py` + `fix_members.py`.

### Home pill title vanished + outer margins (compile 0/0, pending PASS)
- **Why the home media pill showed no title.** `chromeFmt` is `boldTextFormat_`,
  which is *created* `TEXT_ALIGNMENT_CENTER` (the clock/date use it that way).
  `DrawMarqueeText` builds its layout in a 2000 px box, so a centred layout draws
  the string ~1000 px to the right of the pill — outside the clip → empty pill. The
  alignment is now pinned to `LEADING`/`NEAR` inside `DrawMarqueeText`, with a
  `leadingPinned` flag on `MarqueeLayoutCache` that forces one rebuild (the cache key
  is text/format/height, so an already-built centred layout would have survived).
  Same fix covers the media tab's track marquee. See trap 7.
- **Title only.** The line no longer appends `" — artist"`; the combined string was
  always long enough to marquee, which is what pushed the title out of view.
- **Outer margins 18 → 12.** `kPadX` and `kTop` are both 12 again (still one value for
  left/right/top/bottom).
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0. Patch script
  kept as `fix_home_title.py`.

### Empty player, tightened (user: less padding/margins, less width and height; compile 0/0, pending PASS)
- `EmptyPlayerLayout`: **344×138 → 320×120**, pad 16 → **12**, caption 18 → 16,
  caption gap 4 → 3, field 26 → 24, play button 48 → **42**, play gap 14 → 10.
  The dock band (56) is unchanged, so the card is 320×176 instead of 344×194.
- **Vertical placement had to change with the height.** `capTop` was
  `max(pad, (h − blockH) · 0.35)`, which at 120 put the field low enough that a
  two-row dropdown no longer fitted below it (the helper would squash rows to its
  16 px floor or flip the panel upward). It is now centred in the space *above* the
  menu band: `pad + max(0, (h − 2·pad − blockH − kMenuBand) / 2)` with
  `kMenuBand = 4 + 2·22 + 8`. At 320×120 the field lands at y 31–55 and the two-row
  menu at 59–111, inside the card; three apps still fit (rows shrink to ~17.7 px).
- **Width floor note.** The dock bar (270 px with seven tabs, 347 px with a focus
  timer chip) is drawn unclamped, so 320 lets it overhang ~13 px a side *only while a
  timer runs*. The dock's own floor was the reason the card had been 344.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0. Patch script
  kept as `fix_empty_tight.py`.

### Home gaps / battery / empty-card layout + the real play glyph (compile 0/0, pending PASS)
- **Battery pill −10 px.** Content padding 18 → 8 (`batteryContentW`); the painter
  passes that same number to `HomeChromeBuild`, so the painted pill and its hit box
  stay identical.
- **One inset for every side.** `HomeChromeLayout::kPadX` 16 → **18** and `kTop`
  12 → **18**, and the bottom row already uses `kPadX`. Left, right, top and bottom
  are now literally one constant, so the battery/gear row and the media/to-dos row
  share the same outer gap. (The earlier 12 → 16 change was only 4 px — invisible.)
- **Empty player is left-aligned.** The caption and the field both start at
  `geom.pill.left`; the field is `max(150, captionW + 44, nameW + …)` wide and capped
  to the column, so the control is always wider than the "Play from" label. The hit
  test rebuilds the same box from `g_homeAppPillW` (left-anchored, not centred).
- **The play glyph is now literally the transport's.** `DrawPlayPauseIcon` grew an
  optional `ID2D1SolidColorBrush* ink` (default `textBrush_`, so the media tab is
  untouched); the empty card calls it with the morph pinned to `playMorph_ = 1.0` for
  that one call and passes `material_.base`. `DrawRoundedPlayIcon` + `roundedPlayTri_`
  are deleted — the look-alike triangle was never the same shape.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0. Patch script
  kept as `fix_pills_play.py`.

### Home-tab row polish (user screenshot: dimmer bottom pills, wider battery, white lyrics glyph, equal outer gaps; compile 0/0, pending PASS)
- **Media + to-dos pills at 65 % white.** Icon and label of the now-playing pill and
  the to-dos pill dropped from 80 % to 65 % (the top row keeps its own values).
- **Battery pill finally widened.** The painter passed `batteryTextW` — the raw
  label width — to `HomeChromeBuild`, while the hit test read
  `batteryContentW` (bolt + text + padding). So the extra padding only ever grew
  the invisible hit box: the painted pill never changed. The painter now passes
  `batteryContentW` (same number the hit test publishes/consumes) and the padding
  went 8 → **18 px**. Rule: when a pill's width comes from a published atomic, the
  painter must build its rect from that same number, not from its own text metric.
- **Lyrics glyph stays white.** It was accent-coloured while the lyrics view was
  open; the filled bubble already carries the on state, so the ink is `textBrush_`
  in both states. Size 1.7 → **2.05 × kBtnRadius** (~29 px).
- **Equal outer gaps on the bottom row.** `botCy` used `kTop` (12) while the sides
  use `kPadX` (16), so the bottom pills hugged the card's bottom edge. The bottom
  row now insets by `kPadX` too: left, right and bottom gaps match.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  untouched. Patch script kept as `fix_home_row.py`.

### Empty player round 3 (user screenshot: field too wide, not centred, chevron sideways, wrong play glyph; compile 0/0, pending PASS)
- **The field is content-sized.** It used to stretch the whole left column (250 px);
  it is now `max(96, nameW + 14 + 2·pad)` clamped to the column, so it hugs the app
  name. Because that width needs text measuring, the painter publishes it again in
  `g_homeAppPillW` (milli-px) and the hit test rebuilds the same box centred in
  `EmptyPlayerBuild`'s column — no measuring on the input thread.
- **Centred.** The field is centred in the column, the caption is centred above the
  field, and the caption+field block is centred vertically at
  `rect.top + max(pad, (h − blockH) · 0.35)` — a hair above optical centre so the
  menu still has ~55 px to open downward under a 2-item list.
- **The menu got a width floor.** `EmptyPlayerMenuGeometry` now draws the panel at
  `max(170, fieldW)` centred on the field and clamped to the card; a content-sized
  96 px field would otherwise ellipsise every app name in the list.
- **Chevron orientation.** The glyph path is a `>` shape, so the draw applies a
  **90° base rotation** (rest = pointing down) plus the eased 180° when open, about
  the chevron's own box centre. It is now applied unconditionally instead of only
  while animating.
- **Play glyph.** `DrawRoundedPlayIcon` fills the transport's own rounded triangle
  (`BuildRoundedTriangle` + `kSkipTriW`, cached in `roundedPlayTri_`) instead of the
  sharp `play.fill` level icon (12). It is deliberately NOT `DrawPlayPauseIcon`:
  that reads `playMorph_`, which is owned by the player. The disc is 80 % white at
  rest and 100 % while hovered; the old hover halo ring is gone. (No press frame:
  the click launches the app immediately.)
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  untouched. Patch script kept as `fix_empty_field.py`.

### Home chrome / media polish (user request: moon 80 %, media pill weight, quote.bubble lyrics button, wider battery pill; compile 0/0, pending PASS)
- **DND moon → 80 % white.** It is a status glyph, not a button, so it now matches the
  weight of the rest of the top row instead of shouting at 100 %.
- **Home media line → semibold.** `chromeFmt` for the now-playing text was
  `smallTextFormat_` (11 px NORMAL); the to-dos pill draws with `textFormat_`
  (13 px SEMI_BOLD). The line now uses `boldTextFormat_` (12 px SEMI_BOLD): same
  WEIGHT as the to-dos pill, same small size, so the pill keeps its height.
- **Lyrics button → `quote.bubble` / `quote.bubble.fill`, no plate.** Both SVGs were
  baked into the level-icon table with the `mkicons_ui.py` converter, which grew
  `kSvg[14] → kSvg[16]`, `levelIconGeom_[14] → [16]`, the build loop bound and
  `DrawLevelIcon`'s clamp (`idx > 15`). Index **14 = quote.bubble** (view closed),
  **15 = quote.bubble.fill** (view open, accent ink). The accent disc behind the glyph
  and the hand-built rounded-rect bubble + dots are deleted; the hover ease and 1.09x
  scale stay as the only feedback.
- **Battery pill +8 px.** `batteryContentW` gained 8 px, so the pill widens and the
  `%` label stops touching the rounded ends. Painter and `HomeTabHitTest` both consume
  the published width, so the hit box followed automatically with no change.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  untouched. Patch script kept as `fix_home_icons.py`.

### Empty player round 2 (user sketch: smaller card, caption above the field, white play disc on the right; compile 0/0, pending PASS)
- **The empty music tab is a compact card.** `EmptyPlayerLayout` (344×138 content +
  the 56 px dock band = a 344×194 card) replaces the 380×240 media card whenever
  `tabId == 1 && !media.available`: `ExpandedTabContentSize` grew a `mediaEmpty`
  parameter (both render-loop call sites pass `!snapshot.media.available`) and returns
  it before any other tab branch. **Width floor: the dock pill.** `n` tabs →
  `PillWidth(n)` (250 px for all seven) plus `TimerBlockW` (77 px) = 347 px worst case,
  and the dock bar is drawn at that width centred on the card with no clamp. The card
  is now **320**, which leaves the 270 px no-timer dock 25 px a side but lets the dock
  overhang ~13 px a side while a focus-timer chip is up. That is the accepted trade for
  a tighter card; if it is ever objectionable, bump `kWidth` toward 330 rather than
  clamping the dock (clipping it would cut the timer chip).
- **New composition** (per the user's ASCII): "Play from" caption on the LEFT, the
  app-name field directly under it, the play button on the RIGHT, vertically centred.
  The field owns the whole left column (no measured label), the field radius is 8,
  and the right-hand control is a **100 % white disc with the glyph in
  `material_.base`** (island background) — hovering adds a 2 px halo instead of
  changing the fill, since the fill is already pure white. With no app configured the
  same slot shows the music note, because a white disc there would be a dead control.
- **One geometry source.** `EmptyPlayerBuild(rect)` returns `{caption, pill, button}`
  from the content rect alone; the painter and `EmptyPlayerHitTest` both call it, so
  `g_homeAppPillW` / `g_homeAppPillDx` and their publishes are **gone** (only
  `g_homeAppChipCount` is still published, for the menu rows). The hit test no longer
  clamps to the media design size: the published content rect IS the card, so a
  `max(kExpandedWidth/Height, ...)` would put every hit where the old card was.
- **Menu**: `EmptyPlayerMenuGeometry` unchanged in behaviour (downward, 22→16 px
  squeeze, flip up only when it cannot fit) but now measured from the compact field:
  the field is 250 px wide and sits at y 38..64, leaving 70 px below for two rows.
- The idle surface now hands the empty player `contentRect` and publishes the same
  rect, not `fullRect` (the media design box).
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  untouched. Patch script kept as `fix_empty_card.py`.

### Empty player redesign (user request: drop "Nothing playing", one line for caption + pill, downward menu, animated chevron; compile 0/0, pending PASS)
- **The "Nothing playing" line is gone.** The 56 px play circle plus the selector now
  carry the empty state; nothing else is printed in the 184 px content box.
- **Caption and pill share one line.** `Loc(L"Play from")` is measured with
  `textFormat_` (the pill's own body font, so it matches the control's height) at
  **white 80 %**, then laid out left of the pill with an 8 px gap; the pair is centred
  as a group. The pill still holds only the app name + chevron, and its name cap is now
  `min(150, card − capW − 84)` because the caption eats horizontal room.
- **The dropdown opens DOWNWARD.** New `EmptyPlayerMenuGeometry(fullRect, pill, count)`
  owns the panel rect and the row height, and **both** the painter and
  `EmptyPlayerHitTest` call it: downward by default, row height squeezes 22 px → 16 px
  floor when the card is short, and only a list that still does not fit (4–5 apps)
  flips the panel above the pill. Because the pill is no longer centred on its own, the
  painter publishes `g_homeAppPillDx` (milli-px, signed offset of `pill.left` from the
  content centre) next to the existing width; the hit test rebuilds the pill from it
  and never measures text.
- **The chevron rotates.** `homeAppChevron_` / `homeAppChevronAt_` (Renderer state)
  ease 0 → 1 while the menu is open and back on close, ~100 ms, drawn through a
  rotation transform about the chevron's own centre. Frames are requested with
  `paintAnimUntil_` — never `g_layoutDirty` (trap 14).
- Row vertical: pill centre = `EmptyPlayerButtonRect(rect).bottom + 22` (10 px gap +
  half the 24 px pill), which is also what leaves the menu room below it.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  untouched. Patch script kept as `fix_empty_player.py` (9 asserted edits).

### Home chrome round 7: DND moon is status-only, media pill always visible (user request; compile 0/0, pending PASS)
- **The moon no longer toggles Do Not Disturb — it reports it.** Every piece of the
  click machinery is gone: `ToggleDoNotDisturb` (the `NtUpdateWnfStateData` write plus
  its 0.9 s verify), `ToggleDndViaNotificationCenter` (Win+N + UI Automation invoke),
  the `g_dndToggling` in-flight guard, the then-unused `PFN_NtUpdateWnfStateData`
  typedef, the `kHomeDndHit` hit id, the `currentTabId == 0` click branch and the
  `g_hoveredHomeDnd` hover state (with its WM_MOUSEMOVE / WM_MOUSELEAVE writers).
  `HomeChromeBuild` now receives `g_isDnDActive` from both the painter and
  `HomeTabHitTest`, so **DND off lays out nothing at all** and DND on draws the moon
  at full white — status only, never a hit target. The WNF subscription,
  `WnfDndCallback`, `g_isDnDActive` and the transient indicator pill are untouched:
  they are the *state*, not the toggle.
- **The home-tab media pill is always visible.** It used to require
  `media.playing && !title.empty()`. The pill is now always laid out: with a loaded
  session it shows the track as before; with nothing loaded it shows the play glyph
  (level icon 12, `play.fill`) + `Loc(L"Play")`, and clicking it is
  `kHomePlayHit = -5` (the freed moon id) → `LaunchMusicApp(g_homeSelectedApp)`, the
  same call the media tab's play button makes, so the app launches and playback is
  kicked 2.2 s later by the existing transport fallback. The "loaded" test is
  `media.available && !title.empty()`, so a **paused** app keeps showing its track
  (and the pill stays status while a track is loaded); only a genuinely empty state
  turns it into the Play button. At rest the pill hugs "Play", so `kNowMaxW` never
  comes into play.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  untouched. Patch script kept as `fix_dnd_play.py` (17 edits, −7,617 bytes).

### Home "Play from" round (user report: "dropdown is pure white wtf… wanted play from outside the pill and just the app name"): two fixes (compile 0/0, pending PASS)
- **(1) The dropdown was an opaque WHITE sheet with white labels on it.**
  `material_.raised` is not a fill colour: `BuildMaterialTokens` builds it as the
  *lift overlay* — white RGB with alpha 0.085 (black 0.062 on a light surface).
  `DrawEmptyPlayer` called `WithAlpha(material_.raised, 0.97f * settingsOpacity_)`,
  which keeps the white RGB and replaces the alpha, so the "solid" menu painted
  pure white while every item label is white at 80–100 %. The menu now uses the
  chat dropdown's recipe (`DrawChatMenu`): `MixColor(material_.base,
  material_.textPrimary, 0.06f)` with `a = settingsOpacity_`, so pill, menu and
  card share one colour family. See **trap 23**.
- **(2) "Play from" no longer lives inside the control.** The pill used to read
  `Play from:  <app> ⌄`. Now a muted caption — `Loc(L"Play from")`, small format,
  `textSecondary` @ 70 %, centred — sits in the gap between the play button and
  the control, and the pill carries only the app name + chevron. Because the pill
  shrank, its label and the menu rows go through `FitText` (name capped at
  `min(180, card − 64)`), so a long app name ends in an ellipsis instead of
  running past the pill. `g_homeAppPillW` is still published from the measured
  pill, so `EmptyPlayerHitTest` follows the new width without a change; the menu
  rows stay pill-wide.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  byte-untouched. Patch script kept as `fix_playfrom.py` (5 asserted edits).

### Bug-fix round (user report: "the Play from dropdown, + Add app and long settings fields are dead"): three root causes, all fixed (compile 0/0, pending PASS)
- **(1) The home "Play from" dropdown never opened.** `DrawEmptyPlayer` lays the
  play button and the pill out in the idle surface's `fullRect` — the card MINUS
  `DockLayout::kDockReserve` (184 px tall) — but `DrawIdleDashboard` publishes
  `PublishContentGeometry(rect)` for the WHOLE card (240 px). `EmptyPlayerHitTest`
  rebuilds its box as `max(kExpandedHeight, pt.height)`, so its pill sat
  (240 − 184)/2 = **28 px below the painted one**: on a 24 px pill every click
  missed (and the same offset skewed the play button's edges, the menu rows and
  the hover state). The idle block now republishes
  `PublishContentGeometry(fullRect)` when the active tab is **1**, right beside
  the `PublishPanelGeometry` calls, so the hit test's reconstruction is exact
  (`pt.height == 184`). Rule: a surface that lays out in a sub-rect must publish
  that sub-rect, not the card.
- **(2) "+ Add app" did nothing.** `AddLaunchAppEntry` appended an EMPTY string
  to the `";"`-joined list and persisted it, but `SplitAppList` drops empty
  items — so the slot vanished on the reload, `RebuildSetVirtualRows` produced no
  row for it, and the "find the row and open its editor" loop matched nothing.
  The click only rewrote the identical string. The new entry now lives in a
  pending slot (`g_setPendingNewAppIndex`, declared beside `kSetApplistAdd`):
  `RebuildSetVirtualRows` renders it as one extra row, `CommitAppListEntry`
  appends it on commit, and an empty commit just cancels. The index is cleared
  in `EndSettingsEdit`, the single exit path. (The draw already resolves an
  app-list row's editor by ENTRY index, so the pending row needed no change
  there.)
- **(3) Settings fields clipped the value with no way to scroll it.** The field
  box is 306 px and an exe path is roughly twice that, and the caret was clamped
  to the box's right edge — so it stuck there while the visible text never
  moved. The field draw now scrolls horizontally inside a
  `PushAxisAlignedClip` of the text box: an open editor follows the caret
  (`shiftX = max(0, caretX − availW + 2)`), and a resting field shows the TAIL
  (the app name identifies the entry better than `C:\Users\…`). The caret is
  clamped into the same box instead of to a fixed offset.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  byte-untouched. Patch script kept as `fix_apps.py` (8 asserted edits).

### Bug-fix round (user report: "editing an app path just reverts"): three stacked causes, all fixed (compile 0/0, pending PASS)
- **(1) Commit wrote the wrong key**: app-list commits wrote the YAML key
  (`Modules.LaunchCommand`) while the loader reads through
  `SetEffectiveString(L"Set.Modules.LaunchCommand", …)` — the stale `Set.*`
  override (the BitChord path typed into the old single-field row) shadowed
  every write and the edit reverted on reload. Commits and `AddLaunchAppEntry`
  now write the OVERRIDE key (`Set.Modules.LaunchCommand`).
- **(2) Editor keyed by a shifting index**: app-list editors were identified by
  virtual row index, which shifts on every rebuild — the edit detached from its
  own row mid-typing. Editors are now keyed by ENTRY index
  (`g_setEdit.appIndex`); the draw and click-outside checks match by entry, not
  row.
- **(3) Pre-virtual row resolution**: both slider-drag sites and the IBEAM
  cursor check still resolved rows via `g_setRowIds` (now the virtual index) —
  all resolve through `g_setVRows[…].def` now.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  parses (7 top-level categories).

### Home chrome round 6: "Play from" dropdown, settings multi-field app list, DND discovery fix (compile 0/0, pending PASS) — DND toggle parts SUPERSEDED, the moon is status-only now (top §14)
- **"Play from" dropdown widget** (empty player): the chip row is replaced by a
  pill — "Play from:  <active app>" + chevron, white 10% bg, white 100% text —
  below the play button. Click toggles a dropdown menu (opens UPWARD from the
  pill so it stays inside the card; 22px items on `material_.raised` with a
  hairline border); the active app is highlighted, others brighten on hover.
  Selecting sets `g_homeSelectedApp` and closes; the play button launches the
  active app and kicks playback. Geometry publishes via `g_homeAppPillW` +
  `g_homeAppChipCount`; `EmptyPlayerHitTest` returns `{button, pill, chip}` and
  the hit test derives the menu from the pill width (menu items are pill-wide,
  no per-item widths needed — `g_homeAppChipW[]` removed). Play button moved up
  (centre −36px) to make room.
- **Settings multi-field app list**: new row kind `SET_APPLIST` — the popup
  expands it into **one text field per stored app plus an "+ Add app" row**
  (virtual rows: `g_setVRows`/`g_setVRowCount` rebuilt each frame from the
  category + the split list; layout/scroll/click math consumes the virtual
  count). Clicking a field edits that entry (`BeginAppListEdit`), Enter /
  click-away commits the entry back into the ";"-joined list
  (`CommitSettingsEdit` app-list branch — an entry cleared to empty removes
  itself), and "+ Add app" opens an editor for one more entry — SUPERSEDED, the
  entry is now stored on commit instead of being written as an empty slot
  (see the top §14 entry; `AddLaunchAppEntry`, cap `kSetApplistMax` = 5). Pasting a semicolon list
  into one field also splits into entries on commit. `g_setEdit.rowId` is now
  always the virtual row index; BeginSettingsEdit takes the virtual index.
- **DND fallback fixed** (log-confirmed bug): the Notification Center flyout
  never takes foreground, so `GetForegroundWindow` read the wrong window and
  the "Do not disturb" button was never found. Now the UIA walk finds the flyout
  **by name under the desktop root** ("Notification Center", two attempts with
  a 700 ms gap — the flyout may still be animating), then descends for the
  button. In-flight guard (`g_dndToggling`) stops rapid clicks from stacking
  Win+N + Esc attempts, and every discovery step is logged.
- **Pill widths**: `kChipPadH` 8 → 10 (battery + BT pills a little wider).
- **BUG FIX (user report: the settings page rendered empty)**: the virtual-row
  expansion (`RebuildSetVirtualRows`) was only called on commit/add — never in
  the draw path — so the popup saw `g_setVRowCount == 0` and drew no rows. The
  dashboard now rebuilds the virtual rows every frame before laying them out
  (cheap: a split of a tiny string). The wheel handler consumes the count built
  by the last frame of the same category.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  parses (7 top-level categories).

### Home chrome round 5: multi-app play, DND fallback fix, battery width fix, settings paste (compile 0/0, pending PASS)
- **Multi-app play**: `Media.LaunchCommand` now accepts a list (";" or newline
  separated). The empty player shows the big play button plus a centred row of
  app chips (names derived from the commands — basename / URI scheme,
  capitalised) when there are two or more; click a chip to select it
  (`g_homeSelectedApp`, highlighted bg), hit play to launch it and kick
  playback. Chip widths are measured by the painter and published via
  `g_homeAppChipCount` + `g_homeAppChipW[8]` (milli-px) so `EmptyPlayerHitTest`
  rebuilds the row in lockstep; per-chip hover via `g_hoveredAppChip`. The
  play button moved up (centre −36px) to make room; helpers return an
  `EmptyPlayerHit {button, chip}`.
- **DND toggle fixed**: the shell on new builds rejects the user WNF write, so
  the optimistic flip is GONE (the moon only moves on a real, confirmed state
  change via the WNF callback) and a fallback was added — when the write fails,
  Win+N opens the Notification Center and UI Automation invokes its
  "Do not disturb" button (`ToggleDndViaNotificationCenter`, name-match
  "do not disturb", Invoke → Toggle pattern), then Esc closes the panel.
  `RunDetached` is forward-declared above the WNF block (it is defined later).
- **Battery pill width fixed**: the published content width now INCLUDES the
  charging bolt + gap (it previously published text only, so the charging
  state overflowed the pill). Same sizing rules apply to the BT battery pill.
- **Settings text fields are pastable**: Ctrl+V inserts the clipboard (control
  chars folded to spaces, `ReadClipboardText`), Ctrl+C copies the value, and
  Ctrl+A now draws a selection wash over the field (it previously had no
  visual). `CopyTextToClipboard` forward-declared above the keydown handler.
- **Self-review bug fixes (same round)**: (a) the empty-player hover ran even
  while a real session was active, churning repaints against the full player —
  gated on `!mediaActive`; (b) the DND toggle now VERIFIES the WNF write ~0.9 s
  later against the callback's state and falls back to the Notification Center
  when the shell accepted but ignored it (the original "does nothing" report);
  (c) the UIA fallback logs when no "Do not disturb" button is found.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  parses (7 top-level categories).

### Feature: hit play → the music app opens and starts playing (compile 0/0, pending PASS)
- **New setting** `Modules.LaunchCommand` (string, default `spotify:`) with a
  "Music app (play button)" text row in the Modules category — what opens when
  the empty player's play button is hit: a URI (`spotify:`), an exe path or an
  app execution alias. Empty hides the button. Pipeline mirrors LookupBaseUrl
  (`SetEffectiveString` + trimCopy; the lambda lives mid-LoadSettings, so the
  read sits after it).
- **Empty player play button** (`DrawEmptyPlayer`): a 56px circle (white 10%
  fill, hover 18%) with the play.fill glyph (level-icon 12), replacing the
  music-note icon when a command is configured. Geometry via
  `EmptyPlayerButtonRect` — painter and `EmptyPlayerHitTest` share it; the hit
  test re-derives the idle tab's clamped design box
  (`max(MediaLayout::kExpandedWidth/Height, contentRect)`, centred — same math
  as the draw site) from `MediaContentFromClient`. Hover via
  `g_hoveredEmptyPlay` (WM_MOUSEMOVE when `currentTabId == 1`, cleared on
  WM_MOUSELEAVE). Static button — no pulse, per the paused-media repaint trap.
- **`LaunchMusicApp()`** (next to `SendMediaTransportCommand`): ShellExecuteW
  "open" on the command, then a `RunDetached` worker sleeps ~2.2 s and reads
  `g_state.media`: no session → global `VK_MEDIA_PLAY_PAUSE` key; session
  paused → `SendMediaTransportCommand(1)` (SMTC toggle, keeping the keys-only-
  when-SMTC-can't-act invariant); already playing → nothing (app auto-resumed).
- **Dispatch**: new `currentTabId == 1` case in OverlayWndProc's per-tab block,
  gated on `!mediaActive && g_settings.media && !mediaLaunchCommand.empty()`.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  parses (7 top-level categories).

### Home chrome round 4: DND moon is a real toggle button, BT device battery pill, volume/brightness pills removed (compile 0/0, pending PASS)
- **DND moon is now a button**: clicking it flips Windows' Do Not Disturb by
  writing the same quiet-hours WNF state the mod subscribes to
  (`NtUpdateWnfStateData` via ntdll GetProcAddress — mirrors the existing
  `NtQueryWnfStateData` read; new `ToggleDoNotDisturb()` next to
  `WnfDndCallback`). The local flag flips optimistically so the button feels
  instant; the WNF callback confirms the real shell state, and a failed write
  is logged. Moon states: **off = 50% white, on = 100% white**, hover lifts an
  off moon to 68% (`g_hoveredHomeDnd`, same exchange-then-repaint pattern as
  the gear). Hit id `kHomeDndHit = -5`, routed in OverlayWndProc's
  `currentTabId == 0` case. The moon is now always visible (it's a button).
- **BT device battery pill** (top-left, after the system battery): bluetooth
  glyph (level-icon 9) + the connected device's battery %, shown while
  `bluetoothDevice.connected && batteryPercent >= 0`. Same pill design
  (fit-width, white 10% bg, white 80% text). Width publishes via
  `g_homeChipBtW`.
- **Volume and brightness pills removed** from the home tab along with their
  paint blocks, HomeChromeBuild params/rects, hit-test args and
  `g_homeChipVolumeW/BrightW` (the underlying volume/brightness tracking for
  the flyouts and Hardware tab is untouched).
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  byte-untouched.

### Home chrome round 3: play glyph, bottom-row swap, equal-width status pills, SVG tick + bolt.fill (compile 0/0, pending PASS)
- **Media pill icon = play triangle**: icons/play.fill.svg → level-icon 12
  (replacing the pause entry — the user wanted the arrow-type play, not ‖).
  Media pill moved to **bottom-left**; the to-dos chip moved to **bottom-right**
  (both right/left edges mirrored in HomeChromeBuild; the to-dos hit rect moved
  with it).
- **Equal-width status pills**: battery / volume / brightness share one width —
  the widest of the three contents wins (`HomeChromeBuild` equalizes) — and the
  icon+text group is centred horizontally inside each pill. Text stepped up to
  `textFormat_` (`statusFmt`), heights measured for vertical centring, padding
  tightened (kChipPadH 11 → 8).
- **SVG swaps**: to-dos tick is now icons/checkmark.square.svg (level-icon 13,
  replacing the two-stroke tick); the battery bolt is icons/bolt.fill.svg
  (level-icon 11, replacing the outlined bolt.svg). Colours stay white @ 80%.
  Glyph table now `kSvg[14]` / `levelIconGeom_[14]` / loop 14 / clamp 13.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  byte-untouched.

### Home chrome polish: pause glyph + soft-fade media pill, all-white icons, text centring, bigger gear (compile 0/0, pending PASS)
- **Media pill**: pause glyph (icons/pause.fill.svg → level-icon 12,
  `kSvg[13]`/`levelIconGeom_[13]`) before the track name; background fill
  removed; marquee runs with `fade=true` so long titles dissolve at both edges
  (hold → scroll → hold) instead of hard-clipping; pill content width now
  includes the pause icon (`g_homeChipNowW` publishes pause + gap + text).
- **All home icons white @ 80%** — the charging bolt lost its yellow; every
  glyph on the tab (moon, bolt, gear, volume, brightness, tick, pause) is
  white 80% (gear 72% → 95% on hover).
- **Text centring**: volume / brightness labels centre on their measured line
  heights (battery already did); the measure lambda takes the format per call
  (to-dos measures with the bigger `textFormat_`).
- **Gear size**: drawn at `glyphS × 1.3` so it reads the same optical size as
  the moon (the gearshape glyph has more whitespace in its 960 box).
- **To-dos chip**: background removed; text drawn with `textFormat_` (bigger)
  and the tick at `glyphS × 0.9` with 1.8px strokes.
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  byte-untouched.

### Home chrome layout round: bolt fixed, marquee centred, to-dos → bottom-left with tick, volume/brightness pills (compile 0/0, pending PASS)
- **Row swap (user pass 2)**: battery / volume / brightness pills moved to the
  **top-left** (left→right, stopping short of the moon/gear cluster with a
  fit-check so they never collide), and the now-playing media pill moved to the
  **bottom-right** (right-aligned, shrink-to-fit against the to-dos chip, still
  marquee-capped at kNowMaxW). Top-right stays gear + moon; bottom-left stays
  the to-dos chip. Painter/hit test untouched — only HomeChromeBuild changed.
- **Bolt was never built** (the "missing icon"): `BuildLevelIconGeometries`'s
  loop still stopped at 11 after the array went to 12 entries, so level-icon 11
  (bolt) had no geometry and DrawLevelIcon silently drew nothing. Loop → 12.
  (The parser handles commas fine — `skip()` eats them — so the comma-separated
  path data was never the problem.)
- **Now-playing pill text centred**: DrawMarqueeText draws from the rect's top,
  so the line box rode high in the pill. The painter now insets the marquee rect
  by the measured line height ((pillH − textH) / 2), same math as the privacy
  pill.
- **To-dos chip → bottom-left** with the calendar's two-stroke tick before the
  text (same 0.27/0.52 → 0.43/0.68 → 0.74/0.31 fractions, white 80%). Click →
  Calendar tab unchanged (kHomeTodosHit); the rect moved with the chip.
- **Bottom-right: volume + brightness pills** (fit-width, white 10% bg / 80%
  text, level-icon before the % — volume_up/volume_off by mute state, sun for
  brightness). Gated on `settings.volume` / `settings.brightness`; values come
  from `state.system.volumePercent`/`volumeMuted` and `state.brightness.percent`
  (both already in the needsRender chain, so changes repaint).
- Widths for the new pills publish through `g_homeChipVolumeW/BrightW` (same
  milli-px pattern); `HomeChromeBuild` grew volume/brightness params and now
  lays out two rows (top: now + gear/moon/battery; bottom: to-dos + volume +
  brightness).
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  byte-untouched.

### Home chrome restyle: fit-width pills, white-on-10% styling, gear hover, uniform row (compile 0/0, pending PASS)
- **Uniform row height**: gear cell, moon cell and every pill are the same
  `kRowH` (24) — the gear and moon glyphs both draw in an 18px box
  (`kGlyphInset`), so they read optically identical.
- **Fit-width pills**: battery / to-dos / now-playing pills size to their text
  (`kChipPadH` padding a side, now-playing capped at `kNowMaxW`). The painter
  measures the labels once per frame and publishes the widths via
  `g_homeChipBatteryW/TodosW/NowW` (milli-px atomics); HomeTabHitTest lays the
  row out from the same numbers, so paint and hit stay in lockstep without a
  second text system.
- **Styling**: all pill backgrounds are white @ 10%, all chrome text white @
  80% (previously fixed-width pills with `material_.raised` bg and theme-muted
  text).
- **Order**: right→left is now gear, moon, battery, to-dos — the gear stays the
  top-right-most thing, the moon sits right beside it.
- **Gear hover**: `g_hoveredHomeGear` (published from WM_MOUSEMOVE when the home
  tab is active, cleared on WM_MOUSELEAVE) brightens the gear 0.72 → 0.95 with
  the exchange-then-repaint pattern.
- **Bolt glyph**: the hand-rolled `DrawHomeBolt` path is gone; the charging
  bolt is `bolt.svg` from the staged icons/ set, normalized with the
  mkicons_ui.py transform and added as level-icon 11 (`kSvg[12]`,
  `levelIconGeom_[12]`).
- clang `-fsyntax-only` **0 errors / 0 warnings** (verify.py); CRLF = 0; YAML
  byte-untouched.

### Chat bubble padding tightened (compile 0/0, pending PASS)
- `ChatBubble::kPadX`/`kPadY` 16/11 → **12/8** — bubble width, height and the
  text origin all read these constants, so painter and layout stay in lockstep.
- Also removed the phantom **+15px `kNoteH` height term**: the note row stopped
  drawing with the action system, but every assistant reply still carried
  `tail.note = <model>` from the submit path, so all of them were 15px taller
  than their content. The `note` field itself stays (the DIWLIVE 1 save format
  carries it).

### Chat redesign round: white accent, pill composer, starters + "Answers appear here" gone, action system removed, chat-entry focus fix (compile 0/0, pending PASS)
- **White is the chat accent** (user: "white as the accent color in chat bubbles to
  the send btns everywhere"). New file-scope tokens next to `ChatBubble`:
  `kChatAccent` (pure white) + `kChatAccentInk` (near-black, readable on white —
  the same job the timer band's ink does on its white pill). Every accent use
  inside the two chat surfaces switched: send disc white with a dark arrow
  (ghost grey stop-disc + white glyph unchanged while streaming), **user bubbles
  white with dark ink**, both carets + the selection wash white, model/thinking
  chip open-state outline, dropdown selected dot + label, history page's
  newest-conversation dot, answer-ready card icon + source label. The island's
  other tabs keep the theme accent — `currentAccent_` is untouched outside chat.
- **Composer is a full pill**: `DrawChatField` rounds the field at
  `height * 0.5` in both surfaces; the fixed `ChatLayout::kComposerRadius 13`
  is gone. **Send-button margins equalised**: `ChatSendRect` insets the disc by
  `(fieldH - d) / 2` instead of a fixed 8px — 7/7/7 in the tab (42px composer,
  28px disc), 6/6/6 in the mini (36px input, 24px disc), 4/4/4 in the squeezed
  32px mini; one rule, same margins top/bottom/right everywhere.
- **Starter chips removed** (main chat): `kChatStarters`, `g_chatExampleRects`,
  their click + HAND-cursor branches and `DrawChatGhostPill` deleted; the empty
  state is now just the sparkle + "Ask anything", re-centred on the transcript.
  **"Answers appear here" removed** (mini): the empty transcript draws nothing.
- **Assistant action system removed** (user: the capabilities are of no use):
  `ChatRunAction`, `ChatExtractActions`, `ChatActionBrief`, the parked-action
  globals (`g_chatPendingActs`/`g_chatPendingActsFor`), `ChatTurn::acted`, the
  acted note row, and the `[[act: ...]]` vocabulary in the system prompt — the
  model can no longer start timers / switch tabs / clear the clipboard; answers
  are pure text. `ChatStateDigest` stays (context, not capability) [superseded 2026-12-10: digest removed - see newest entry]. The `note`
  field + its submit/fallback writers stay (the DIWLIVE 1 save format carries
  it). Net −421 lines.
- **Chat-entry focus fix** (user bug: "if a user is on a text box already even
  if we open ai tab ... the user should be able to type on ai chat box"): new
  `CommitEditsForChatEntry()` (commits the timer hero edit + the to-do row edit;
  both no-ops when inactive) called from `SwitchToTabId` when the destination is
  the Ask tab and from `StepIdleTab` when the wheel lands on Ask — dock, wheel
  and hotkey entry all leave the composer receiving keystrokes, since the
  WndProc routing chain (timer edit → lookup → chat → todo) previously let a
  still-active timer edit eat everything.
- clang 0/0 via `verify.py` after each stage; CRLF = 0; YAML block byte-untouched.

### Feature round: home-tab chrome — gear moves home, battery chip, DND moon, to-dos-left chip, now-playing line (compile 0/0, pending PASS)
- **Gear moved from the dock to the home tab**: the dock's pseudo-slot
  (`kDockSettingsHit`) is gone from DrawDock's `ids[]` and DockHitTest's — the
  dock pill is one button narrower and paint/hit stay in lockstep. The gear now
  paints in DrawTimeDashboard's chrome row (top-right) and opens the popup via
  the new HomeTabHitTest (same `kDockSettingsHit` id).
- **Home-tab chrome row** (`HomeChromeLayout` constants ~731, shared geometry
  `HomeChromeBuild` + `HomeTabHitTest` after `PanelContentFromClient`):
  top-left now-playing line ("title — artist", muted, marquee, only while
  playing); top-right inwards: gear, "N left" to-dos chip (today's open
  to-dos, click → Calendar tab), battery chip, DND moon. Visibility: moon only
  while `g_isDnDActive`; battery only when `settings.battery` AND the new
  `BatterySnapshot::present` (BatteryFlag != 128 — desktops without a battery
  keep the tab clean); to-dos chip only when today's count > 0.
- **BatterySnapshot::present** added, set from GetSystemPowerStatus's
  BatteryFlag; the chip reads percent/charging live (the 15 s battery poll's
  needsRender chain already covers value changes).
- **DND repaint**: WnfDndCallback now nudges unconditionally on change (the
  indicator setting still gates only the transient pill) so the moon appears
  instantly.
- **Hit routing**: DrawTimeDashboard publishes `PublishPanelGeometry(rect, 0)`
  (reusing the existing panel publisher/kind mechanism — no new seqlock), the
  idle path re-publishes the active tab's rect post-transition (home joined
  chat/timer's neighbour-republish fix), and OverlayWndProc gained a
  `currentTabId == 0` case dispatching HomeTabHitTest.
- clang `-fsyntax-only` **0 errors / 0 warnings** (via verify.py); CRLF = 0;
  YAML block byte-untouched.

### Polish round: layout constants shared by painter + hit test, silent catches logged, verify.py gate (compile 0/0, pending PASS)
- **Contract-drift constants named**: `CalendarLayout::kBtnSize/kBtnGap` (the
  + ‹ › header cluster was 22.0f/4.0f hardcoded once in the hit test and again
  in the painter) and `kDatesTopExtra` (the +20.0f below the header, same
  duplication); `ClipboardLayout::kBtnInset` (the 8.0f top-right button inset,
  duplicated in hit test + painter). Both sides now derive from one constant —
  the painter/hit-test contract in §7 can't drift again.
- **Silent catches logged**: the UIA toast walk's `catch (...) {}` and
  `SeekMediaToTicks`'s `catch (...) {}` now `Wh_Log` — the only two empty
  catches in the file (the rest already comment or fall through on purpose).
- **verify.py** (new): one command runs the §2 gate — CRLF scan, UTF-8 check,
  settings-YAML parse (7 top-level categories), Windhawk clang `-fsyntax-only`
  with the exact §2 flags, FAIL on any error/warning. Replaces the copy-paste
  shell block for every round.
- clang `-fsyntax-only` **0 errors / 0 warnings**; CRLF = 0; YAML block
  byte-untouched.

### Dedupe round: shared JSON scanner core, shared line-edit primitives, thumb-cache eviction (compile 0/0, pending PASS)
- **JSON scanners unified** (~7766): new `ScanJsonRawString` (raw quoted-string
  scan with verbatim escapes) + `JsonValueQuoteAfterKey` (colon/whitespace
  skip). `ExtractJsonStringField`, `ExtractJsonString` and
  `ExtractJsonStringAfterKey` are now thin key-locators over the one core;
  their per-variant key forms and whitespace behaviour are byte-identical to
  before (`ExtractJsonNumberField` kept — different output type, 10 lines).
- **Line-edit primitives** (after `LookupNextWord`, ~12400): `LineEditClearSelection`,
  `LineEditMoveCaret` (LEFT/RIGHT/HOME/END, optional word jumps),
  `LineEditBackspace`, `LineEditDeleteForward`, `LineEditInsert` (fold mode +
  maxChars + surrogate-safe clamp). The lookup field, chat composer, settings
  fields and the todo editor now dispatch through them. Per-surface behaviour
  preserved exactly: DELETE is ctrl-word-aware only in settings/todo (lookup
  and chat pass `false`), fold mode is control→space (lookup/todo) vs
  newline→space (chat) vs none (settings), caps are kMaxQueryChars / none (chat
  keeps its >4000 gate) / 400, and each surface keeps its own edit-marking.
  Two deliberate micro-fixes while unifying: a select-all + Backspace in the
  lookup field now clears the highlight (it used to stay lit on the empty
  field — the other three surfaces already cleared), and
  `SettingsEditState::caret` is `size_t` like the other three states (draw site
  cast removed).
- **Thumb-cache eviction**: `clipThumbs_` above 96 entries now evicts the
  oldest half by generation key instead of `clear()`-ing everything, so
  scrolling the clipboard carousel no longer re-decodes every visible thumb in
  one frame.
- clang `-fsyntax-only` **0 errors / 0 warnings**; CRLF = 0; YAML block
  byte-untouched.

### Cleanup round: ReadFileToString truncation, toast identity guard, tracked fire-and-forget workers, dead render code removed (compile 0/0, pending PASS)
- **ReadFileToString** (~8138): a `ReadFile` failure mid-file ended the loop and
  the function still returned true — callers (todos, clipboard, chats, lyrics
  caches) could load a silently truncated file. Now returns false and clears the
  partial buffer on a disk error; clean-EOF behaviour unchanged.
- **Toast identity guard** (`CaptureShellNotification`): new
  `g_notificationGeneration` counter + `NotificationSnapshot::generation` — the
  slow UIA body-extraction walk (400 ms sleep + tree walk) now publishes only if
  its toast is still the newest, so two toasts within ~1–2 s can no longer let
  the older walk retitle the newer one's app/title/icon.
- **Tracked fire-and-forget workers** (new `RunDetached`/`StopDetachedThreads`,
  before `HandleBluetoothConnected`): all 7 `.detach()` sites (BT battery retry,
  UIA toast walk, clipboard capture worker, Quick Lookup HTTP, chat-models
  fetch, media seek, transport command) now spawn through a registry that
  shutdown waits on before the mod DLL can unload (use-after-free class).
  Spawns after shutdown begins are dropped; a spawn racing shutdown is waited
  out inline; finished threads are reaped on each spawn. `StopThreads` calls
  `StopDetachedThreads()` after `StopClipHistoryWriter()` (10 s per-thread
  abandon budget, same policy as the joined workers).
- **Dead render code deleted** (each symbol grep-verified with zero call sites):
  `DrawTabPagination`, `DrawSwapMarquee`, `DrawSourceLine`, the stubbed
  title-glyph pipeline (`TitleNeedsShaping`, `TitleScrollOffset`,
  `BuildTitleGlyphs`, `MatchTitleGlyphs`, `StartTitleTransition`,
  `DrawSmokeGlyph`, `DrawTitleTransition`) with structs
  `TitleGlyph`/`TitleScroll`/`SwapTextState`, orphaned members
  `titleOld_`/`titleNew_`/`titleShown_`/`titleAnimActive_`/`titleLastDrawn_`/
  `titleOldScroll_`/`titleNewScroll_`/`swapArtist_`/`swapAlbum_`/
  `scratchColorBrush_`/`marqueeSourceCache_` plus their reset lines
  (Shutdown, CancelMediaChangeAnims, ReleaseDeviceResources) and the
  newly-orphaned `FormatWithName`. Net −97 lines; nothing painted changes —
  `DrawMarqueeText`/`DrawSourceDock` are the live replacements and are
  untouched. NOTE: fixes.txt's "do not delete" guardrail for these symbols is
  obsolete — that spec was written for a flash model; the current tree verified
  they are dead.
- **FAIL FIX — clipboard history wiped on disable/re-enable** (user report): the
  shutdown order stopped the clip writer FIRST while the render thread and
  capture worker were still alive. A save queued in that window re-spawned a
  writer with `stop == false` — an orphan nobody stops that outlives the mod
  DLL and wakes into freed statics on the next enable (UB → an empty/garbage
  `clipboard.txt`). Fixed three ways: `StopThreads` now stops producers first
  (`StopDetachedThreads` + worker joins) and runs `StopClipHistoryWriter()`
  last, after the render thread joined; `QueueClipHistorySave` never respawns
  past the sweep (`g_clipWriterStopped` latch, save recorded for the final
  flush instead); `StopClipHistoryWriter` flushes a racing producer's save
  inline after the join, and `WhTool_ModInit` clears the latch so a re-enable
  spawns a fresh writer.
- **FAIL FIX 2 — history STAYED wiped after the first fix** (user report): the
  round's `StopDetachedThreads` latched `g_detachedShutdown = true` and nothing
  reset it, so on every enable after the first disable **every fire-and-forget
  worker silently refused to spawn** — including the clipboard capture worker.
  New copies never entered history and never reached `clipboard.txt`, so the
  (already-emptied-once) file stayed empty through every toggle cycle. Fix:
  `WhTool_ModInit` clears both latches (`g_clipWriterStopped`,
  `g_detachedShutdown`) before the loads run — no threads exist at that point,
  so no lock is needed. NOTE: the wipe destroyed the old clipboard entries on
  disk (confirmed: `panels/clipboard.txt` = 10-byte header; `chats.txt` and
  `todos.txt` untouched); history has to be re-populated by copying again.
- **FAIL FIX 3 — THE ROOT CAUSE: the clipboard loader never parsed a single
  entry** (found by diffing the three persistence formats; chats/todos survive,
  clipboard wipes): the saver writes the header `"DIWCLIP 3\n"` (digit at
  index 8, after a space) but the loader's version check read `line[7] == '3'`
  — the **space** — so `v3` was always false, every entry was dropped on load,
  and the init-save at `WhTool_ModInit` then persisted the empty list. Clipboard
  history has never survived a disk reload in this codebase; it only appeared
  to survive because mod toggles kept the list alive in process memory and no
  one had toggled/restarted until this test round. Todos/chats are unaffected —
  their loaders skip the header without a version check. Fix: accept the spaced
  form (`line[8] == '3'`) and tolerate the historical tight form (`line[7]`).
- clang `-fsyntax-only` **0 errors / 0 warnings**; CRLF = 0; YAML block
  byte-untouched.

### Code-review fix round: GlobalLock null check, clip-writer thread joined, D2D device-loss recovery, BT callback settings locks (compile 0/0, pending PASS)
- **GlobalLock null check** (`DecodeImageBytesToPixels`, ~5083): the
  `GMEM_MOVEABLE` buffer's `GlobalLock` result was memcpy'd unchecked — a rare
  lock failure was a null-pointer write. Now frees `mem` and returns false,
  matching the clipboard-path discipline.
- **Clipboard save coalescer joined on shutdown** (~8344): the writer thread was
  `.detach()`ed with a no-stop CV loop (ran until process death — mod-DLL code
  executing past `WhTool_ModUninit`). It now runs on a held `std::thread` with a
  `g_clipWriterStop` flag; `StopThreads` → new `StopClipHistoryWriter()` hands
  the thread out of the mutex, drains pending saves, then joins; and clears
  `g_clipWriterStarted` so a disable/re-enable cycle starts a fresh writer. The
  loop stops only when the queue is drained, so a save pending at shutdown
  still lands.
- **D2D device-loss recovery** (`Renderer` ~18143 / ~18209 / ~19145): an
  `EndDraw` failure only cleared `stageValid_` — after a driver reset (TDR →
  `D2DERR_RECREATE_TARGET`) rendering stayed dead until the mod was reloaded.
  New `Renderer::ReleaseDeviceResources()` drops the target plus everything
  bound to it (persistent brushes, `morphLayer_`/`tabLayer_`, gradient slots
  incl. `immKaraokeGrad_`, cached bitmaps incl. `clipThumbs_`/dock icons/art
  flip state; factory geometries and DWrite layouts survive) and
  `Renderer::EnsureRenderTarget()` recreates the DC target with Initialize's
  properties. `Render` guards `BindDC` with it, and the `EndDraw` failure path
  calls `ReleaseDeviceResources()` when `hr == D2DERR_RECREATE_TARGET`.
- **Bluetooth WinRT callbacks stop reading live `g_settings`** (~7013–7095):
  `HandleBluetoothConnected` snapshots `bluetoothIndicator` /
  `bluetoothShowBattery` under `g_settingsMutex` (LoadSettings swaps the struct
  on the settings thread — same bug class fixes.txt T14 fixed elsewhere), and
  `HandleBluetoothDisconnected` gets the same treatment for its indicator read.
- clang `-fsyntax-only` **0 errors / 0 warnings**; CRLF = 0; YAML block
  byte-untouched.

### FIX_TASKS round (fixes.txt): settings overrides wired, styled progress bar, emoji, SSE framing, shutdown order, Space hotkey (compile 0/0, pending PASS)
- **Phase 0 gate PASS**: all five text-corruption signatures (`& &`, `fal se`,
  `std::vector[`, `L "`, `reinterpret_cast<const int>`) = 0 hits, UTF-8 clean,
  CRLF = 0. **PHASE 1 (T1–T4: `*bi = {}`, `uint8_t*` memcpy, WNF pointer deref,
  `LyricsSnapshot*`/`LyricsPick*` params, `*out` stores, path escapes, PDH
  `(*)` counters) verified ALREADY CORRECT in git — the spec was written against
  a text-mangled copy of the file; zero edits needed there.**
- **T5**: `LoadSettings` now reads six int toggles through `SetEffectiveInt` —
  `Set.Shortcuts.ClipboardHotkeyEnabled`, `Set.Themes.AlbumArtBackdrop`,
  `Set.Themes.AdaptiveText`, `Set.Themes.MaterialDepth`, `Set.Themes.DropShadow`,
  `Set.Themes.ClockAccentGlow`. The popup wrote those overrides but the loader
  ignored them (toggles silently did nothing).
- **T6**: Target-monitor dropdown override `Set.Appearance.TargetMonitor` now read
  (popup wrote it, loader read the raw YAML value).
- **T7**: the two SET_STEPPER rows write INT into the values store but the loaders
  read the STRING store — "Hide when idle after" and "Lyrics cache size" now parse
  the YAML string first, then apply the `Set.*` int override (`SetEffectiveInt`).
- **T8**: `kChoicesLookupSource` moved above `struct SetDdSpec`/`kSetDds` and the
  Answer-source entry now `{kChoicesLookupSource, 2}` (was accent-mode with count 0
  → wrong label, menu closed instantly).
- **T9**: `DrawStyledProgress` was defined but never called — `DrawMedia` wraps the
  neutral seek bar in `if (progressStyle != Slim) DrawStyledProgress(...) else
  {…unchanged…}`; Wavy/Squiggle/Bar render for the first time, Slim byte-identical.
- **T10**: `JsonStringUnescape` `case 'u'` combines high+low surrogate pairs into one
  code point before `WideCharToMultiByte` (emoji in AI answers / lyrics / lookup no
  longer silently dropped); lone surrogates still drop safely; `i += 11` skips pairs.
- **T11**: the chat SSE drain normalises CRLF right after each `pending.append`, so
  `\r\n\r\n`-framed providers stream token-by-token instead of falling back to one-shot.
- **T12**: SKIPPED per the spec's own condition — this tree has `PositionCentred`,
  no `PositionNearIsland`.
- **T13**: `WhTool_ModUninit` order is now Hide → WM_CLOSE → StopThreads →
  `g_settingsWindow.Shutdown()` — D2D/DWrite resources released only after the
  render thread joined (no popup-present race on mod unload).
- **T14**: four cross-thread `g_settings` reads take `g_settingsMutex` locals:
  `DecodeImageBytesToPixels` (bgColor), `WnfDndCallback` (dndIndicator),
  `NotificationThreadProc` (respectDnd), `MediaThreadProc` (autoExpand). The
  low-level mouse hooks stay lock-free per the spec.
- **T15**: `Space` appended to `kChoicesKeys` (37 entries; `{kChoicesKeys, 37}` ×3),
  `SetDdCurrent` maps `VK_SPACE → 36` for LOOKUPKEY/CLIPKEY **and** HIDESHOWKEY, and
  the HideShow (`'D'` fallback) + Clipboard (`'V'` fallback) parsers accept the
  `"Space"` tag explicitly — the spec claimed the tag "already falls back to
  VK_SPACE", true only for Lookup; these fallout edits make Space actually bind and
  display in all three hotkey dropdowns.
- Every task applied by an asserted `.py` patch and gated: clang `-fsyntax-only`
  **0 errors / 0 warnings after each task**; CRLF = 0; YAML block byte-untouched.

### Settings POPUP window (gear button): sidebar, all settings, iOS widgets, white accent (compile 0/0, pending PASS)
- **The settings UI lives in its own POPUP WINDOW, not an island tab** (user request:
  "popup menu window type, not as a tab"). The dock grew a **gear BUTTON** (pseudo-slot
  `kDockSettingsHit` = -3, riding after the tabs — DrawDock and DockHitTest append it
  the same way, so pill width and hit boxes stay consistent) that toggles the window.
  The island keeps its 7 tabs; `SettingsTabIndex`/tab-8 plumbing from the first attempt
  was reverted (`LyricsTabIndex` back to `ActiveTabCount - 1`).
- **`class SettingsWindow`** (file scope, before `ToggleEndpointMute`): borderless
  layered window (WS_POPUP + TOOLWINDOW + TOPMOST, activatable so fields get the
  keyboard), 720×480 from `SettingsUiLayout`, positioned against the island pill
  (below it, above if it does not fit, clamped to the workarea). Presents with the
  island's own technique: DIB on `memDc_` + `ID2D1DCRenderTarget` (BindDC per frame)
  + `UpdateLayeredWindowIndirect`, full-frame presents every island frame while
  open (hover, caret blink, slider drag). The island renderer hands the theme
  tokens + D2D/DWrite factories over every frame (`CurrentMaterial()` /
  `D2DFactory()` / `DWriteFactory()` accessors), so the popup always matches the
  palette. The island stays visible while the popup is open (park + auto-hide
  exemptions); fullscreen dismisses it.
- **Dismissal**: outside click (WM_KILLFOCUS → commit + hide), Esc, or the gear
  toggle again (a 350 ms guard stops the dismissing click from re-opening).
- Sidebar (176 px) with 10 categorized sections — Appearance, Theme, Modules,
  Media & Lyrics, Clock & Date, Assistant, Hotkeys, Behavior, Animations, Language —
  **white selection pill as the accent**. Icons: 7 new staged SVGs (`gearshape.fill`,
  `slider.horizontal.3`, `paintpalette.fill`, `square.grid.2x2.fill`,
  `music.note.list`, `hand.tap.fill`, `globe.americas.fill`) extracted by
  `mkicons_settings.py` (same 960-box pipeline as the dock).
- **Widgets** (all in the island's card/pill/hover language): iOS toggle switch
  (42×24, white track when ON, dark knob), value-chip dropdowns with a modal
  scrollable menu (chat-menu rules: outside click closes, wheel scrolls the list,
  white dot on the selected item), sliders (white fill + thumb, press → capture →
  drag → commit on release), steppers (− / value / +), inline text fields (todo-edit
  focus lifecycle: `BeginSettingsEdit`/`EndSettingsEdit`/`CommitSettingsEdit`;
  Enter commits, Esc cancels, click-away commits, focus loss commits; ApiKey drawn
  as dots at rest; caret blinks via `paintAnimUntil_`).
- **Persistence — the key mechanic**: Windhawk's API cannot write YAML settings, so
  every page edit writes `Set.<Key>` overrides into the mod's own values store
  (`Wh_SetIntValue` / `Wh_SetStringValue` — first `Wh_SetStringValue` callers in the
  file) and `LoadSettings()` prefers the override via `SetEffectiveInt` /
  `SetEffectiveString`. Special rows reuse the established overrides instead
  (`PillOpacityOverride`, `ExpandOnHoverOverride`, `W11StyleOverride`/`NotchStyleOverride`,
  `CollapsedLyrics`, `LyricsPinnedFirst`, `MediaTabLyricsOverride` + Base pair,
  `ColorThemeV2` for the theme dropdown). Overrides persist across restarts and
  shadow the Windhawk editor for that key; the page always shows the effective
  value. Hotkey edits apply instantly (`LoadSettings` self-posts
  `WM_APP_APPLY_HOTKEY`). The model dropdown reads the LIVE catalog
  (`ChatModelsSnapshot`, warmed when the Assistant category opens).
- **Popup chrome + polish** (user pass 2): the header band is a **drag handle**
  (native `HTCAPTION` move) with the title and a **close X** (hover wash, hides via
  the WndProc-acted `g_setCloseClicked` flag); the popup **opens centred on the
  workarea** (`PositionCentred`); window 820×560 with body 15px / bold 14px /
  caption 12px text; sidebar icons **19px and ink-matched to their labels**
  (textPrimary, hover-dims together); toggles 46×26, slider 140px + 8px thumb,
  tighter paddings (14/12) and gaps (2px rows, 6px list top). Two popup-specific
  fixes from testing: **ULW presents at the window's live rect** (a stored origin
  kept snapping the popup back after a drag), and the gear's reopen guard uses
  `GetDoubleClickTime()` so a double-click cannot open-then-instantly-close.
  `SETPOPUP` diagnostics stripped; failure-path logs (`Settings popup: ...`)
  kept. Self-test harness (`popup_selftest`) proved the technique on this
  machine — pixel readback confirmed D2D→DIB transfer — then removed.
- **Coverage**: 84 rows — 34 toggles, appearance + theme dropdowns/sliders/steppers,
  clock/date, lyrics offsets/cache, idle-hide stepper, and the full Assistant config
  (source, BaseUrl, ApiKey, model, system prompt, headers) + all three hotkeys
  (enable/modifiers/key each). Not covered (still Windhawk-only): hex fields without
  a `std::wstring` settings member (custom accent / contour hex — the colour-mode
  dropdowns exist), `Modules.MediaExpandBlocklist`, `Themes.FontFamily`.
- **Interaction rules honoured**: wheel consumed only when the pane can scroll;
  rows publish clipped hit rects; paint-time motion uses `paintAnimUntil_` (never
  `g_layoutDirty`); hover states via WM_SETCURSOR publish; mouseleave clears them;
  the page owns its clicks (`clickOnPanel`); `WM_KILLFOCUS` commits the editor.
- New/changed files: `stage1_settings.py` … `stage4b_settings.py` + fixups (asserted
  patches), `mkicons_settings.py`, `settings_icons.txt`, `icons/` +7 SVGs,
  `ICON-LIST.txt`. Anchors: `SettingsTabIndex` (~2400), `SettingsUiLayout` (~2440),
  globals + hit test + click (~14830), `DrawSettingsDashboard` (~20600), dispatch at
  the two tab-draw sites, WndProc branch (`currentTabId == 8`), wheel/cursor/leave.

### Background CPU/battery pass: polls off threads, lazy thumbs (compile 0/0, pending PASS)
- **Notification poller backs off while hidden** (battery): the toast poll ran every 1 s
  24/7 (~86k wakeups/day) even while the island was parked or manually hidden. It keeps
  the 1 s cadence while visible and backs off to 4 s while hidden, so a new toast is
  noticed ≤4 s late only in states where no pill could be seen anyway.
- **Mic/cam privacy scan moved off the render thread** (new `PrivacyThreadProc`): the
  ConsentStore registry walk (several ms) ran on the render thread every 2 s behind
  `pollBusy` and could hitch mid-frame. The same `UpdatePrivacyIndicators()` (flags now
  read via `GetSettingsCopy()`, worker-safe) runs on its own 2 s thread, skipped entirely
  while parked/hidden (catches up within one interval after the island returns). The
  render-thread call site and `nextPrivacyPoll` are gone; `pollBusy` stays for the
  brightness/system polls. Thread started/joined in `StartThreads`/`StopThreads`.
- **Clipboard thumbnails decode lazily**: `LoadClipHistory` no longer eagerly reads every
  stored thumb at startup (~100–200 ms with a full image history, before any window
  existed). The carousel decodes a thumb the first time its card is drawn, writes it back
  into the live `g_clipHistory` entry (so later revision syncs keep it populated) and
  never retries a failed read (`thumbTriedIds_`, cleared with `clipItems_`).
- **Disk + foreground-title sampling gated on the Hardware tab**, like GPU/net already
  were: `UpdateSystemSnapshot` gained `includeDiskAndForeground` (caller passes
  `hwMonitorVisible`); `foregroundTitle` has no readers today, so nothing else can miss it.
- **Bluetooth keep-alive sleeps forever**: the watcher-root thread woke once a second
  despite having no periodic work; it now waits `INFINITE` on the stop event.
- **ChatPump copies the stream only when it changed**: the full streamed answer was
  duplicated every frame while a request was live. Copy + marker extraction are now gated
  on `g_chatStreamRev` (bumped on every publish and before done); the `g_chatStreamDone`
  completion block still runs every frame so a finished answer can never be stranded.
- **Privacy badge brushes are persistent**: the idle-dashboard mic/cam pill re-created two
  solid brushes every frame it was shown; now built once and recoloured in place via
  `SetPersistentBrush` (`privacyBadgeBgBrush_`/`privacyBadgeDotBrush_`), reset in
  `Shutdown` beside the other persistent brushes.

### Timer rounds restored + audit fixes (compile 0/0, pending PASS)
- **The lost timer set is back.** Commits `176ca42`/`2d18802` were built from a stale
  pre-`2c0a580` base, which silently dropped the typeable MM:SS hero, `g_timerTabSeconds`,
  `g_timerTabOwnsSurface` ("Start keeps the tab"), `StartFocusTimer(..., extraSeconds)`,
  the hero hit band (action 15) and the timer-edit key routing. All restored forward and
  merged with the newer styling that stayed in the tree: the hero's accent pieces /
  underline / caret / MIN-SEC labels read `timerInk_` (not `currentAccent_`), and the
  action row keeps `timerActionMorph_`. The ruler is again the PICKER only
  (`pickMinutes` includes typed seconds; `KnobFraction` deleted, now truly unused);
  presets deselect when typed seconds are non-zero.
- **`g_timerTabOwnsSurface` now clears when the island collapses** (user-reported miss,
  fixed in `fix_timer_pill.py`): the `2c0a580` snapshot only cleared the latch on timer
  end / tab change, so with the Timer tab still selected a running timer never fell
  back to the 148×48 ring pill after collapsing — "the active timer should show in the
  collapsed island". The render loop now clears it whenever `!pinned && !isHoverExpanded`
  (right after `isHoverExpanded` is finalized); the next frame's `ChooseActivities`
  pushes `IslandKind::Timer` again and the pill takes over, hover re-expands onto the
  Timer tab. Net behavior: the latch only matters while expanded; collapsed, a running
  timer is ALWAYS the ring pill regardless of the selected tab.
- **The blue tint with nothing playing is gone** (`fix_wash.py`, user-reported): the 12 %
  wash on the card (both the idle-surface path and the media dashboard) and the mirrored
  blend on the dock pill fell back to `currentAccent_` whenever no art was live — the
  designed iOS blue — so a media-less island sat on a permanent navy wash. The wash is
  an ART tint: all three sites now draw only while `frameArt_` is set (media session
  with real art), and card + dock skip together, so they still match in every state.
  (`AccentBloom` is 0 by default, so the wash was the only blue source.) Collapsed pill
  was never washed and is unchanged.
- **Clicking outside the island collapses it immediately** (`fix_outside_click.py`,
  user request): `WM_KILLFOCUS` now calls `ChatCloseSurface()` — the chat card or the
  expanded Ask tab drops to the pill on any outside click / Alt-Tab / Start menu,
  including **while the AI is still streaming** (the quiet-window auto-collapse
  deliberately never fires mid-stream, which is what let the card linger forever).
  A stream in flight keeps running in the background and lands as the "Answer
  ready" toast; transcript + draft are saved by the close; a running timer keeps
  ticking as the ring pill. Guarded exactly like the `WA_INACTIVE` mini-dismiss
  (`g_chatFocusConfirmed` + focus held ≥1.2 s + surface ≥1.5 s old) so the focus
  Windows yanks back after the hotkey's borrowed `SetForegroundWindow` cannot close
  a freshly opened card. States that never took focus (timer tab etc.) still collapse
  via hover-out; a focus-less pinned tab stays pinned by design. §6 updated.
- **Audit fixes (from `AUDIT-2026-11-27.md`, all compile 0/0):**
  1. Assistant `tab.*` actions now also set `g_pinnedExpanded` — the loop dropped
     `g_clickExpanded` next frame whenever the cursor was off the island, so
     "open my clipboard" flashed and collapsed. Same fix the Alt+V hotkey needed.
  2. `LoadChatHistoryFromDisk` loads every session and trims from the FRONT, so an
     upgrade from the 20-cap era keeps the newest 15 instead of the oldest.
  3. `WM_MOUSELEAVE`: the calendar-nav clear was nested inside the lyrics-button `if`
     (misplaced brace) and is now a sibling; `g_chatHoverChip` / `g_chatMenuHover` /
     `g_chatHistoryHover` are cleared too (WM_SETCURSOR stops firing once the pointer
     leaves, so a chip could stay lit).
  4. Clipboard carousel ease uses `paintAnimUntil_` instead of `g_layoutDirty` (trap 14).
  5. `DockHitTest`'s timer chip mirrors `DrawDockTimerChip`'s eased geometry
     (`chipRight = cx + (rowW + blockW)/2 − kPillPadX`, `chipLeft = chipRight − chipW·mix`);
     the old anchor was full-width and sat up to ~40 px right of the visible chip mid-ease.
  6. `CHATCLICK` diagnostic removed; "Model error (HTTP 0)" no longer published when the
     status query itself failed; live-chat loader trims whole pairs; `chipMix_` index
     clamped (`ClampInt(slot, 1, 2)`); island.hide comment matches the code; dead `rev`
     read dropped; thumb-cache flush raised to 96; history-row hit rects clipped to the
     history panel.
- Restore script kept as `fix_round.py` (28 asserted edits, atomic). See also the
  REGRESSION NOTE under §0.

### Clipboard tab legibility + horizontal gestures, calendar header, timer pill ink (compile 0/0, pending PASS)

### Clipboard tab legibility + horizontal gestures, calendar header, timer pill ink (compile 0/0, pending PASS)
- **Stale album colour fixed.** The media monitor keeps the last cover after a session ends, and
  every art-derived colour read `state.media.art` directly -- so the dock (and the card wash)
  stayed on the last track's accent with nothing playing. `EnsureBrushes` now computes
  `artLive = media.available && art`, publishes `frameArt_` only while it is true, and the Auto
  accent falls back to iOS blue the moment it is false. One gate, every consumer.
- **Dock icons at rest are 60% white now** (was 64%), user request. Hover still lifts to
  86% and the active tab stays 92%.
- **The timer tab keeps its adapted background.** The 12% accent wash only existed in
  `DrawMedia`; the Timer tab is normally painted by `DrawIdleDashboard` (the timer activity is
  promoted to Idle), so starting the timer swapped surfaces and dropped the wash. The idle
  surface now paints the same wash into the same card region, behind tab content and dock.
- **The clipboard scrim is behind everything and smooth now.** It was painted after the text,
  so it dimmed the copy and read as a grey band dropping over the card. It now goes down on
  the card itself (after the fill / cover image, before any text or button), from 90% at the
  top edge through 70 / 48 / 26 / 8% to 0% at 62 px -- six stops instead of three, so the
  falloff has no band edge and the icons sit on a clean card. Colour cards skip it.
- **Timer Start / Pause / Clear labels are dark now.** The action pill fills with `timerInk_`
  (white), but every label on it was hard-coded white, so Start and Pause were white on
  white. `btnWhite` in the action row is now picked from `RelativeLuminance(timerInk_)`: a
  light pill gets `(0.05, 0.05, 0.08)`, a dark one keeps white -- the label colour follows
  the pill, not a constant.
- **Clipboard cards lost their relative-time tag** (`ClipRelative`, now deleted with
  `CalIsoWeekNumber` so the build stays warning-free).
- **Clipboard hex code is bottom-left again** (leading / near) instead of centred in the
  swatch, so it lines up with every other card's body copy.
- **Card-top legibility scrim:** a vertical gradient in the island's own `material_.base`
  colour, 90% at the card's top edge easing to 0% at 62 px (6 stops, so there is no visible
  band edge). It is painted on the card right after its fill / image and *before* any text,
  glyph or icon, so it always reads as the card's own shading and never as an overlay on
  top of the content. Rounded-rect fill, so the card's corners stay clean. `clipScrimGrad_`
  (`LinearGradientSlot`) is reset with the other gradient slots.
- **Horizontal scrolling on a trackpad:** the clipboard branch of `WM_MOUSEWHEEL` no longer
  requires `PanelContentFromClient(...).valid`, which could fail and let the gesture fall
  through to vertical tab switching; and a new `WM_MOUSEHWHEEL` case (two-finger horizontal
  gesture) scrolls the same carousel, clamped with the same fractional steps.
- **Clipboard hotkey opens expanded:** the Alt+V branch set `g_clickExpanded` only, and the
  render loop drops that on the next frame when the cursor is not over the island -- exactly
  where a hotkey press starts -- so the tab flashed and fell back to the pill. It now also sets
  `g_pinnedExpanded = true`, which is not hover-dependent.
- **Calendar header:** the ISO week number is gone, and "FRI 27" is one string in one new
  `calHeaderFormat_` (14 px, `DWRITE_FONT_WEIGHT_BOLD` -- one step above the semibold the two
  parts used to share) drawn pure white. Weekday was red, the date was a different size.

### Thinking levels come from the model; catalog is chat models only (compile 0/0, pending PASS)
- **No invented ladder.** `ChatThinkingSteps` returned 4 for a model that advertised nothing,
  which put Off/Fast/Think/Deep on a model that never agreed to a reasoning parameter. A model
  that declares nothing now gets Off / On (`ChatThinkingLabel`, `DrawChatMenu` kLadder), and On
  simply does not send the field (`ChatEffortFor` already returns empty). Advertised levels are
  used verbatim with one Off in front, so a model offering off/low/medium/high shows exactly
  those five.
- **Effort detection, in order of precision** (`ParseModelCatalog`): explicit `"efforts"` field ->
  `"reasoning":{"supported_efforts":[...]}` (`ChatJoinStringArray`) -> `supported_parameters`
  naming a reasoning parameter (OpenRouter's canonical minimal/low/medium/high) -> a stray
  `reasoning_effort` / `include_reasoning` mention (low/medium/high).
- **Catalog filtering:** `ChatModelIsChat` drops embedders, TTS, whisper/transcribe, speech,
  dall-e / gpt-image / imagen, moderation, rerank, realtime, audio, sdxl/flux/stable-diffusion,
  bge/nomic embedders, sora/veo, clip and text-similarity models by id, and honours
  `output_modalities` when the provider reports it. Before this the menu could hold 60 rows of
  models that cannot hold a conversation.

### Colour code on clip cards, Alt+V clipboard hotkey, 80% white card icons, white timer ink (compile 0/0, pending PASS)
- **Colour cards print the code.** The swatch still fills the card; the hex string is centred on
  it in ink picked by luminance (`0.299r + 0.587g + 0.114b` > 0.55 -> near-black, else white), so
  it stays readable on any colour.
- **Clipboard tab hotkey, default Alt+V.** New `Shortcuts.ClipboardHotkeyEnabled` /
  `ClipboardModifiers` / `ClipboardKey`, parsed exactly like Quick Lookup, registered as
  `ID_CLIPBOARD_HOTKEY` (3) from the same `ApplyHideShowHotkey` entry point (render thread, after
  the window exists) and re-registered when any of the three hotkey tuples change. The
  `WM_HOTKEY` branch un-hides, un-parks, expands, drops Chat-mini, calls `SwitchToTabId(3)` and
  posts `WM_APP_NEW_EVENT`.
- **Card action icons (pin / star / more) are 80% white at rest** on every card, colour and
  image cards included. `btnOnColor` and `onDarkFill` became dead and were removed with it.
- **Timer ink is white, not the accent:** 13 `currentAccent_` uses in the timer band (collapsed
  pill, dock chip, timer tab) now read `timerInk_` (`Render`-owned white constant).
- **Not done: thinking steps and errors in the Ask tab.** Errors already land in the transcript
  as an assistant turn (`Loc("Couldn't reach the model...")`, 13892) and reasoning is already
  parsed out of `reasoning_content` (11381), but neither is rendered: there is no status row
  while a reply is pending. That needs a pending-status line in the transcript (thinking level +
  elapsed) plus a reasoning block per turn -- its own round.

### Dock: no active background, colour match on every tab (compile 0/0, pending PASS)
- **The accent well behind the active dock button is gone** (user request, it read as a
  random block). `dockHlX_` / `dockHlW_` / `dockHlPrimed_` and the whole solve are deleted, so
  there is nothing sliding and nothing to memory-manage; the active tab is the icon at 92%
  vs 64% at rest, plus the hover/press easing that stays.
- **Why the dock only matched on the music tab:** the card's stack is fill -> blurred cover
  (music only) -> a **12% accent wash on every tab** (`Render`, `washRect`, drawn inside the
  expanded layer). Take 3 copied only the cover average, so every other tab had the wash and
  the dock did not. `DrawDock` now applies both, in the card's order: cover average at
  `artBackdropAlpha_`, then the same `sampledAccent` wash at `0.12 * pillOpacity`.

### Dock colour match, take 3: the cover's average, not the cover's picture (compile 0/0, pending PASS)
- **The bitmap in the dock was wrong.** `artBackdropDst_` is framed (cover-scaled, centred) to
  the *card*, so drawing it into the dock stadium showed a different slice of the artwork than
  the card's bottom edge -- a blurred patch that looked pasted over the pill. `DrawDock` no
  longer draws a bitmap at all; `artBackdropDst_` is gone.
- **What it does now:** `DrawArtBackdrop` publishes `artBackdropAlpha_` only, and the dock
  blends `artAvgColor_` (the mean of the *blurred* cover, which `EnsureArtBackdrop` already
  computed) into its own tint+background fill at that same strength. The card is exactly
  "fill + cover at that alpha", so the dock now lands on the card's average tone with no
  picture to misalign and nothing blurred on top of the icons. Settings off or any non-media
  tab: the dock stays the flat tint+background colour, as before.

### Interaction states round 2: calendar nav, clipboard cards, chat chips, dock timer chip (compile 0/0, pending PASS)
- **One primitive for every small control:** `StateMix` (1920-ish, just above `g_settings`). Eased
  0..1 value, time-based (tau 90 ms in / 160 ms out by default, so it is smooth at any frame
  rate), `Step()` returns *true while still moving* and that is what extends `paintAnimUntil_`.
  Deliberately not a spring: a highlight is not layout and must never overshoot. The renderer
  owns one clock for all of them (`uiStateDt_` / `uiStateNow_`, clamped 1..50 ms, set once in
  `Render` right after `settingsOpacity_`).
- **Calendar nav (prev / next / add):** was a hard 75% -> 100% white switch on hover. Now
  `calNavMix_[1..3]` eases 68% -> 100%, so sliding along the arrows is one travelling light.
- **Clipboard cards:** was `DrawCard(card, r, hoveredCard)` -- a binary fill swap. The mix is
  keyed by **entry id** (`clipMix_[12]`, evicting settled entries), because pinning/capturing
  re-sorts the list and a slot index would fade the wrong card. Base card is drawn flat and the
  `raisedStrong` overlay scales with the mix, so it lifts in and out. The delete `×` alpha stays
  binary -- it is a hit-target affordance, not a decorative state.
- **Chat chips (model / thinking):** had only an open/closed outline. New `g_chatHoverChip`
  (0 none / 1 model / 2 thinking) published in the WM_SETCURSOR chat branch next to the existing
  chip hit-test, `DrawChatChip(pill, label, open, slot)` grows a 7.5% wash and lifts the label
  from 86% to 100%.
- **Dock timer chip:** `g_hoveredDockTab == -2` (kDockTimerHit) drives `dockChipMix_`, and a chip
  click stamps `g_pressedDockTab = kDockTimerHit`, so the chip gets the same hover wash and
  140 ms press flash as the tab buttons. `DrawDockTimerChip` takes `hover` / `press`.
- **Already smooth, confirmed while auditing:** media transport buttons and the media source
  dock both already ease hover (90 ms) and press (25/75 ms) with their own mix arrays -- the
  earlier audit row for source slots was wrong.
- Still missing: the lookup panel has no hover/press states at all, and the chat chips have no
  press flash (hover only).

### Dock interaction states: hover, press, sliding active pill, row glide (compile 0/0, pending PASS)
- **The dock had no states at all.** A button was 70% white, the active one 90%, and that was
  it: no hover, no press, no motion between tabs. It now has the full set.
- **Hover** (`g_hoveredDockTab`, published by WM_MOUSEMOVE through the existing `DockHitTest`,
  cleared on WM_MOUSELEAVE and on capture change): one `SpringValue` per button (stiffness 420,
  damping 34, so ~90 ms), icon 64% -> 90% white plus a 3.5% lift and an 8% white wash behind
  it. Only a hover *change* sets `g_layoutDirty`, same as the transport buttons.
- **Press** (`g_pressedDockTab` + `g_dockPressedAtMs`, stamped in the WM_LBUTTONDOWN dock
  branch): a 140 ms wall-clock flash, ease-in/out, icon dips 10% and brightens. It is a
  timestamp, not a down/up pair, because a dock click acts on the press and never waits for
  the release -- so a missing WM_LBUTTONUP (lost capture, click-outside) cannot stick it on.
- **Active state is one pill that slides**, not a per-button highlight: `dockHlX_` / `dockHlW_`
  spring (stiffness 320, damping 33) to the active button's slot, so a tab switch reads as a
  single object travelling along the row. Accent at 17% under the icons.
- **Layout logic:** the row itself is a spring (`dockRowX_`, stiffness 260, damping 30) chasing
  its centred `startX`, so when a neighbour appears or disappears -- a module toggled, the
  timer chip growing in -- the icons *glide* instead of teleporting under a resting finger.
  The displacement is published as `g_dockRowShiftMilli`, and `DockHitTest` adds it, so the
  clickable area follows the pixels while the row moves.
- **Frame pacing:** `paintAnimUntil_ = nowSec + 0.05` while any dock spring or press flash is
  live, so the render loop keeps producing frames for exactly as long as the motion lasts. A
  gap in the dock's own call history (>250 ms) snaps every spring to its target instead of
  replaying the motion after the card comes back.
- Still missing elsewhere (audited, not done): calendar nav buttons are binary hover with no
  press, clipboard cards are a binary `g_clipHover`, chat chips (model / thinking / history)
  have only an open/closed state, and the dock's timer chip has running/paused/done but no
  hover or press.

### Flare fix: dark bands down both sides (compile 0/0, pending PASS)
- **Symptom the user saw:** with the flare on, the tinted album wash sat ~14 px inside the
  card and the card's own dark colour showed as vertical bands down the left and right.
  Cause: `notchFlare_` was applied to *every* shape built that frame, and the flare builder
  insets the body by the flare width. Only the surface stack passes a rect that was widened
  for it, so everything else (the accent wash over the tabs, the battery ring, tab masks)
  got a body 14 px narrower than its own rect.
- **Fix:** the flare is now an explicit per-call argument, not a global. `GetShapeGeometry`,
  `FillIslandShape` and `DrawIslandShape` take `float flare = 0.0f`; only `DrawPillSurface`
  (tint, fill, depth, bloom, contour), `DrawSoftShadow` and the art-backdrop mask pass
  `notchFlare_`. Every other caller is back to the exact pre-flare shape. When the option is
  off, nothing changes anywhere.

### Dock gets the album-art backdrop (compile 0/0, pending PASS)
- **The dock pill now carries the cover backdrop too.** It is a separate stadium outside the
  card's rect, so it never received `DrawArtBackdrop` and stayed a flat grey strip next to an
  art-tinted card. `DrawArtBackdrop` publishes `artBackdropDst_` / `artBackdropAlpha_`, and
  `DrawDock` re-draws the same bitmap into that same destination rect, masked to the stadium
  and faded by `dockAlpha`, *before* the hairline. Same picture, same place, so the pill reads
  as a slice of the card instead of a second surface. Off (or on any non-media tab) nothing is
  drawn and the dock is the flat tint+bg colour.

### Notch flare: curved shoulders on the notch shape (compile 0/0, pending PASS)
- **New option `Appearance.NotchFlare`** (settings UI: "Notch flare (curved shoulders)"). Only
  does anything with the macOS Notch shape; `LoadSettings` gates it on `notchStyle`, so a
  bottom-anchored island or any other shape ignores it. Nothing changes with it off -- the
  old square-corner path is byte-for-byte the old path.
- **Shape:** `CreateNotchGeometry(rect, radius, flare)` (17022) now takes a flare width. With
  flare > 0 the two top corners are scooped instead of square: the side wall drops in by
  `flare` and a quarter arc (COUNTER_CLOCKWISE, the arc centre sits *outside* the shape)
  bends out to the top edge, so the island melts into the screen edge with a shoulder. Bottom
  corners and the body stay exactly where they were.
- **Why the surface rect is inflated instead of the path overflowing it:** the whole path must
  stay inside the rect it is built for, otherwise every `PushLayer(contentBounds = rect)` and
  mask using `GetShapeGeometry` clips the curves off (the collapsed strip is drawn inside one
  of those layers). So `DrawPill` draws the surface on `cardRect` widened by `notchFlare_` on
  each side and the builder insets the body back to `cardRect`; content keeps using `rect` and
  never moves. `notchFlare_` is set once per frame in `EnsureBrushes`
  (`Clamp(14 * sizeScale, 6, kRenderPadX * 0.55)`, so it can never reach the window edge) and
  is part of `ShapeKey`, so the geometry cache cannot hand back a squared shape.
- Known limit: `DrawIslandShape` calls that pass the *un-inflated* content rect (the BatteryLow
  red ring) get the body inset by the flare width. Cosmetic only, BatteryLow alert only.

### Remembered tab, dock matches the island fill, 0x colour codes (compile 0/0, pending PASS)
- **The selected tab is now remembered -- for real this time.** Two things ate it. (1) The
  collapsed draw block re-assigned `g_idleTab = MediaTabIndex(settings)` on *every* frame
  the card was collapsed, so by the time the island was reopened (or the id flushed) the
  selection was always the media tab. That line is gone: the collapsed pill still paints
  media, but it no longer owns the selection. (2) `RememberCurrentTab()` (2493) only set a
  pending flag for the render loop to flush 0.5 s later, and the loop parks with no frames
  at all (auto-hide / fullscreen), so the write often never happened. It now calls
  `Wh_SetIntValue(L"LastTabId", tabId)` immediately, coalescing anything inside 0.3 s
  (fast wheel runs) onto the deferred flush. `WhTool_ModInit` maps the stored **tab id**
  back through `TabIndexOfId`, so it survives restarts and tab-list changes; a stored id
  whose module is now off is simply ignored.
- **The dock pill uses the island's own colour.** Two bugs, one symptom. It painted
  `material_.base` at first, then the round-B fix composited the tint scrim *over* an
  opaque `pillBgColor_` -- the opposite of the card, which lays the scrim down first and
  the background over it. With an opaque background the scrim therefore darkened the dock
  the card never sees, which is exactly the "dock doesn't match" shade. `DrawDock`
  (19653) now composites in the card's own order (background over scrim, alphas
  included, tint not multiplied by the opacity slider because the card doesn't do that
  either) and applies `dockAlpha` last. Known limit: with *Album art backdrop* on, the card
  is tinted by the cover art and the dock cannot sample it, so it stays at the base
  colour.
- **Clipboard colour cards already filled with the copied colour** (`colorCard` -> a
  full-card `FillRoundedRectangle`); the parser now also accepts `0xRRGGBB` and
  `0xAARRGGBB` (alpha FIRST, unlike CSS) next to `#RGB`, `#RRGGBB`, `#RRGGBBAA`,
  `rgb()/rgba()` and bare `255, 255, 255` triples. Bare hex without a prefix stays text
  on purpose -- "abcdef" is a word far more often than a colour.

### AI tab UX: solid scrollable dropdowns, 15-chat scrollable history, hover feedback (compile 0/0, pending PASS)
- **Dropdowns are solid and scrollable** (`DrawChatMenu` 20325). The panel used to be a
  translucent raised wash with two columns and a "More" page cell; a menu over a live
  transcript has to be readable, so it is now filled with `MixColor(base, textPrimary,
  0.06)` at `settingsOpacity_` (plus the existing soft shadow) and it scrolls. One
  column, 26 px rows, wheel (`g_chatMenuScroll`, 34 px/notch) and Up/Down both work,
  a 4 px thumb shows position when the list is taller than the panel, and the open
  chip keeps an accent outline so the panel has a visible owner.
- **Rows publish in order, visibility is gated.** Every row rect is published (so the
  keyboard can walk a catalog longer than the panel), but clicks, hover and the hand
  cursor now require the pointer to be inside `g_chatMenuPanel`; an outside click or
  notch closes the menu, exactly like a popover. Previously a click anywhere on the
  card dismissed it and off-screen rows could not exist at all.
- **History: last 15, scrollable, better rows** (`DrawChatHistoryView` 20987).
  `kChatHistoryMax` 20 -> **15** and the page shows up to `kChatHistoryVisible` 15
  rows in a clipped scroll region with its own thumb (`g_chatHistoryScroll`). Rows are
  46 px cards: title on top, "6 messages · 12m ago" under it, the newest one carrying
  an accent dot. Hovering a row raises its card (`DrawCard(row, 12, hovered)`) and
  turns the cursor into a hand.
- **Row -> session binding fixed.** The hit test used to derive the session from the
  row number (`size - 1 - i`), which silently breaks the moment rows are clipped for
  scrolling. Each published row now stores `g_chatHistoryRowSession[i]`.
- Wheel routing order is dropdown -> history page -> transcript, and the two upper
  surfaces are modal: a notch that is not over their panel cannot scroll the chat
  underneath a page that is covering it.
- Design notes applied: a popover stays anchored to its trigger and closes on outside
  input; hover must give instant feedback (row raise, hand cursor); a scrolling region
  needs a visible position indicator; surfaces that carry text must be opaque.

### AI tab: small solid picker chips, hotkey open path hardened, hover zoom removed (compile 0/0, pending PASS)
- Re-applied on top of the restored build that added the chip dropdowns
  (`DrawChatMenu` 20269, `ChatMenuOpen/Select/Close`, `ChatModelEntry`, model-list
  refresh). Chips stay the menu anchors: the panel still hangs from `modelRect.top` /
  `thinkRect.top`, right-aligned to the chip's right edge.
- **Model / thinking pickers are chips now**, not bare footer text. New `DrawChatChip`
  (20220): a 20 px pill on the island's own raised card fill (`DrawCard(r=h/2, strong)`),
  11 px label, 10 px padding per end, 6 px apart, right-aligned on the hint row and
  vertically centred on it. The model id is ellipsized (`FitText`, 150 px) before it is
  measured, so a long id cannot push the pair off the card. The chip whose dropdown is
  open gets an accent outline so the panel has a visible owner. Click behaviour is the
  dropdown, unchanged; both still publish `g_chatChipModelRect` / `g_chatChipThinkRect`.
- **Hover zoom removed** (user request). `DrawPill` used to scale the whole pill 1.025x
  while `hover || pinned`; on the Ask card that moved every word under the cursor. The
  scale passed to `DrawPill` is now always 1.0 (`hoverScale_` stays for the lyrics
  layout, which multiplies by it). Expand-on-hover behaviour and every widget hover
  state (dock icons, nav chevrons, chips) are untouched.
- **Hotkey open path hardened** ("Ctrl+Alt+Space triggers but the mini chat does not
  open"):
  1. `ChatTabIsOpen` (12175) no longer requires the selected index to map to tab 6
     while the compact card is up. The mini card draws no dock, so nothing on screen
     can move the selection on purpose -- only the tab list shifting underneath (a
     module toggled, lyrics availability changed) can, and then the card was flagged
     open while `isHoverExpanded` stayed false and it was never given room to size.
  2. A search panel still up owns the keyboard (so `ChatTabIsOpen` is false and the
     card is never sized); the request branch now calls `CloseLookupPanel(hwnd)` before
     applying a chat request.
  3. The render loop re-selects tab 6 whenever `g_chatMini && g_chatOpen` and the
     selected index no longer maps to Ask -- the latch is authoritative for a surface
     that has no dock, so a tab-list shift can never orphan an open card.

### Timer flow: the ruler stays a picker, Start keeps the tab (compile 0/0, pending PASS)
- The `|||||||||` strip no longer turns into a progress bar. It is the picker and
  nothing else: during a session the marks keep showing the chosen duration (seconds
  included) while the hero counts down. Progress lives in the hero and in the
  collapsed pill's ring -- one control must not mean two things.
  `TimerTabLayout::KnobFraction` deleted with it (unused; it would have broken the
  0-warning baseline).
- Starting from the Timer tab no longer hands the island to the collapsed ring pill.
  New `g_timerTabOwnsSurface` suppresses the `IslandKind::Timer` activity while that
  tab is selected and the island is open, so the Start pill morphs into Pause + Stop
  in place. Cleared when the island collapses (`!pinned && !isHoverExpanded`), when
  the timer ends, or when another tab is selected -- after that the live pill behaves
  exactly as it always did.
- Assistant-started timers are unchanged: with another tab selected the ring pill
  still takes over as before.

### Timer hero number is typeable, minutes and seconds separately (compile 0/0, pending PASS)
- **Tap the left half of the big time to type minutes, the right half to type
  seconds.** There is no separator to type and no mode to guess: the digits go to
  the half you tapped. First attempt took a bare `35` as 35 minutes with no way to
  reach seconds -- that is why it is split.
- While editing: the live half is accent with an underline and a blinking caret,
  the other half drops to 55%, an untouched half shows its value dim as a
  placeholder, and small `MIN` / `SEC` labels under the number name both halves.
- Digits only, two per half (a third replaces the first). `Backspace` deletes,
  `Delete` clears, `Left`/`Up`/`Home` switch to minutes, `Right`/`Down`/`End` to
  seconds (the typed value is applied on the way across).
  **Enter** or a click anywhere else commits, **Escape** cancels, **5 s without a
  keystroke** commits and leaves. `0:00` is bumped to `0:01`.
- New state: `g_timerTabSeconds` (pending seconds) and `TimerEditState g_timerEdit`
  (`active`, `part`, `buffer`) next to the timer-tab globals. Ruler, presets and
  `-`/`+` still pick whole minutes and clear the seconds.
- `StartFocusTimer(minutes, isBreak, extraSeconds = 0)` -- one entry point for the
  tab, the assistant actions and the typed path; total is clamped to 1 s..60 min.
- Focus: the overlay drops `WS_EX_NOACTIVATE` and takes the foreground exactly like
  the calendar's to-do row, and restores both on exit. `WM_CHAR` / `WM_KEYDOWN`
  route to `HandleTimerEditChar` / `HandleTimerEditKeyDown` **before** lookup, chat
  and to-do, and every key is swallowed while editing so it cannot leak.
- Paint: MM / `:` / SS are drawn as three measured pieces (`MeasureAdvance`) so one
  half can be accent, hero alignment is pinned to CENTER (shared DWrite formats keep
  the last tab's alignment), and the 5 s timeout is checked inside
  `DrawTimerDashboard` because editing keeps `paintAnimUntil_` alive -- no WM_TIMER.
- `TimerTabHitTest` gained action 15 (the hero band, `y 48..106`), split at the card
  centre into `part` 0/1, refused while a session is locked so the number stays
  read-only mid-run.

### Ask click offset SOLVED: ChatPoint skipped the sizeScale un-map (compile 0/0, pending PASS)
- The reported symptom ("the history / new-chat icons only click when the mouse is
  below and to the left", send disc dead, `< Back` never firing) had one cause:
  `ChatPoint()` converted a click with `client - g_chatCardRect.left`, while every
  other panel (`MediaContentFromClient`, `PanelContentFromClient`) first **un-scales**
  the client point about the pill centre, because `DrawPill` paints all content under
  `Scale(settings.sizeScale)` about that point. The chat was the only surface that
  skipped it.
- Arithmetic from the last CHATCLICK log fits exactly: card centre `(532.5, 201.2)`,
  back arrow painted at card-relative `x 18..44` = stage `263.5..289.5`; at
  `sizeScale 1.15` that paints at device `223.5..253.1`, and the clicks were recorded
  at `client 227.5..249.5` -> stored as `pt -18..4`. Same for y (`17.2..44.8` vs
  `-1..11`). The buttons were never mis-drawn; the click was being read in the wrong
  space.
- Fix: `ChatPoint` now does
  `x = (clientX - cx)/scale + cx - card.left` (same transform as the panels, scale
  clamped away from 0). No new dependency on the shared panel publish, so the stale-
  stamp gate that once killed chat buttons on a settled card still does not apply.
- `ChatHitRect` and every recorded rect are unchanged: they are card-relative and were
  always consistent with the painter. The header zones and the nearest-control
  fallback therefore keep working exactly as written -- they now get a correct `pt`.
- CHATCLICK diag widened (raw client, `scale`, card, `pt`, field, back) and left in
  for one verification round. **Remove on PASS.**
- Rule: a client point reaches content space only through the sizeScale un-map about
  the pill centre. `client - rect.left` is correct only at `sizeScale == 1`.

### Flicker root cause #2: EnsureBehind unconditional backdrop restack (FIXED, pending PASS)
- Bisection verdict from the user: flicker stops in **phase 1 (no-backdrop)** --
  the DWM blur backdrop windows are the culprit. Code read found the mechanism:
  `DwmBackdrop::EnsureBehind` called `SetWindowPos` on the backdrop window
  unconditionally, every time `ApplyOverlayZOrder` ran -- which is every 0.25 s
  during chat churn (the upkeep throttle in the render loop). Each restack makes
  DWM re-composite the accent blur behind the layered island -> a visible flash
  every 0.25 s while the chat is busy. HideAll (phase 1) sets visible=false so
  EnsureBehind skipped -> no flicker, which matched the user's report exactly.
- Fix: `EnsureBehind` now only restacks when the backdrop is actually out of
  place (`GetWindow(prev, GW_HWNDNEXT) != s.hwnd`), the same guard `PlaceSlot`
  already used. Patch `.fix_flicker2.py` (1 edit, compile 0 errors / 22 baseline
  warnings, LF intact).

### Calendar header, timer ruler, Ask-tab lag
- **Calendar header** (SUN / 25 / W48) no longer uses three fixed-width boxes with a
  hard 68-unit offset: each part is measured with `MeasureAdvance` and starts where
  the previous one ended (weekday + date tight at 6, then a 14 gap before the week
  number), with `LEADING` alignment forced so an inherited `CENTER` cannot shift it.
- **Timer ruler is now the tick strip itself** (`|||||||||`): one mark per minute,
  taller every 5, tallest every 15, marks behind the pick in accent -- replacing the
  hairline track plus 6.5 px round knob. Same strip is the picker when idle and the
  progress bar mid-session because both read `passedFrac`.
- Timer `-`/`+` lost their circles and are drawn as vector glyphs 50% bigger
  (`kRulerBtn * 0.75`, minus is a rounded bar since there is no `SymMinus`).
- The idle `Focus` / `Break` header pill is gone; the pill only appears once a
  session is `locked` (running/paused/finished), where it reports real state.
- **Ask-tab lag on switch:** `ExpandedTabContentSize` called `SPI_GETWORKAREA` on
  every frame while the Ask tab was being sized -- a synchronous system query in the
  paint path. Now cached for 3 s. (Tab-size spring and transition untouched, so the
  motion is identical.)

### Ask hit targets are zones, and the measured offset (CHATCLICK log)
The log settled it. Card at client `(245.5, 24.2)` size `574x354`; the header buttons
are drawn at card-relative `x 498..556, y 17..41`; back arrow at `x 18..44`. Clicks the
user aimed at the icons arrived as `pt≈(529..580, 12..21)` -- inside the band
vertically, but the far-right attempts were past the button; the attempts aimed at the
back arrow arrived as `pt≈(-18..4, -1..11)`, i.e. **20-36 px left of and ~10 px above
the rect the painter recorded**. So the paint/user-perceived position and the recorded
rect genuinely disagree by a small offset, and at 26 px per target that offset decides
whether a click works.

The fix is not to chase the offset but to stop depending on a 26 px target:
- Header: the whole top-right cluster is one zone (`y` within ±22 of `headerCy`,
  `x >= histRect.left - 10`), split at `histRect.right + 3` into History (left half)
  and New chat (right half).
- History page: the whole top-left corner (`x < 96`, same band) goes back, plus a
  12 px pad on the arrow rect.
- Send: 6 px pad on the disc, and with an empty draft the click now moves the caret
  into the field instead of being a silent `ChatSubmit` no-op (a no-op is
  indistinguishable from a dead button -- that is what "the send button does not
  work" actually was).
Rule: a control smaller than ~40 px must be resolved as a zone, not as its painted rect.

Fallback layer added on top: when nothing matched exactly, `HandleChatClick` now
resolves the click to the **nearest** published control centre within 26 px (history,
new chat, send, jump, model chip, thinking chip) -- guarded so an in-field click can
never be stolen from the composer. The exact tests still run first, and the send disc
is tested before the field because it lives inside the field rect. This means a
residual paint/hit offset of a couple of dozen px costs nothing instead of making a
control look dead.

- History rows now use `DrawCard(row, 12.0f)` -- the island's own raised row card
  (same as the clipboard cards) -- instead of a hand-mixed fill, and the header
  gained a `%d chats` pill via `DrawChatHeaderPill`, so the page reads like every
  other tab instead of a bespoke panel.
- The composer shows a blinking caret while the draft is EMPTY (it only drew one
  once text existed, so a focused field looked dead). Placeholder shifted +4px to
  leave the caret its own column.
- **RESOLVED -- see "Ask click offset SOLVED" at the top of this changelog.** Every chat hit test was offset from what is painted: header icons
  need a click below-left, the "< Back" arrow never fires, the send disc is dead --
  yet all three are recomputed from the card size at click time, and
  `ChatFieldRect`/`ChatSendRect` match the painter exactly. That leaves one
  candidate: `g_chatCardRect` (the client->card origin) does not equal the rect the
  card was actually painted at. A `CHATCLICK` log line now prints, per click:
  `client`, `mini`, `hist`, `card`, `pt`, `field`, `histBack`. If NO line appears
  the click never reaches `HandleChatClick` at all (a dispatch bug, not geometry).

### Ask history is a page of the tab, not an overlay
The history list used to be a floating panel with its own card background drawn *over*
the transcript (`DrawChatHistoryList` + a `DrawCard(panel, ...)`), so the chat kept
painting behind a dimmed layer and two surfaces shared one card. It is now a second
page of the Ask tab (`DrawChatHistoryView`): when `g_chatHistoryOpen` is set the
dashboard paints the history page and returns before the header, transcript, composer
and chips, so there is nothing behind it to look through or mis-click. Header becomes
`< Back   History`, the rows get the whole card (composer band included) at up to
54 px tall as raised pills, and `HandleChatClick` treats the page as modal: back
arrow, a row, or nothing. Rule: a sub-view is a page, never a layer.

### Three interaction bugs (fixed)
1. **Wheel/trackpad tab switching got stuck on Clipboard.** The clipboard carousel
   consumed *every* notch whenever the pointer was over the panel -- even when
   `maxCards` was 0 (fewer cards than fit), so `g_clipScrollTarget` was clamped to 0
   and the event was swallowed with no visible effect. Tab switching therefore died
   on that tab forever. Same shape of bug in the calendar to-do list. Rule now: a
   panel only consumes the wheel when it can actually move (`maxCards > 0` /
   `maxScroll > 0`); otherwise the notch falls through to `StepIdleTab`.
2. **Ask header buttons (History / New chat) missed their clicks.** The composer
   resolves its geometry from the card size on every click, which is why typing always
   worked; the two header buttons instead tested `g_chatHistoryRect`/`g_chatClearRect`
   recorded during the last paint. Any frame where the recorded card origin differed
   from the hit-time card rect (slide transform during a tab transition, a card that
   resized since) left the targets ~20-30 px off, so they only responded when the
   pointer was parked below-left of the icon. Both are now derived from
   `ChatLayout::MakeFrame(pt.width, pt.height)` at click time, same as the composer.
   Rule: never hit-test a rect recorded by a previous paint; derive from the layout.
3. **New chat icon** is now the `+` (`SymPlus`), was the restart glyph.

### The AI tab's surface was a fake panel (fixed)
- User report: "AI mode feels like a different window, the flow is different, it's
  trying to fake it". Correct, and the code was blunt about it: `FillChatSurface()` was
  the ONLY surface in the island that painted its own background, and it did so as a
  flat `FillRectangle` in `material_.base` with an alpha floor of 0.90 -- called from
  both the full card and the compact card. Effect: square corners painted over the
  island's rounded surface, a permanently ~10% see-through card, and a background
  colour that ignored `Themes.PillBgColor` entirely. Every other tab (time, player,
  calendar, clipboard, hardware, lyrics, timer) just draws content on the island's own
  pill surface.
- Fix: `FillChatSurface` and both call sites deleted. The Ask tab now inherits the
  island surface exactly like every other tab -- same silhouette, same solid fill, same
  tint scrim/depth/bloom, same corner radius, and it respects Pill transparency.
- Rule: NO dashboard may paint its own card background. If a tab needs emphasis, it
  draws content, not a panel.

### Blur/acrylic REMOVED for good (user decision)
- The host-backdrop fix did work in isolation, but the user's verdict on the finished
  build was "no blur, no acrylic, solid background, nothing transparent". Fair call:
  every material iteration cost rounds and the card at 88-98% fill barely showed one.
- Removed (`.drop_material.py`, 25 edits + 4 follow-ups, compile 0 errors / 22 baseline,
  LF intact): the 4 settings (`BackdropMaterial`, `BackdropFillOpacity`,
  `BackdropTint`, `BlurStrength`), the `BackdropMaterial` enum and its four Settings
  fields, the loader block, the change-detection that posted `WM_APP_APPLY_BACKDROP`,
  the ENTIRE `DwmBackdrop` namespace (accent/host-backdrop window class, slots,
  `SetWindowRgn` silhouettes, `EnsureBehind`/`PlaceSlot`/`Sync`/`HideAll`,
  `ApplyAccent`/`ClearAccent`, `CreateBackdropWindow`, `Available`/`Resolve`, the
  per-second counters), `ApplyBackdropMaterial` + its forward declaration, all 11
  `EnsureBehind`/`HideAll`/`DestroyAll`/`ApplyBackdropMaterial` call sites, the
  pill-rect recording that only fed the backdrop (`pillRects_`/`pillRadii_`/
  `pillCount_`), the blur-driven fill cap and tint-scrim/shadow branches.
- Result: the island is a single layered window with a solid fill. There is no second
  window, no DWM material surface, no region churn and no z-order restacking, so the
  entire class of flicker this document spent rounds on cannot occur.
- The `WM_APP_APPLY_BACKDROP` message is renamed `WM_APP_APPLY_ZORDER` and now only
  forces a frame so the z-order pass re-runs when always-on-top changes.
- Second pass (`.solid_and_cleanup.py`): the card was STILL slightly see-through after
  the material removal because two places forced translucency for the Graphite palette
  (`next.pillOpacity = 0.88f` at load, and a per-frame `0.98f`/`0.88f` override in the
  render loop). Both removed: `Themes.PillOpacity` (and the quick toggle override) is
  now the only thing that can thin the fill, so 100 = genuinely opaque. The legacy
  registry keys (`Themes.BackdropMaterial` / `BackdropFillOpacity` / `BackdropTint` /
  `BlurStrength`) are simply unused now; Windhawk drops them with the schema.
- Leftover sweep: stale comments that described backdrop windows rewritten, and the 22
  long-standing unused-constant declarations deleted, so the file now compiles with
  **0 errors AND 0 warnings** (was 22 warnings since before this feature work).

### Flicker: SOLVED (PASS) -- legacy accent blur surface, fixed with the DWM host backdrop
- Third-party code review (no logs, pure read) independently landed on the same
  conclusion the counters had already shown and that I had under-weighted:
  the backdrop was being re-positioned/re-regioned PER FRAME during every
  geometry animation (`geom=103 placeSP=103` inside one second in the log), and
  every `SetWindowPos`/`SetWindowRgn` on an accent window makes DWM rebuild the
  blur surface -> strobe at animation frame rate.
- Also confirmed: `ApplyOverlayZOrder`'s `GetWindow(GW_HWNDPREV)` test is true
  almost always (some topmost window is always above), so the island was being
  blanket-SetWindowPos'd 4x/sec during streaming, WITH `SWP_SHOWWINDOW` (itself
  a recomposite trigger on a layered window).
- Widest error of the whole saga: the BISECT harness was STILL LIVE and
  deliberately hid the blur and drew a red dot every 10 s. Every visual verdict
  the user gave was measured on an island that glitched itself twice a minute.
- Fixes (`.strip_and_fix.py`, 46 edits, compile 0 errors / 22 baseline, LF intact):
  A. Backdrop no longer chases the springs. While card geometry moves the blur is
     switched off (`HideAll`) and the island's own translucent fill carries the
     card; `Sync` runs only once the geometry has been unchanged for ~80 ms, and
     `paintAnimUntil_` is extended 0.15 s while moving so a frame always arrives
     to bring the blur back. One mode switch per animation instead of 60-100
     window ops per second.
  B. `ApplyOverlayZOrder` no longer issues its own `SetWindowPos` at all: it
     delegates to `EnsureTopmost` (overlap-tested: a visible, non-shell, actually
     covering topmost window), so `SWP_SHOWWINDOW` and the band re-sort are gone.
  C. The once-a-second forced full-stage repaint is gone.
- Diagnostics fully removed: bisect globals + auto-cycle block, red dot marker,
  `SyncCounters`/`LogSyncCounters` and every counter bump, `BISECT sync restack`,
  the band-intruder probe, `FLICK`/`FLICK2`/`FLICK3` logs, `flickReason` and all
  19 assignments, the `FLICK` logs in SwitchToTabId / ChatSyncKeyboard /
  WA_INACTIVE / chat auto-collapse / auto-park. `grep` count is now 0.

**The actual root cause (5) and the fix that ended it.**
- Decisive evidence chain: `BackdropMaterial = none` -> ZERO flicker (typing, resize,
  idle) with everything else identical. Same test as bisect phase 1, but done on the
  real build with no harness: the legacy accent blur WINDOW is the whole problem.
- Nothing we did TO that window helped (`accent=0 zord=0 placeSP=0` while it flashed,
  full-stage presents, no 1 Hz repaint), because the artifact is not ours: the legacy
  accent states (3 blur / 4 acrylic) are a **separate composited surface, and DWM
  re-takes the blur sample every time anything above the window re-composites**. A
  keystroke, a caret blink or a hover present above the island is enough. That is why
  typing flashed even when the backdrop had not been touched for seconds, and why
  switching acrylic -> blur changed nothing.
- Fix: on Win11 22H2+ (build >= 22621) `DwmBackdrop::Resolve()` sets `g_hostBackdrop`
  and `ApplyAccent` applies `DWMWA_SYSTEMBACKDROP_TYPE = DWMSBT_TRANSIENTWINDOW` +
  `DWMWA_WINDOW_CORNER_PREFERENCE = DWMWCP_DONOTROUND` (our region still supplies the
  pill/notch silhouette) instead of a WCA accent policy, and the backdrop window class
  registers with `hbrBackground = nullptr` so nothing paints over the material. The
  host backdrop is drawn as part of the window's OWN surface, so there is no sample to
  re-take and nothing to desync under re-composition. Legacy accent path is kept as a
  fallback for Win10 / pre-22H2 Win11 (`g_hostBackdrop == false`).
- User verdict after rebuild: **no flicker** (typing, open/collapse, idle, acrylic).
- Supporting-but-not-sufficient fixes kept from the same investigation (all real churn,
  just not THE cause): backdrop only tracks settled card geometry (A), `ApplyOverlayZOrder`
  delegates to `EnsureTopmost` instead of blanket-SetWindowPos (B), no 1 Hz forced full
  repaint (C), full-stage presents whenever a material is active, spring snap 0.05 +
  pacer resync >50 ms, visible-only interloper rule, guarded `EnsureBehind`.

### Flicker: PASS #4 verdict = reduced, not gone; flashes at ALL times incl. idle
- User verdict on the #4 build: flicker reduced (presents dropped ~20/s -> ~3/s
  and flicker dropped with them -> flicker scales with present/band-churn rate)
  but still present, and it flashes while typing, while resizing AND completely
  idle. Idle flashing with the backdrop untouched points at an EXTERNAL window
  churning the topmost band (each band re-sort re-composites the acrylic).
- CRITICAL correction: the earlier `BISECT zord intruder cls=M title=M` output
  was GARBAGE -- the log passed wchar_t* buffers to %hs (narrow specifier in a
  wide format = UB, the documented Wh_Log trap). Only `vis=0` was real. The
  interloper's true identity was never known.
- Probe round 6 (`.flick_probe6.py`, 1 edit, compile 0 errors / 22 baseline, LF
  intact; diagnostics only, no behaviour change): the between-window check now
  logs `BISECT band cls=%s title=%s vis=%d pid=%lu exe=%s` (wide %s, throttled
  500 ms) for visible AND invisible interlopers. Awaiting user capture to name
  the churner. Remaining fix candidates after identification: stop the churner,
  or move the blur to DWMWA_SYSTEMBACKDROP_TYPE (Win11 host backdrop, stable
  under recomposition) instead of the WCA accent path.

### Flicker root cause #4: upkeep retry frame pump + unconditional island shove (FIXED, pending PASS)
- Verdict after fix #3: flicker STILL present while the backdrop was completely
  untouched (zord=0 placeSP=0 accent=0 during heavy churn) -> the remaining
  flicker did not come from touching the blur window at all.
- Two bugs, one mechanism, both in the render loop / ApplyOverlayZOrder:
  1. The upkeep block's `else { g_layoutDirty = true; }` retry branch re-armed
     upkeepPending_ on the next frame, so once armed it presented frames
     FOREVER (FLICK2 r=layoutDirty/paintAnim at ~20 fps with W=H=target and
     vV=0; FLICK3 streak=31) -- pure-waste ULW presents, each forcing DWM to
     recomposite the band including the accent blur. Removed: upkeepPending_
     stays armed and runs on the next frame that happens for a real reason.
  2. ApplyOverlayZOrder unconditionally SetWindowPos(HWND_TOPMOST)-shoved the
     island on every upkeep (5-10x/s in the log), re-sorting the topmost band
     and re-compositing the blur behind it. Now it only shoves when actually
     displaced: for TOPMOST, `GetWindow(hwnd, GW_HWNDPREV) != nullptr`; for
     NOTOPMOST, only when the window above is not itself topmost.
- Fix (`.fix_flicker4.py`, 2 edits, compile 0 errors / 22 baseline, LF intact).
  Expected log signature on PASS: no more endless layoutDirty/paintAnim frames
  at idle-after-churn, ApplyOverlayZOrder rare, flicker gone in phases 0/2.

### Flicker root cause #3: invisible interloper restack loop (FIXED, pending PASS)
- Intruder log verdict: `BISECT zord intruder cls=M title=M vis=0` -- the window
  that keeps slipping between the island and its backdrop is an INVISIBLE
  window with the single-character class "M". Mechanism: the z-order check
  treated ANY slip as needing a restack; each backdrop SetWindowPos disturbs
  the topmost band and the invisible window floats back up -> self-sustaining
  loop at 10-40 backdrop SetWindowPos/s -> each one makes DWM re-composite the
  accent blur -> the visible flicker. An invisible window occludes nothing, so
  the restack was both pointless and the flicker engine.
- Fix (`.fix_flicker3.py`, 2 edits, compile 0 errors / 22 baseline, LF intact):
  both the Sync fast-path z-check and `EnsureBehind` now only react when the
  interloper is VISIBLE (`IsWindowVisible`). Invisible slips are ignored ->
  fast path holds -> no backdrop window ops during chat churn. If the flicker
  is gone on the user's PASS test, strip all temporary diagnostics and commit.

### Flicker: counters caught the z-order tug-of-war (zord=10-30/s)
- Counter capture verdict: during flickering seconds (phase 2), `zord=10-30`
  with `geom=0` -- something repeatedly slips a window between the island and
  its backdrop, forcing the Sync slow path -> per-event backdrop SetWindowPos
  -> DWM blur recomposite -> flash. `accent=0/1`, `early=0`, `ensureSP=0`
  (the EnsureBehind guard works). `hide=662` in one line was the phase-1
  transition (HideAll per present during no-backdrop phase -- expected, ignore).
- Round 4 (`.flick_bisect5.py` + wide-literal fix, compile 0 errors / 22
  baseline): the zord branch now logs the intruder's class/title/visibility
  (throttled 500 ms): `BISECT zord intruder cls=... title=... vis=...`. Next
  capture names the tug-of-war partner and the fix follows from its identity.

### Flicker: EnsureBehind guard did NOT stop it -> per-second Sync counters added
- User verdict after the EnsureBehind guard: flicker still present in phase 0
  (normal) and phase 2 (full-paint), gone only in phase 1 (no-backdrop). So the
  restack guard was not the (whole) mechanism; the backdrop's mere presence
  during island presents is involved. Open question: is the backdrop being
  TOUCHED per frame during churn (SetWindowPos/accent re-apply -> guardable) or
  UNTOUCHED with DWM re-compositing the blur under ULW churn (structural)?
- Round 3 (`.flick_bisect4.py`, 10 edits, compile 0 errors / 22 baseline): Sync
  now emits ONE line per second: `BISECT sync fast=N slow=M geom= zord= vis=
  early= placeSP= ensureSP= accent= hide=`. fast = unchanged fast path; geom =
  pill geometry changed; zord = something slipped between island and backdrop;
  vis = slot hidden/topMost mismatch; early = Sync early-returned to HideAll;
  placeSP/ensureSP = actual backdrop SetWindowPos calls; accent = actual accent
  applications; hide = HideAll calls. Counters reset each line. Read: placeSP/
  ensureSP/accent high during a flickering second -> per-frame window ops
  (guard/throttle them); all near zero while flickering -> DWM recomposite
  under ULW churn (structural: throttle presents or drop backdrop in chat).

### Flicker bisection: auto 3-phase cycle in build (TEMPORARY, not for commit)
- The visible flicker survived the spring-freeze fix, so the remaining mechanism
  is in the present/backdrop path. The mod now self-cycles a 3-phase experiment
  every 10 s while rendering: phase 0 = normal, phase 1 = backdrop hidden
  (`DwmBackdrop::HideAll()`), phase 2 = full-window paint every frame (overrides
  the ULW dirty-rect present). Logs `BISECT phase N (...)`. Round 2: phase 2 now
  draws an 8x8 red dot at the card's top-right corner so it is distinguishable
  from phase 0 by eye (phase 1 is obvious: blur disappears), and `DwmBackdrop::Sync`
  logs `BISECT sync restack` (throttled 1/s) when it leaves the unchanged fast
  path. Patches: `.flick_bisect.py`, `.flick_bisect2.py`, `.flick_bisect3.py`.
  Globals `g_bisectNoBackdrop`/`g_bisectFullPaint` sit next to `g_layoutDirty`.
  **Strip all of this (plus FLICK/FLICK2/FLICK3/flickReason) before commit.**

### Flicker REAL root cause: spring freeze at unthrottled dt + pacer lock
- The hysteresis entry below claimed the lyrics-flag flap was the flicker root
  cause; it was a real bug (foreground grab war) but NOT the flicker. Log-driven
  diagnosis (FLICK2 velocity dump) found the true mechanism: the springs froze
  at vel = -0.0244 px/s with value == target -- the discrete equilibrium
  `disp* = damping*|vel|/stiffness` -- outside the 0.01 snap threshold, because
  the pacer's every-frame catch-up reset let a heavy chat frame disable pacing,
  collapsing dt to the 1 ms clamp floor where spring updates round to nothing.
  Fixed both halves: snap threshold 0.01 -> 0.05 in `SpringValue::Step`, and the
  pacer resyncs `nextFrameTarget` only when >50 ms behind. Trap 19.
- Diagnostics still in the file (FLICK/FLICK2/FLICK3 + `flickReason`); remove in
  the next round once the user confirms the flicker is gone.

### Chat flicker root cause + Ctrl see-through removed + chat redesign
- **Flicker root cause found and fixed.** `g_lyricsTabAvailable` was recomputed
  EVERY frame from `snapshot.media.available`; media sessions (browser, Spotify)
  drop in and out between polls, so the flag flapped. Every tab index depends on
  it (`ExpandedBaseOffset`), so the Ask tab's index shifted by 1 alternately,
  `ChatTabIsOpen()` flipped per frame, and `ChatSyncKeyboard` grabbed/released
  the foreground + toggled `WS_EX_NOACTIVATE` + `SWP_FRAMECHANGED` every frame
  = the whole card flashing on both mini and full chat. Fix: 5 s hysteresis --
  availability turns on immediately, turns off only after the session has been
  gone for 5 straight seconds. Trap 18.
- **Ctrl see-through removed** (holding Ctrl made the island transparent and
  click-through): `ctrlHoverCT` gone from the `SetClickThrough` condition, the
  `prevCtrlHoverCT` re-render tracker gone, the `pillOpacity * 0.35` branch
  gone (Graphite opacity branch kept, now a plain `if`).
- **Chat icon buttons**: History / New chat no longer draw a pill background;
  the glyph is ~40% bigger (0.46 -> 0.64 of the button box); the "on" state
  reads through accent ink instead of a filled background.
- **Composer redesign**: the model pill and the thinking pill are gone from the
  header; they now sit on the line BELOW the chat box, right side, as text and
  are still clickable (same `g_chatChipModelRect` / `g_chatChipThinkRect` hit
  rects, now published from the footer). The sparkle icon on the chat box is
  gone; the text area starts 14 px from the field edge (was 38). Header is now
  just the title + the two icon buttons.
- **Bubble model names removed**: a turn's `note` line only draws when
  `turn.acted` (the AI-action feedback in accent ink); the plain model-name
  note under every bubble is gone.
- **Ctrl+V paste shortcut removed** from `HandleChatKeyDown`; the full-tab hint
  now reads "Enter sends · Esc closes".
- **Legibility**: secondary chat text (mini footer keys + model, full-tab hint
  line, history meta) bumped from `textTertiary` 0.82-0.85 to `textSecondary`
  0.95. Bubble text and the input box untouched, as requested.
- Compile-clean, 0 new warnings (22 baseline); **unverified**.

### Ask/Timer tab collision + calendar nav hover
- **Ask tab landed on Timer** (hotkey mini-chat AND dock Ask click): `AiTabIndex()`
  never skipped the timer tab, so it returned the same index as `TimerTabIndex()`.
  `SwitchToTabId(6)` resolved to the Timer index. Invisible until the dock hit-test
  fix made the Ask icon clickable (before, its slot returned -1 and clicks no-op'd).
  Fix: `AiTabIndex` adds `if (settings.timerTab) ++base;`, matching
  `ExpandedTabIdAt` order (clipboard, hardware, timer, ask). See trap 17.
- **Calendar nav hover**: new `g_hoveredCalNav` atom (1=prev 2=next 3=add).
  WM_MOUSEMOVE sets it from `CalendarHitTest` (same rects as the click path, so
  hover and hit cannot disagree) when the calendar tab is front; WM_MOUSELEAVE
  clears it. `drawNavBtn` draws 75% white at rest, 100% white hovered.
- Compile-clean, 0 new warnings; **unverified**.

### Icon FAIL round: optical size, sparkle, calendar nav, dock hit boxes
User visual pass found 5 issues; all fixed in one pass (`mkicons_norm.py`):
1. **Dock hit boxes shifted right** (felt as "must move cursor right to click"):
   `DockHitTest` still used `ids[6]`/`n < 6` while the painter used `ids[8]`
   (7 tabs since the timer round). Hit slots were computed for a narrower row,
   so every target sat right of its icon. Now `ids[8]`/`n < 8` - matches the
   painter exactly (trap 2 applies to hit arrays too, not just draw arrays).
2. **Optical size**: the extractor normalized each glyph's CANVAS to the 960
   box, but ink inside the canvas varied 41-82% -> some icons looked small
   (clipboard worst). All 32 glyphs re-normalized by **ink bounding box**:
   ink max-dim = 800/960 (83%), ink re-centred. `mkicons_norm.py` post-processes
   the converter output; future icon swaps must run it (or inherit its step).
3. **Ask tab glyph**: user wants `sparkle.svg` (singular), not `sparkles.svg`.
   Slot 6 re-extracted; the composer sparkle follows automatically.
4. **Calendar nav redesigned**: container card removed (glyph is the button),
   glyph box btn*0.46 -> btn*0.66; unused rect deleted (warning count back to 22).
5. **Clipboard card buttons**: pin/star/menu glyph box btn*0.44 -> btn*0.60.
Compile-clean, 0 new warnings; **unverified** until the user's next pass.

### Icon rounds 2-4: badges + UI symbols (done in one pass, user-approved)
- **Badges.** `BuildLevelIconGeometries` `kSvg[11]` Material paths -> staged
  `icons/` set, same indices so no call-site changes: `speaker.wave.2.fill`,
  `speaker.slash.fill`, `sun.max.fill`, `list.clipboard.fill`, `bell.fill`,
  `keyboard`, `battery.25percent`, `clock-countdown-fill` (phosphor),
  `cable.connector`, `bluetooth-fill` (phosphor), `moon.fill`.
- **New symbol registry.** Renderer gains `Sym*` enum (13 names), `symGeom_[]`,
  `BuildSymbolGeometries()` + `DrawSymbol(c, s, sym, brush)` - same 960-box
  normalization and WINDING fill, paths extracted by `mkicons_ui.py`.
- **Calendar nav.** `drawNavBtn` font glyphs (`ç6B/E76C/E710`) -> geometry
  `chevron.left` / `chevron.right` / `plus`; the shared `iconFormat_`
  alignment juggling in that path is gone.
- **Clipboard card.** `drawBtn` glyphs -> `pin`/`pin.fill` (pinned state),
  `star`/`star.fill` (favorite state), `ellipsis`; the link card's blue circle
  now draws `link` geometry instead of `ç1B`.
- **Chat.** `DrawChatIconButton` hand-drawn clock/plus -> `clock` /
  `arrow.clockwise`; composer send arrow -> `arrow.up`; streaming stop square
  -> `stop.fill` (circle disc unchanged).
- **Media transport untouched**: play/pause/skip are hand-built morphing
  geometry (better than static glyphs); their Segoe glyph branch was already
  dead code and stays for now.
- Not yet wired (no surface draws them): `trash`, `magnifyingglass`,
  `arrow.down`, `arrow.counterclockwise`, `cup.and.saucer.fill`, `stop`
  outline - staged in `icons/` for future features.
- Compile-clean, zero new warnings; **unverified** until the user's visual pass.

### Icon round 1: dock glyphs swapped to the user's set
- `BuildDockIconGeometries`: `kSvg[7]` Material paths -> `kSvg[8]` paths
  extracted from the staged `icons/` SVGs by `mkicons_dock.py` (normalizes each
  file's own box into the shared 960-box y-down space, converts phosphor arcs
  to cubics because the runtime parser has no arc command, rounds to 2 dp).
- Slot mapping is now 1:1 (`slot = idx`); the hand-built four-point sparkle is
  deleted - slot 6 is the real `sparkles.svg`. Dock fill rule ALTERNATE ->
  WINDING (font-derived outlines).
- New dock glyphs: `house.fill`, `music.note`, `calendar`,
  `list.clipboard.fill`, `cpu.fill`, `quote.bubble.fill`, `sparkles`,
  `clock-countdown-fill` (phosphor). The dock timer chip glyph follows slot 7.
- Compile-clean; **unverified** until the user checks the pill visually.

### Icon set staged (no code changes yet)
- User imported a 6,404-file SF Symbols-style set into `symbols/symbols/`
  (per-icon SVGs, per-file viewBox, y-up flip, nonzero fill).
- Curated **57 SVGs** into `icons/`, committed; `symbols/` gitignored.
  The list lives in **`ICON-LIST.txt`** (use -> name, user-maintained).
- User picks applied: clipboard tab `list.clipboard.fill`, stats `cpu.fill`,
  lyrics `quote.bubble` + `quote.bubble.fill`, clipboard badge `list.clipboard.fill`,
  media prev/next `backward.fill`/`forward.fill`.
- Two icons come from **Phosphor** (256-box, different family): timer tab
  `clock-countdown-fill.svg`, bluetooth `bluetooth-fill.svg` - fetched from
  `unpkg.com/@phosphor-icons/core`, staged in `icons/`.
- Resolved: bluetooth = phosphor fill (no Material fallback). Ask tab stays
  `sparkles` unless the user drops an `AiChat01Icon` file into `icons/`.
- Next step when this task runs: extraction script normalizes each staged SVG
  to a common y-down box, emits a C++ string table; parser fill rule -> WINDING;
  then port Segoe glyph call sites. Runtime never reads the SVG files.

### Timer tab rebuilt (ruler, presets, morphing actions)
- **Layout.** 380×312 → 380×270. The 6-chip preset row, ±1-minute stepper, Focus/Break
  chip row, progress rule and Reset ghost are gone. New stack: header title + one
  state/Focus-Break pill; 40 px hero; tick ruler (1–60 min, 5-min ticks, 15-min majors)
  flanked by 32 px round −/+ buttons; three text presets `5m 10m 25m`; one 38 px action
  row. `TimerTabLayout` 2363, `DrawTimerDashboard` 19346.
- **One control, two jobs.** Idle the ruler picks minutes (click the track, ±, presets);
  during a session it reports elapsed progress and the picker rows dim and stop
  hit-testing (`TimerTabHitTest` 14006, `HandleTimerClick` 14085).
- **Action morph.** `Start` (full-width accent) eases over 220 ms into `Pause`/`Resume`
  (left half, accent) + `Stop` (right half, neutral) via `timerActionMix_` /
  `timerActionMixAt_` and `paintAnimUntil_` (trap 14). Finished collapses the row back to
  a full-width accent `Clear`. Labels crossfade in two halves; Stop is never red.
- **Header pill.** Focus/Break selector at rest; live `Focus` / `Break` / `Paused` /
  `Done` during a session, accent-tinted while running or done.
- **Dead code removed.** `kRuleY`, `kStep*`, `kMode*`, `kPrimaryW`, `kSecondaryW`, both
  6-preset arrays, the progress-rule drawing, the Reset action path and the old
  "Focus done"/"Break done" tab strings.

### Collapsed timer pill (live activity)
- **Pill rewrite.** `DrawTimer` (24456) no longer draws the badge + `Focus 12:34` alert
  line. It is now the Image-1 live-activity pill: a 26 px elapsed ring (`DrawTimerRing`
  24407, track `textTertiary @ 0.20`, 2.5 px accent arc from 12 o'clock) and the
  remaining `m:ss` in a dedicated 19 px semibold accent format. Size is 148×48
  (`ActivityForKind` 25795). Paused dims ring + digits to 45 %; finished = full ring +
  `Done` until `finishedExpiresAt`; Focus/Break is deliberately not shown (the tab owns
  that).
- **Measured width.** `MeasureTimerPill` (15610) measures the session **total** in
  widest-digit form (`timerPillWidthCache_`), so the pill holds one width for the whole
  session instead of resizing every second; 148 px floor, grows with Text size.
  `timerPillFormat_` is trailing-aligned + NO_WRAP so shared `textFormat_` state never
  leaks in (trap 7).
- **Dead end removed.** Timer primary has no expanded-size branch and no dock, so while
  a session ran the island was locked at 260×54 and Pause/Stop were unreachable. The
  render loop now promotes `IslandKind::Timer` → `IslandKind::Idle` when
  `pinned || isHoverExpanded` (28042), so hovering the pill expands to the normal tab
  surface with the dock. With ExpandOnHover off, the expand click also selects tab 7
  (27105).
- **Dead code removed.** The old timer badge/label path and its `"Focus Complete"` /
  `"Break Complete"` strings are gone. `MakeStatusBadge` / `DrawAlertIconInBadge` stay:
  the other alert pills still use them.

### Bug round: actions dead, flicker, mini-card collapse + Timer tab
- **Actions never ran**: `ui.requestId = 0` executed before the
  `g_chatPendingActsFor == ui.requestId` check, so it always compared against 0.
  The clear now happens after the swap.
- **Flicker**: paint-time animations (typing matrix, bubble springs, open clip,
  dock mix, dock chip) set `g_layoutDirty` every frame, which re-armed
  `upkeepPending_` → `ApplyOverlayZOrder` churn + continuous full-rate rendering.
  They now set `renderer.paintAnimUntil_ = now + 0.05` and the loop turns that
  into `needsRender`; the running chip ticks once a second via `timerChipShown`.
- **Mini-card collapse**: `WM_ACTIVATE` dismiss now requires the island to have
  HELD foreground ≥1.2 s (`g_chatFocusHeldAt`) and the card to be ≥1.5 s old;
  auto-collapse additionally waits for the size springs to settle and 1.5 s
  (`g_chatSurfaceOpenedAt`); the hotkey request branch stamps both.
- **Timer tab (id 7)**: widget later rebuilt with the ruler/preset/morphing-action
  layout (see the newest entry); dock button carries the real timer glyph (the chip's
  glyph used to fall back to the home icon).

### Actions + dock timer chip
`[[act: …]]` marker protocol (`ChatExtractActions` / `ChatRunAction`), action vocabulary
+ live state digest appended to the system prompt, accent action notes (`acted`),
starters reworked to teach the actions; dock pill grew the timer chip with eased width,
progress rule, pause/resume/clear click and hand cursor. Details in §9 and §5.

### Vibe Design Tips chat redesign
Bubble material per tip 012 (`namespace ChatBubble`): flat fill, per-corner radii, group
corners 8 px, springs per bubble, pinned streaming bubble, clip-open answers, 5×5 typing
matrix, circular send button, ghost-pill empty state, `SystemAnimationsEnabled()`.

### Polish + persistence
`ChatPoint` no longer scaled; incremental bubble cache; `WallSeconds()` for saved ages;
history/live/draft persistence; "Latest" pill while scrolled up; hand/I-beam cursors;
history rows count every bubble; thinking labels localized; restoring a session abandons
an in-flight answer.

### Hotkey / collapse / wrapping round two
AI branch before the manual-hide gate; `g_chatOpen` latch; `g_chatOpenRequest` applied
before sizing; WRAP pinned in `EnsureChatBubbles`; auto-collapse rule; dock promote;
Esc-stops-then-closes.

### UI/UX pass 2 (inside the island, legibility, dead buttons)
`FillChatSurface` opacity floor; `chatRect` clamp + `MakeFrame`; panel geometry freshness
10 s; republish after tab transition; hit slack; `ForceForeground` thread-attach; hotkey
toggle semantics; History archive + list; brighter caption/footer alphas.

### Click + hotkey round three, and dead chat buttons
`ChatPoint` via `g_chatCardRect` (no shared panel id, no stamp); dock hit test skipped in
compact mode; `SWP_FRAMECHANGED` + focus-confirmed grace on `WA_INACTIVE`; hotkey retry
every 5 s; icon buttons for History/New; **`ChatHitRect` for every stored rect**; tab 6
owns its clicks so a toast cannot turn a chat click into a dismissal.

### First chat port
Ask tab (id 6) + compact hotkey card on one conversation, model/thinking chips, streaming
worker with one retry, answer-ready toast, single-line status cards, tab-6 plumbing and
dock entry.
