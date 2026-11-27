# The owns-surface latch must only suppress the ring pill while the island is
# EXPANDED. The 2c0a580 snapshot never cleared it on collapse, so with the Timer
# tab still selected a running timer never fell back to the collapsed pill.
# Doc §13 item 15: "Then collapse the island -> it becomes the 148x48 ring pill".
import io, sys

PATH = "DynamicIsland (1).cpp"
s = io.open(PATH, "r", encoding="utf-8", newline="").read()

old = """        if (currentlyHidden && !g_settings.unhideOnHover) {
            isHoverExpanded = false;
        } else if (isHoverExpanded || hoverUnhides || pinned || isTransientAlert || unhideGraceActive ||
                   chatOpen) {
            lastInteractionTime = now;
        }

        // DrawDock only runs on frames that paint the expanded card, so clear"""
new = """        if (currentlyHidden && !g_settings.unhideOnHover) {
            isHoverExpanded = false;
        } else if (isHoverExpanded || hoverUnhides || pinned || isTransientAlert || unhideGraceActive ||
                   chatOpen) {
            lastInteractionTime = now;
        }

        // The owns-surface latch only lives while the island is EXPANDED. Once the
        // card collapses (pointer away, auto-hide), a running timer falls back to
        // the 148x48 ring pill even with the Timer tab still selected (SS13 item
        // 15). The next frame's ChooseActivities pushes IslandKind::Timer again,
        // and hovering the pill re-expands straight onto the Timer tab. Without
        // this clear the latch suppressed the pill for as long as tab 7 stayed
        // selected -- the "started a timer and the collapsed island ignores it"
        // report. (The 2c0a580 snapshot only cleared on timer end / tab change.)
        if (g_timerTabOwnsSurface && !pinned && !isHoverExpanded) {
            g_timerTabOwnsSurface = false;
        }

        // DrawDock only runs on frames that paint the expanded card, so clear"""

n = s.count(old)
if n != 1:
    print("FAIL: anchor matched %d times" % n)
    sys.exit(1)
s = s.replace(old, new, 1)
if "\r" in s:
    print("FAIL: CR crept in")
    sys.exit(1)
io.open(PATH, "w", encoding="utf-8", newline="").write(s)
print("ok: collapse-clear inserted")
