# Guard the KILLFOCUS collapse with the same focus-held + open-age gates the
# WA_INACTIVE mini-dismiss already uses: right after the hotkey's borrowed
# SetForegroundWindow, Windows sometimes yanks focus back to the interrupted
# app -- that KILLFOCUS is not the user clicking outside, and collapsing on it
# made the hotkey look like it did nothing (documented mini-collapse bug).
import io, sys

PATH = "DynamicIsland (1).cpp"
s = io.open(PATH, "r", encoding="utf-8", newline="").read()

old = """            // Any focus loss dismisses the surface at once, user request: an
            // outside click while the AI is answering (or anything else is up)
            // collapses the card / expanded tab to the pill instead of waiting
            // out the quiet window. Every chat surface holds the keyboard, so
            // the island reliably sees this message on an outside click; states
            // that never took focus already collapse via hover-out. The stream
            // keeps running in the background and lands as the "Answer ready"
            // toast; the transcript and draft were just saved by the close.
            ChatCloseSurface();
            return 0;"""
new = """            // Any focus loss dismisses the surface at once, user request: an
            // outside click while the AI is answering (or anything else is up)
            // collapses the card / expanded tab to the pill instead of waiting
            // out the quiet window. Every chat surface holds the keyboard, so
            // the island reliably sees this message on an outside click; states
            // that never took focus already collapse via hover-out. The stream
            // keeps running in the background and lands as the "Answer ready"
            // toast; the transcript and draft were just saved by the close.
            // Guarded like the WA_INACTIVE branch below: focus Windows yanks
            // back to the interrupted app right after the hotkey's borrowed
            // SetForegroundWindow is NOT the user clicking outside, and
            // collapsing on that made the hotkey look like it did nothing.
            if (g_chatFocusConfirmed &&
                NowSeconds() - g_chatFocusHeldAt > 1.2 &&
                NowSeconds() - g_chatSurfaceOpenedAt > 1.5) {
                ChatCloseSurface();
            }
            return 0;"""

n = s.count(old)
if n != 1:
    print("FAIL: anchor matched %d times" % n)
    sys.exit(1)
s = s.replace(old, new, 1)
if "\r" in s:
    print("FAIL: CR crept in")
    sys.exit(1)
io.open(PATH, "w", encoding="utf-8", newline="").write(s)
print("ok: KILLFOCUS guards")
