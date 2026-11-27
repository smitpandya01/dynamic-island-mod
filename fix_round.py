# Restore the timer rounds lost between 2c0a580 and HEAD, plus the audit fixes.
# One script, atomic: every replacement must match exactly once or it aborts
# without writing anything. Run from the project root:
#   python -I fix_round.py
import io, sys

PATH = "DynamicIsland (1).cpp"
s = io.open(PATH, "r", encoding="utf-8", newline="").read()
orig_len = len(s)
edits = []


def rep(old, new, label):
    n = s.count(old)
    if n != 1:
        print("FAIL [%s]: anchor matched %d times (expected 1)" % (label, n))
        sys.exit(1)
    edits.append((old, new, label))


# ── P1: StartFocusTimer gains extraSeconds ──────────────────────────────────
rep(
    """void StartFocusTimer(int minutes, bool isBreak) {
    {
        std::lock_guard lock(g_stateMutex);
        g_state.timer.active = true;
        g_state.timer.running = true;
        g_state.timer.isBreak = isBreak;
        g_state.timer.totalSeconds = minutes * 60;
        g_state.timer.endsAt = NowSeconds() + minutes * 60;
        g_state.timer.remainingAtPause = 0.0;
        g_state.timer.justFinished = false;
    }
    TriggerNudge();
}""",
    """void StartFocusTimer(int minutes, bool isBreak, int extraSeconds = 0) {
    // extraSeconds carries the seconds a user typed straight into the Timer tab's
    // hero number (MM:SS); every other caller leaves it at 0.
    const int total = std::max(1, minutes * 60 + extraSeconds);
    {
        std::lock_guard lock(g_stateMutex);
        g_state.timer.active = true;
        g_state.timer.running = true;
        g_state.timer.isBreak = isBreak;
        g_state.timer.totalSeconds = total;
        g_state.timer.endsAt = NowSeconds() + total;
        g_state.timer.remainingAtPause = 0.0;
        g_state.timer.justFinished = false;
    }
    TriggerNudge();
}""",
    "P1 StartFocusTimer extraSeconds",
)

# ── P2: timer tab globals + inline MM:SS editor ─────────────────────────────
rep(
    """int g_timerTabMinutes = 25;
bool g_timerTabBreak = false;

struct TimerHit { int action = 0; int minutes = 0; };""",
    """int g_timerTabMinutes = 25;
int g_timerTabSeconds = 0;   // only non-zero when typed straight into the hero
bool g_timerTabBreak = false;
// Set when a session is started from the Timer tab: that tab keeps the surface
// (Start morphs into Pause/Stop in place) instead of the island swapping itself
// for the collapsed ring pill. Cleared when the island collapses, the timer ends,
// or the user moves to another tab -- from then on the live pill behaves as usual.
bool g_timerTabOwnsSurface = false;

// Inline editor for the hero number. Tapping the minutes half or the seconds
// half of the big time picks which one the digits go to -- there is no separator
// to type, and a MIN / SEC label under the number says what is live. Everything
// else (ruler, presets, -/+) keeps using whole minutes.
struct TimerEditState {
    bool active = false;
    int part = 0;            // 0 = minutes, 1 = seconds
    std::wstring buffer;     // digits typed for that half (empty = unchanged)
    double caretResetAt = 0.0;
    double lastInputAt = 0.0;
    HWND prevForeground = nullptr;
};
TimerEditState g_timerEdit;

void BeginTimerEdit(HWND hwnd, int part) {
    const bool wasActive = g_timerEdit.active;
    g_timerEdit.active = true;
    g_timerEdit.part = part == 1 ? 1 : 0;
    g_timerEdit.buffer.clear();
    g_timerEdit.caretResetAt = NowSeconds();
    g_timerEdit.lastInputAt = g_timerEdit.caretResetAt;
    if (!wasActive) {
        HWND fg = GetForegroundWindow();
        g_timerEdit.prevForeground = (fg && fg != hwnd) ? fg : nullptr;
        const LONG_PTR ex = GetWindowLongPtrW(hwnd, GWL_EXSTYLE);
        if (ex & WS_EX_NOACTIVATE) {
            SetWindowLongPtrW(hwnd, GWL_EXSTYLE, ex & ~static_cast<LONG_PTR>(WS_EX_NOACTIVATE));
        }
        ForceForeground(hwnd);
    }
    g_layoutDirty = true;
}

void EndTimerEdit(HWND hwnd, bool restoreFocus) {
    HWND previous = g_timerEdit.prevForeground;
    const bool hadFocus = GetForegroundWindow() == hwnd;
    g_timerEdit = TimerEditState{};
    const LONG_PTR ex = GetWindowLongPtrW(hwnd, GWL_EXSTYLE);
    SetWindowLongPtrW(hwnd, GWL_EXSTYLE, ex | WS_EX_NOACTIVATE);
    if (restoreFocus && hadFocus && previous && IsWindow(previous) && IsWindowVisible(previous)) {
        SetForegroundWindow(previous);
    }
    g_layoutDirty = true;
}

// Writes the typed digits into the half being edited. An empty buffer leaves the
// pick alone, so a tap-and-do-nothing never changes the timer.
void ApplyTimerBuffer() {
    if (g_timerEdit.buffer.empty()) return;
    int v = 0;
    for (wchar_t c : g_timerEdit.buffer) v = v * 10 + static_cast<int>(c - L'0');
    if (g_timerEdit.part == 1) {
        g_timerTabSeconds = std::min(59, v);
    } else {
        g_timerTabMinutes = std::min(TimerTabLayout::kMaxMinutes, v);
    }
    // 0:00 is not a timer; the shortest pick is one second.
    if (g_timerTabMinutes * 60 + g_timerTabSeconds < 1) g_timerTabSeconds = 1;
    g_timerEdit.buffer.clear();
}

void CommitTimerEdit(HWND hwnd, bool restoreFocus) {
    if (!g_timerEdit.active) return;
    ApplyTimerBuffer();
    EndTimerEdit(hwnd, restoreFocus);
}

bool HandleTimerEditChar(wchar_t ch) {
    if (!g_timerEdit.active) return false;
    // Digits only: which half they land in was decided by the tap.
    if (ch < L'0' || ch > L'9') return true;
    TimerEditState& e = g_timerEdit;
    if (e.buffer.size() >= 2) e.buffer.erase(0, 1);   // a numeric field keeps the last two
    e.buffer.push_back(ch);
    e.caretResetAt = NowSeconds();
    e.lastInputAt = e.caretResetAt;
    g_layoutDirty = true;
    return true;
}

bool HandleTimerEditKeyDown(HWND hwnd, WPARAM vk) {
    if (!g_timerEdit.active) return false;
    TimerEditState& e = g_timerEdit;
    const auto touched = [&]() {
        e.caretResetAt = NowSeconds();
        e.lastInputAt = e.caretResetAt;
        g_layoutDirty = true;
    };
    const auto switchPart = [&](int part) {
        ApplyTimerBuffer();   // keep what was typed in the half being left
        e.part = part;
        touched();
    };
    switch (vk) {
        case VK_RETURN:
            CommitTimerEdit(hwnd, true);
            return true;
        case VK_ESCAPE:
            EndTimerEdit(hwnd, true);   // cancel: the previous pick stands
            return true;
        case VK_BACK:
            if (!e.buffer.empty()) e.buffer.pop_back();
            touched();
            return true;
        case VK_DELETE:
            e.buffer.clear();
            touched();
            return true;
        case VK_LEFT:
        case VK_UP:
        case VK_HOME:
            switchPart(0);
            return true;
        case VK_RIGHT:
        case VK_DOWN:
        case VK_END:
            switchPart(1);
            return true;
        default:
            // The island owns the keyboard while the number is being typed.
            return true;
    }
}

// Called before every left click: an edit ends when the click is not on the hero.
void TimerEditCommitIfOutside(int clientX, int clientY) {
    if (!g_timerEdit.active) return;
    const MediaContentPoint pt = PanelContentFromClient(clientX, clientY, 7);
    const bool onHero = pt.valid && pt.y >= TimerTabLayout::kTimeY &&
                        pt.y <= TimerTabLayout::kTimeY + TimerTabLayout::kTimeH;
    if (!onHero) CommitTimerEdit(g_hwnd, false);
}

struct TimerHit { int action = 0; int minutes = 0; int part = 0; };""",
    "P2 timer globals + edit state",
)

# ── P3: hero band in TimerTabHitTest (action 15) ────────────────────────────
rep(
    """    if (locked) return hit;  // the picker is read-only during a session

    // Round - / + buttons and the ruler between them.""",
    """    if (locked) return hit;  // the picker is read-only during a session

    // The hero number: the left half types minutes, the right half types seconds.
    // No separator to remember, and the label says which half is live.
    if (inBox(0.0f, kTimeY, W, kTimeH)) {
        hit.action = 15;
        hit.part = px >= W * 0.5f ? 1 : 0;
        return hit;
    }

    // Round - / + buttons and the ruler between them.""",
    "P3 hero hit band",
)

# ── P4: HandleTimerClick — seconds resets, case 15, Start with seconds ──────
rep(
    """    switch (hit.action) {
        case 1: case 2: case 3:
            g_timerTabMinutes = kPresets[hit.action - 1];
            break;
        case 7:
            g_timerTabMinutes =
                std::max(TimerTabLayout::kMinMinutes, g_timerTabMinutes - 1);
            break;
        case 8:
            g_timerTabMinutes =
                std::min(TimerTabLayout::kMaxMinutes, g_timerTabMinutes + 1);
            break;
        case 13:
            g_timerTabMinutes =
                std::max(TimerTabLayout::kMinMinutes,
                         std::min(TimerTabLayout::kMaxMinutes, hit.minutes));
            break;
        case 14:
            g_timerTabBreak = !g_timerTabBreak;
            break;""",
    """    switch (hit.action) {
        case 1: case 2: case 3:
            g_timerTabMinutes = kPresets[hit.action - 1];
            g_timerTabSeconds = 0;
            break;
        case 7:
            g_timerTabMinutes =
                std::max(TimerTabLayout::kMinMinutes, g_timerTabMinutes - 1);
            g_timerTabSeconds = 0;
            break;
        case 8:
            g_timerTabMinutes =
                std::min(TimerTabLayout::kMaxMinutes, g_timerTabMinutes + 1);
            g_timerTabSeconds = 0;
            break;
        case 13:
            g_timerTabMinutes =
                std::max(TimerTabLayout::kMinMinutes,
                         std::min(TimerTabLayout::kMaxMinutes, hit.minutes));
            g_timerTabSeconds = 0;
            break;
        case 15:
            BeginTimerEdit(g_hwnd, hit.part);
            return true;
        case 14:
            g_timerTabBreak = !g_timerTabBreak;
            break;""",
    "P4a click presets/hero",
)
rep(
    """            } else if (!timer.active) {
                StartFocusTimer(g_timerTabMinutes, g_timerTabBreak);
            } else {
                ToggleTimerPause();
            }""",
    """            } else if (!timer.active) {
                StartFocusTimer(g_timerTabMinutes, g_timerTabBreak, g_timerTabSeconds);
                // Started from this tab: keep this tab (button morphs to Pause/Stop,
                // hero counts down) instead of handing the island to the ring pill.
                g_timerTabOwnsSurface = true;
            } else {
                ToggleTimerPause();
            }""",
    "P4b Start with seconds + owns surface",
)

# ── P5: edit-aware hero draw (ink-mapped: accent -> timerInk_) ───────────────
rep(
    """        // Hero number: session remaining, or the pending pick while idle.
        wchar_t big[32] = {};
        if (finished) {
            wcscpy_s(big, L"0:00");
        } else if (active) {
            const int rem = static_cast<int>(std::ceil(remaining));
            swprintf_s(big, L"%d:%02d", rem / 60, rem % 60);
        } else {
            swprintf_s(big, L"%d:00", g_timerTabMinutes);
        }
        if (IDWriteTextFormat* tf = hugeTextFormat_.Get()) {
            const float heroAlpha =
                finished ? 1.0f : (running ? 0.98f : (active ? 0.62f : 0.92f));
            target_->DrawTextW(big, static_cast<UINT32>(wcslen(big)), tf,
                               D2D1::RectF(L, T + kTimeY, R, T + kTimeY + kTimeH),
                               AcquireBrush(WithAlpha(finished ? timerInk_
                                                               : material_.textPrimary,
                                                      heroAlpha * settingsOpacity_)),
                               D2D1_DRAW_TEXT_OPTIONS_CLIP);
        }""",
    """        // Five seconds without a keystroke commits the typed number and leaves
        // edit mode. Editing keeps frames coming, so this is checked here rather
        // than from a timer.
        if (g_timerEdit.active &&
            (locked || nowSec - g_timerEdit.lastInputAt > 5.0)) {
            CommitTimerEdit(g_hwnd, true);
        }
        const bool editing = g_timerEdit.active && !locked;

        // The pending pick, split into the two halves the editor understands.
        wchar_t mmBuf[8] = {}, ssBuf[8] = {};
        swprintf_s(mmBuf, L"%d", g_timerTabMinutes);
        swprintf_s(ssBuf, L"%02d", g_timerTabSeconds);
        std::wstring mmText = mmBuf;
        std::wstring ssText = ssBuf;
        bool mmDim = false, ssDim = false;   // empty buffer -> dim placeholder
        if (editing) {
            if (g_timerEdit.part == 0) {
                if (g_timerEdit.buffer.empty()) mmDim = true;
                else mmText = g_timerEdit.buffer;
            } else {
                if (g_timerEdit.buffer.empty()) ssDim = true;
                else ssText = g_timerEdit.buffer;
            }
        }

        const D2D1_RECT_F heroBox = D2D1::RectF(L, T + kTimeY, R, T + kTimeY + kTimeH);
        if (IDWriteTextFormat* tf = hugeTextFormat_.Get()) {
            // The shared DWrite formats keep the alignment of whichever tab
            // painted last, so the hero pins its own.
            tf->SetTextAlignment(DWRITE_TEXT_ALIGNMENT_CENTER);
            if (!editing) {
                // Session remaining, or the pending pick while idle.
                std::wstring hero;
                if (finished) {
                    hero = L"0:00";
                } else if (active) {
                    const int rem = static_cast<int>(std::ceil(remaining));
                    wchar_t buf[32] = {};
                    swprintf_s(buf, L"%d:%02d", rem / 60, rem % 60);
                    hero = buf;
                } else {
                    hero = mmText + L":" + ssText;
                }
                const float heroAlpha =
                    finished ? 1.0f : (running ? 0.98f : (active ? 0.62f : 0.92f));
                target_->DrawTextW(hero.c_str(), static_cast<UINT32>(hero.size()), tf, heroBox,
                                   AcquireBrush(WithAlpha(finished ? timerInk_
                                                                   : material_.textPrimary,
                                                          heroAlpha * settingsOpacity_)),
                                   D2D1_DRAW_TEXT_OPTIONS_CLIP);
            } else {
                // Draw MM / : / SS as three measured pieces so the half being
                // typed can stand out while the other stays readable. The accent
                // is timerInk_ (the timer band's ink round), not currentAccent_.
                const float mmW = MeasureAdvance(mmText, tf);
                const float colW = MeasureAdvance(L":", tf);
                const float ssW = MeasureAdvance(ssText, tf);
                const float totalW = mmW + colW + ssW;
                const float left = (L + R) * 0.5f - totalW * 0.5f;
                const float opacity = settingsOpacity_;
                const auto piece = [&](const std::wstring& s, float x, float w,
                                       ID2D1SolidColorBrush* brush) {
                    target_->DrawTextW(
                        s.c_str(), static_cast<UINT32>(s.size()), tf,
                        D2D1::RectF(x, T + kTimeY, x + w + 2.0f, T + kTimeY + kTimeH), brush,
                        D2D1_DRAW_TEXT_OPTIONS_CLIP);
                };
                const bool editMin = g_timerEdit.part == 0;
                piece(mmText, left, mmW,
                      AcquireBrush(WithAlpha(editMin ? timerInk_ : material_.textPrimary,
                                             (mmDim ? 0.30f : (editMin ? 1.0f : 0.55f)) * opacity)));
                piece(L":", left + mmW, colW,
                      AcquireBrush(WithAlpha(material_.textPrimary, 0.45f * opacity)));
                piece(ssText, left + mmW + colW, ssW,
                      AcquireBrush(WithAlpha(editMin ? material_.textPrimary : timerInk_,
                                             (ssDim ? 0.30f : (editMin ? 0.55f : 1.0f)) * opacity)));

                const float segLeft = editMin ? left : left + mmW + colW;
                const float segW = editMin ? mmW : ssW;
                // Underline marks the live half even when the caret is blinking off.
                target_->FillRoundedRectangle(
                    D2D1::RoundedRect(D2D1::RectF(segLeft, T + kTimeY + kTimeH - 6.0f,
                                                  segLeft + segW, T + kTimeY + kTimeH - 3.0f),
                                      1.5f, 1.5f),
                    AcquireBrush(WithAlpha(timerInk_, 0.55f * opacity)));
                const bool caretOn =
                    std::fmod(std::max(0.0, nowSec - g_timerEdit.caretResetAt), 1.0) < 0.55;
                if (caretOn) {
                    const float caretX = segLeft + segW + 1.0f;
                    target_->DrawLine(
                        D2D1::Point2F(caretX, T + kTimeY + kTimeH * 0.18f),
                        D2D1::Point2F(caretX, T + kTimeY + kTimeH * 0.82f),
                        AcquireBrush(WithAlpha(timerInk_, 0.95f * opacity)), 2.0f);
                }
                // MIN / SEC under each half: the answer to "what am I typing".
                if (IDWriteTextFormat* lf = smallTextFormat_.Get()) {
                    lf->SetTextAlignment(DWRITE_TEXT_ALIGNMENT_CENTER);
                    const float labY = T + kTimeY + kTimeH;
                    const wchar_t* minLabel = L"MIN";
                    const wchar_t* secLabel = L"SEC";
                    target_->DrawTextW(minLabel, 3, lf,
                                       D2D1::RectF(left - 8.0f, labY, left + mmW + 8.0f,
                                                   labY + 11.0f),
                                       AcquireBrush(WithAlpha(
                                           editMin ? timerInk_ : material_.textTertiary,
                                           (editMin ? 0.95f : 0.45f) * opacity)));
                    target_->DrawTextW(secLabel, 3, lf,
                                       D2D1::RectF(left + mmW + colW - 8.0f, labY,
                                                   left + totalW + 8.0f, labY + 11.0f),
                                       AcquireBrush(WithAlpha(
                                           editMin ? material_.textTertiary : timerInk_,
                                           (editMin ? 0.45f : 0.95f) * opacity)));
                }
                paintAnimUntil_ = nowSec + 0.05;   // keep the blink ticking
            }
        }""",
    "P5 edit-aware hero draw",
)

# ── P6: ruler stays the picker (seconds aware) ──────────────────────────────
rep(
    """        // Minute ruler. Idle it is the picker (knob = pending minutes); with a
        // session it becomes the progress bar (knob = elapsed), so one control
        // serves both states without a second bar.
        const float midY = T + kRulerY + kRulerBtn * 0.5f;
        const float trackL = L + TrackLeft();
        const float trackR = L + TrackRight(W);
        const float knobFrac =
            finished
                ? 1.0f
                : (active && timer.totalSeconds > 0
                       ? Clamp(static_cast<float>(
                                   1.0 - remaining /
                                             static_cast<double>(timer.totalSeconds)),
                               0.0f, 1.0f)
                       : Clamp(KnobFraction(g_timerTabMinutes), 0.0f, 1.0f));
        const float passedFrac = knobFrac;""",
    """        const float midY = T + kRulerY + kRulerBtn * 0.5f;
        const float trackL = L + TrackLeft();
        const float trackR = L + TrackRight(W);
        // The strip is the PICKER, never a progress bar: it keeps showing the
        // chosen duration while a session runs. Progress lives in the hero number
        // counting down and in the collapsed pill's ring -- reusing the ruler for
        // elapsed time made one control mean two different things.
        const float pickMinutes = static_cast<float>(g_timerTabMinutes) +
                                  static_cast<float>(g_timerTabSeconds) / 60.0f;
        const float passedFrac = Clamp(
            (pickMinutes - static_cast<float>(kMinMinutes)) /
                static_cast<float>(kMaxMinutes - kMinMinutes),
            0.0f, 1.0f);""",
    "P6 ruler stays picker",
)

# ── P7: preset selection honours typed seconds ──────────────────────────────
rep(
    """            const bool sel = !locked && g_timerTabMinutes == kPresets[i];""",
    """            const bool sel = !locked && g_timerTabMinutes == kPresets[i] &&
                             g_timerTabSeconds == 0;""",
    "P7 preset sel seconds",
)

# ── P8: KnobFraction is now unused (doc says it was deleted) ────────────────
rep(
    """    // Uniform minute -> track fraction, shared by the knob and the hit test.
    constexpr float KnobFraction(int minutes) {
        return static_cast<float>(minutes - kMinMinutes) /
               static_cast<float>(kMaxMinutes - kMinMinutes);
    }
}""",
    """}""",
    "P8 delete KnobFraction",
)

# ── P9: ChooseActivities honours the owns-surface latch ─────────────────────
rep(
    """    if (settings.timerEnabled &&
        ((state.timer.justFinished && now < state.timer.finishedExpiresAt) ||
         state.timer.active)) {
        activities.push_back(IslandKind::Timer);
    }""",
    """    // A timer started from the Timer tab keeps that tab on screen until the
    // island is collapsed or the user leaves the tab, so the live activity never
    // yanks the whole island into the ring pill mid-interaction.
    if (g_timerTabOwnsSurface &&
        (!state.timer.active ||
         ExpandedTabIdAt(settings, NormalizedTabIndex(settings)) != 7)) {
        g_timerTabOwnsSurface = false;
    }
    if (settings.timerEnabled && !g_timerTabOwnsSurface &&
        ((state.timer.justFinished && now < state.timer.finishedExpiresAt) ||
         state.timer.active)) {
        activities.push_back(IslandKind::Timer);
    }""",
    "P9 owns-surface latch",
)

# ── P10: keyboard routing — timer edit first, focus-loss commit ─────────────
rep(
    """        case WM_KEYDOWN:
            if (HandleLookupKeyDown(hwnd, wParam)) return 0;
            if (HandleChatKeyDown(hwnd, wParam)) return 0;
            if (HandleTodoKeyDown(hwnd, wParam)) return 0;
            break;

        case WM_CHAR:
            if (HandleLookupChar(static_cast<wchar_t>(wParam))) return 0;
            if (HandleChatChar(static_cast<wchar_t>(wParam))) return 0;
            if (HandleTodoChar(static_cast<wchar_t>(wParam))) return 0;
            break;""",
    """        case WM_KEYDOWN:
            if (HandleTimerEditKeyDown(hwnd, wParam)) return 0;
            if (HandleLookupKeyDown(hwnd, wParam)) return 0;
            if (HandleChatKeyDown(hwnd, wParam)) return 0;
            if (HandleTodoKeyDown(hwnd, wParam)) return 0;
            break;

        case WM_CHAR:
            if (HandleTimerEditChar(static_cast<wchar_t>(wParam))) return 0;
            if (HandleLookupChar(static_cast<wchar_t>(wParam))) return 0;
            if (HandleChatChar(static_cast<wchar_t>(wParam))) return 0;
            if (HandleTodoChar(static_cast<wchar_t>(wParam))) return 0;
            break;""",
    "P10a key routing",
)
rep(
    """            if (g_todoInput.active) {
                CommitTodoEdit(hwnd);
            }
            return 0;

        case WM_APP_LAYOUT_CHANGED:""",
    """            if (g_todoInput.active) {
                CommitTodoEdit(hwnd);
            }
            if (g_timerEdit.active) {
                CommitTimerEdit(hwnd, false);   // focus is already gone
            }
            return 0;

        case WM_APP_LAYOUT_CHANGED:""",
    "P10b WM_KILLFOCUS commit",
)
rep(
    """                int xPos = GET_X_LPARAM(lParam);
                int yPos = GET_Y_LPARAM(lParam);

                s_touchStart.x = xPos;
                s_touchStart.y = yPos;
                s_touchStartTime = GetTickCount64();""",
    """                int xPos = GET_X_LPARAM(lParam);
                int yPos = GET_Y_LPARAM(lParam);

                // A click anywhere but the hero ends a number being typed. This
                // runs before the dock/tab handling so switching tabs mid-edit
                // commits instead of leaving the window holding the keyboard.
                TimerEditCommitIfOutside(xPos, yPos);

                s_touchStart.x = xPos;
                s_touchStart.y = yPos;
                s_touchStartTime = GetTickCount64();""",
    "P10c click commits edit",
)

# ── F1: assistant tab.* keeps the island expanded (mirror the Alt+V fix) ────
rep(
    """            SwitchToTabId(t.id);
            g_clickExpanded = true;
            g_layoutDirty = true;
            TriggerNudge();
            return t.label;""",
    """            SwitchToTabId(t.id);
            // Pinned, not just click-expanded: the loop drops g_clickExpanded on
            // the next frame when the cursor is away from the island -- the state
            // an assistant action almost always runs in -- so the tab opened and
            // collapsed straight back. Same fix the Alt+V hotkey needed.
            g_clickExpanded = true;
            g_pinnedExpanded = true;
            g_layoutDirty = true;
            TriggerNudge();
            return t.label;""",
    "F1 assistant tab expansion",
)

# ── F2: chat archive loader keeps the NEWEST sessions ───────────────────────
rep(
    """    const auto flush = [&]() {
        if (haveSession && !current.turns.empty() && g_chatHistory.size() < kChatHistoryMax) {
            g_chatHistory.push_back(std::move(current));
        }
        current = ChatSession{};
        haveSession = false;
    };""",
    """    const auto flush = [&]() {
        // Load everything first: the file is stored oldest-first and the cap was
        // 20 before it became 15, so gating here would keep the OLDEST sessions
        // and silently drop the newest on upgrade. Trimmed from the front below.
        if (haveSession && !current.turns.empty()) {
            g_chatHistory.push_back(std::move(current));
        }
        current = ChatSession{};
        haveSession = false;
    };""",
    "F2a load all sessions",
)
rep(
    """    flush();
}
""",
    """    flush();
    while (g_chatHistory.size() > kChatHistoryMax) {
        g_chatHistory.erase(g_chatHistory.begin());
    }
}
""",
    "F2b trim newest-keep",
)

# ── F3: WM_MOUSELEAVE — sibling the calNav clear, clear chat hovers ─────────
rep(
    """            if (g_hoveredLyricsBtn.exchange(false)) {
                g_layoutDirty = true;
            if (g_hoveredCalNav.exchange(-1) != -1) {
                g_layoutDirty = true;
            }
            }""",
    """            if (g_hoveredLyricsBtn.exchange(false)) {
                g_layoutDirty = true;
            }
            if (g_hoveredCalNav.exchange(-1) != -1) {
                g_layoutDirty = true;
            }
            // Chat hover states are published from WM_SETCURSOR, which stops
            // firing the moment the pointer leaves the window: clear them here
            // so a chip/menu row/ history row cannot stay lit.
            if (g_chatHoverChip != 0) {
                g_chatHoverChip = 0;
                g_layoutDirty = true;
            }
            if (g_chatMenuHover != -1) {
                g_chatMenuHover = -1;
                g_layoutDirty = true;
            }
            if (g_chatHistoryHover != -1) {
                g_chatHistoryHover = -1;
                g_layoutDirty = true;
            }""",
    "F3 mouseleave braces + chat hovers",
)

# ── F4: carousel ease obeys trap 14 ─────────────────────────────────────────
rep(
    """        if (std::fabs(g_clipScrollTarget - g_clipScroll) > 0.002f) {
            g_clipScroll += (g_clipScrollTarget - g_clipScroll) *
                            (1.0f - std::exp(-scrollDt * 16.0f));
            g_layoutDirty = true;  // keep frames coming until it settles
        } else {""",
    """        if (std::fabs(g_clipScrollTarget - g_clipScroll) > 0.002f) {
            g_clipScroll += (g_clipScrollTarget - g_clipScroll) *
                            (1.0f - std::exp(-scrollDt * 16.0f));
            // Trap 14: paint-time animation must not set g_layoutDirty -- it
            // re-arms window-upkeep churn and pins the loop at full render rate.
            paintAnimUntil_ = uiStateNow_ + 0.05;
        } else {""",
    "F4 carousel paintAnimUntil_",
)

# ── F5: dock chip hit box mirrors the painted ease ──────────────────────────
rep(
    """    if (timerOn) {
        // The chip is a control (pause / resume / clear), not a label: it gets the
        // same slack as a dock button so it never feels harder to hit than a tab.
        const float chipX = startX + rowW + DockLayout::kTimerGap * 2.0f +
                            DockLayout::kTimerDividerW;
        if (px >= chipX - DockLayout::kHitPad &&
            px <= chipX + DockLayout::kTimerChipW + DockLayout::kHitPad &&
            py >= btnCy - DockLayout::kTimerChipH * 0.5f - DockLayout::kHitPad &&
            py <= btnCy + DockLayout::kTimerChipH * 0.5f + DockLayout::kHitPad) {
            return kDockTimerHit;
        }
    }""",
    """    if (timerOn) {
        // The chip is a control (pause / resume / clear), not a label: it gets the
        // same slack as a dock button so it never feels harder to hit than a tab.
        // Geometry mirrors DrawDockTimerChip exactly -- the chip is unrolled from
        // the pill's inner right edge at the SAME eased width the painter draws,
        // so the hit box follows the grow/shrink instead of a settled full-width
        // guess (the old anchor sat up to ~40 px right of the visible chip
        // mid-animation, even though it agreed exactly once settled).
        const float chipRight = cx + (rowW + blockW) * 0.5f - DockLayout::kPillPadX;
        const float chipLeft = chipRight - DockLayout::kTimerChipW * mix;
        if (px >= chipLeft - DockLayout::kHitPad &&
            px <= chipRight + DockLayout::kHitPad &&
            py >= btnCy - DockLayout::kTimerChipH * 0.5f - DockLayout::kHitPad &&
            py <= btnCy + DockLayout::kTimerChipH * 0.5f + DockLayout::kHitPad) {
            return kDockTimerHit;
        }
    }""",
    "F5 dock chip hit geometry",
)

# ── F6a: remove the CHATCLICK diagnostic ────────────────────────────────────
rep(
    """    // TEMP DIAG: one line per chat click -- raw client point, the scale it was
    // un-mapped with, and where it landed in card space. Remove once the buttons
    // are confirmed. (Throttled only against accidental repeats.)
    {
        static ULONGLONG s_lastChatDiag = 0;
        const ULONGLONG t = GetTickCount64();
        if (t - s_lastChatDiag > 120) {
            s_lastChatDiag = t;
            const D2D1_RECT_F fld = ChatFieldRect(pt);
            Wh_Log(L"CHATCLICK client=%d,%d scale=%.3f mini=%d hist=%d "
                   L"card=%.1f,%.1f,%.1f,%.1f pt=%.1f,%.1f "
                   L"field=%.1f,%.1f,%.1f,%.1f back=%.1f,%.1f",
                   x, y, g_settings.sizeScale, ChatMiniMode() ? 1 : 0, g_chatHistoryOpen ? 1 : 0,
                   g_chatCardRect.left, g_chatCardRect.top, g_chatCardRect.right,
                   g_chatCardRect.bottom, pt.x, pt.y, fld.left, fld.top, fld.right, fld.bottom,
                   g_chatHistoryBackRect.left, g_chatHistoryBackRect.top);
        }
    }

    const bool mini = ChatMiniMode();""",
    """    const bool mini = ChatMiniMode();""",
    "F6a strip CHATCLICK diag",
)

# ── F6b: do not report "HTTP 0" when the query itself failed ────────────────
rep(
    """                } else if (status != 200) {
                    ChatPublishReplace(job.id, std::wstring(L"Model error (HTTP ") +
                                                            std::to_wstring(status) + L")");
                }""",
    """                } else if (status >= 100 && status != 200) {
                    // A status of 0 here means the query itself failed (or Send/
                    // Receive dropped before it ran); the worker loop's generic
                    // "Couldn't reach the model" fallback covers that case.
                    ChatPublishReplace(job.id, std::wstring(L"Model error (HTTP ") +
                                                            std::to_wstring(status) + L")");
                }""",
    "F6b no HTTP 0",
)

# ── F6c: live-chat loader drops whole pairs ─────────────────────────────────
rep(
    """    if (g_chatUi.turns.size() > 24) {
        g_chatUi.turns.erase(g_chatUi.turns.begin(),
                             g_chatUi.turns.end() - 24);
    }""",
    """    if (g_chatUi.turns.size() > 24) {
        size_t drop = g_chatUi.turns.size() - 24;
        // Turns are question/answer pairs; drop whole pairs so a restored
        // conversation never starts with a dangling answer (ChatTrimHistory rule).
        if ((drop & 1u) != 0) ++drop;
        if (drop < g_chatUi.turns.size()) {
            g_chatUi.turns.erase(g_chatUi.turns.begin(),
                                 g_chatUi.turns.begin() + static_cast<std::ptrdiff_t>(drop));
        }
    }""",
    "F6c pair-preserving live trim",
)

# ── F6d: chipMix_ index is clamped, not masked ──────────────────────────────
rep(
    """        StateMix& mix = chipMix_[slot & 3];""",
    """        StateMix& mix = chipMix_[ClampInt(slot, 1, 2)];""",
    "F6d chipMix clamp",
)

# ── F6e: island.hide comment matches the code ───────────────────────────────
rep(
    """        if (hide) ChatCloseSurface();   // an open chat card is exempt from hiding""",
    """        if (hide) ChatCloseSurface();   // close the chat first so the latch agrees""",
    "F6e comment fix",
)

# ── F6f: drop the dead rev read in ChatPump ─────────────────────────────────
rep(
    """    ChatTurn& tail = ui.turns.back();
    std::wstring text;
    unsigned rev = 0;
    {
        std::lock_guard<std::mutex> lock(g_chatStreamMutex);
        text = g_chatStreamText;
    }
    rev = g_chatStreamRev.load(std::memory_order_relaxed);
    {""",
    """    ChatTurn& tail = ui.turns.back();
    std::wstring text;
    {
        std::lock_guard<std::mutex> lock(g_chatStreamMutex);
        text = g_chatStreamText;
    }
    {""",
    "F6f dead rev read",
)
rep(
    """    (void)rev;

    if (g_chatStreamDone.load(std::memory_order_acquire)) {""",
    """    if (g_chatStreamDone.load(std::memory_order_acquire)) {""",
    "F6f2 void rev",
)

# ── F6g: thumb cache flushes less often ─────────────────────────────────────
rep(
    """                auto found = clipThumbs_.find(it.thumb->generation);
                if (found == clipThumbs_.end()) {
                    if (clipThumbs_.size() > 64) clipThumbs_.clear();""",
    """                auto found = clipThumbs_.find(it.thumb->generation);
                if (found == clipThumbs_.end()) {
                    if (clipThumbs_.size() > 96) clipThumbs_.clear();""",
    "F6g thumb cap 96",
)

# ── F6h: history row hit rects are clipped to the panel ─────────────────────
rep(
    """            g_chatHistoryRows[g_chatHistoryRowCount] = ChatHitRect(row, g_chatCardRect);
            g_chatHistoryRowSession[g_chatHistoryRowCount] = sessionIdx;""",
    """            // Publish the rect clipped to the panel: a row scrolled half out of
            // the list must not extend its click target past the visible bottom.
            const D2D1_RECT_F clippedRow = D2D1::RectF(
                std::max(row.left, panel.left), std::max(row.top, panel.top),
                std::min(row.right, panel.right), std::min(row.bottom, panel.bottom));
            g_chatHistoryRows[g_chatHistoryRowCount] = ChatHitRect(clippedRow, g_chatCardRect);
            g_chatHistoryRowSession[g_chatHistoryRowCount] = sessionIdx;""",
    "F6h history row clip",
)

# ── Apply ───────────────────────────────────────────────────────────────────
for old, new, label in edits:
    s = s.replace(old, new, 1)
    print("ok  %s" % label)

if "\r" in s:
    print("FAIL: CR crept in")
    sys.exit(1)

io.open(PATH, "w", encoding="utf-8", newline="").write(s)
print("wrote %s: %d -> %d bytes (%+d), %d edits" % (PATH, orig_len, len(s), len(s) - orig_len, len(edits)))
