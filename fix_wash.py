# The 12% wash fell back to currentAccent_ (designed iOS blue) whenever no album
# art was live, so with nothing playing both the card and the dock wore a blue
# tint the user reads as wrong. The wash is an ART-derived tint: draw it only
# while frameArt_ is set (media session with real art). Card and dock skip it
# together, so the two surfaces still match in every state.
import io, sys

PATH = "DynamicIsland (1).cpp"
s = io.open(PATH, "r", encoding="utf-8", newline="").read()
edits = []


def rep(old, new, label):
    n = s.count(old)
    if n != 1:
        print("FAIL [%s]: anchor matched %d times" % (label, n))
        sys.exit(1)
    edits.append((old, new, label))


# 1. Idle-surface path in Render (Timer / Calendar / Clipboard / Ask / Home).
rep(
    """            {
                const D2D1_RECT_F washRect =
                    D2D1::RectF(rect.left, rect.top, rect.right, contentRect.bottom);
                D2D1_COLOR_F wash = frameArt_ ? frameArt_->sampledAccent : currentAccent_;
                wash.a = 0.12f * settings.pillOpacity;
                if (ID2D1SolidColorBrush* b = AcquireBrush(wash)) {
                    FillIslandShape(washRect, dashRadius, settings.w11Style,
                                    settings.notchStyle, b);
                }
            }""",
    """            {
                // The wash is an ART-derived tint, not a permanent accent layer:
                // with no media session (or art-less media) there is nothing to
                // adapt to, so the card stays on its neutral fill. Falling back
                // to currentAccent_ here painted a permanent blue wash over every
                // tab while nothing was playing.
                if (frameArt_) {
                    const D2D1_RECT_F washRect =
                        D2D1::RectF(rect.left, rect.top, rect.right, contentRect.bottom);
                    D2D1_COLOR_F wash = frameArt_->sampledAccent;
                    wash.a = 0.12f * settings.pillOpacity;
                    if (ID2D1SolidColorBrush* b = AcquireBrush(wash)) {
                        FillIslandShape(washRect, dashRadius, settings.w11Style,
                                        settings.notchStyle, b);
                    }
                }
            }""",
    "wash: idle surface",
)

# 2. The media dashboard's own wash.
rep(
    """            // A faint wash of the album's own colour gives the card the tinted
            // glass look of the reference without adding a new material system.
            // Confined to the card region so the floating pill's gap stays clear.
            {
                const D2D1_RECT_F washRect = D2D1::RectF(rect.left, rect.top, rect.right,
                                                         rect.bottom - DockLayout::kDockReserve);
                D2D1_COLOR_F wash = frameArt_ ? frameArt_->sampledAccent : currentAccent_;
                wash.a = 0.12f * settings.pillOpacity;
                if (ID2D1SolidColorBrush* b = AcquireBrush(wash)) {
                    FillIslandShape(washRect, radius, settings.w11Style, settings.notchStyle, b);
                }
            }""",
    """            // A faint wash of the album's own colour gives the card the tinted
            // glass look of the reference without adding a new material system.
            // Confined to the card region so the floating pill's gap stays clear.
            // Only while real art is live -- no art, no tint (see the idle path).
            if (frameArt_) {
                const D2D1_RECT_F washRect = D2D1::RectF(rect.left, rect.top, rect.right,
                                                         rect.bottom - DockLayout::kDockReserve);
                D2D1_COLOR_F wash = frameArt_->sampledAccent;
                wash.a = 0.12f * settings.pillOpacity;
                if (ID2D1SolidColorBrush* b = AcquireBrush(wash)) {
                    FillIslandShape(washRect, radius, settings.w11Style, settings.notchStyle, b);
                }
            }""",
    "wash: media dashboard",
)

# 3. The dock pill, which mirrors the card's stack.
rep(
    """        // Match the card's actual stack, layer for layer.
        //   1. the blurred cover (music tab only), at the card's own strength, as
        //      its AVERAGE colour -- the picture is framed to the card, so a slice
        //      of it drawn here was the wrong part of the artwork;
        //   2. the 12% accent wash the card wears on EVERY tab (Render, above the
        //      tab content). Copying only the cover is why the dock matched on the
        //      music tab and nowhere else.
        if (artBackdropShown_ && artBackdropAlpha_ > 0.005f) {
            const float aa = Clamp(artBackdropAlpha_, 0.0f, 1.0f);
            pillColor.r += (artAvgColor_.r - pillColor.r) * aa;
            pillColor.g += (artAvgColor_.g - pillColor.g) * aa;
            pillColor.b += (artAvgColor_.b - pillColor.b) * aa;
        }
        {
            const D2D1_COLOR_F wash = frameArt_ ? frameArt_->sampledAccent : currentAccent_;
            const float wa = Clamp(0.12f * settingsOpacity_, 0.0f, 1.0f);
            pillColor.r += (wash.r - pillColor.r) * wa;
            pillColor.g += (wash.g - pillColor.g) * wa;
            pillColor.b += (wash.b - pillColor.b) * wa;
        }""",
    """        // Match the card's actual stack, layer for layer.
        //   1. the blurred cover (music tab only), at the card's own strength, as
        //      its AVERAGE colour -- the picture is framed to the card, so a slice
        //      of it drawn here was the wrong part of the artwork;
        //   2. the 12% art wash the card wears while a media session with real
        //      art is live (Render, above the tab content). It is an ART tint,
        //      not an accent layer: with nothing playing the card skips it and
        //      so does the dock, or the pair sat on a blue wash no media ever
        //      asked for.
        if (artBackdropShown_ && artBackdropAlpha_ > 0.005f) {
            const float aa = Clamp(artBackdropAlpha_, 0.0f, 1.0f);
            pillColor.r += (artAvgColor_.r - pillColor.r) * aa;
            pillColor.g += (artAvgColor_.g - pillColor.g) * aa;
            pillColor.b += (artAvgColor_.b - pillColor.b) * aa;
        }
        if (frameArt_) {
            const D2D1_COLOR_F wash = frameArt_->sampledAccent;
            const float wa = Clamp(0.12f * settingsOpacity_, 0.0f, 1.0f);
            pillColor.r += (wash.r - pillColor.r) * wa;
            pillColor.g += (wash.g - pillColor.g) * wa;
            pillColor.b += (wash.b - pillColor.b) * wa;
        }""",
    "wash: dock pill",
)

for old, new, label in edits:
    s = s.replace(old, new, 1)
    print("ok  %s" % label)

if "\r" in s:
    print("FAIL: CR crept in")
    sys.exit(1)
io.open(PATH, "w", encoding="utf-8", newline="").write(s)
print("done: %d edits" % len(edits))
