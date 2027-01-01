package com.hyprecomp.pikachu;

import java.util.ArrayList;
import java.util.List;

import static com.hyprecomp.pikachu.HypNative.*;

/** Landscape controller geometry and touch state. Coordinates are in dp relative to the safe area. */
final class TouchControls {
    static final int MORE = -1, HIDE = -2, WORDS = -3, CLOSE = -4;
    static final int CAMERA = CU | CD | CL | CR, DPAD = DU | DD | DL | DR;
    static final float PANEL_W = 328, PANEL_H = 290;

    static final class Key {
        final int code;
        final String label;
        final float x, y, w, h;
        int pointer = -1, bits;

        Key(int code, String label, float x, float y, float w, float h) {
            this.code = code;
            this.label = label;
            this.x = x;
            this.y = y;
            this.w = w;
            this.h = h;
        }

        boolean contains(float px, float py) {
            return Math.abs(px - x) <= Math.max(24, w / 2)
                && Math.abs(py - y) <= Math.max(24, h / 2);
        }

        void move(float px, float py) {
            if (code != CAMERA && code != DPAD) {
                bits = code;
                return;
            }
            float dx = px - x, dy = py - y;
            int direction = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? CR : CL) : (dy > 0 ? CD : CU);
            if (dx * dx + dy * dy < 100) direction = 0;
            bits = code == DPAD ? direction << 8 : direction;
        }
    }

    final List<Key> keys = new ArrayList<>();
    boolean rails, tablet, hidden, menu;
    float width, height, leftBar, rightBar;
    float baseX, baseY, radius, stickX, stickY;
    private int stickPointer = -1;

    private void key(int code, String label, float x, float y, float w, float h) {
        keys.add(new Key(code, label, x, y, w, h));
    }

    // Both renderers center the 279 x 199 active picture in the full surface.
    // Insets constrain the overlay only. A cutout can consume just one of the two rails.
    void layout(float w, float h, float surfaceW, float surfaceH, float insetLeft, float insetRight,
                float dp) {
        reset();
        width = w;
        height = h;
        float bar = Math.max(0, (surfaceW - surfaceH * 279 / 199) / 2);
        leftBar = bar - insetLeft;
        rightBar = bar - insetRight;
        tablet = surfaceH >= 600 * dp;
        rails = !tablet && Math.min(leftBar, rightBar) >= 132 * dp;
        rebuild();
    }

    private void rebuild() {
        keys.clear();
        float w = width, h = height;
        if (hidden) {
            key(HIDE, "Show", 41, 32, 72, 42);
        } else if (menu) {
            float x = w / 2, y = h / 2;
            key(CLOSE, "×", x + 134, y - 114, 40, 40);
            key(DPAD, "D", x - 66, y, 134, 134);
            key(L, "L", x + 74, y - 36, 100, 52);
            key(R, "R", x + 74, y + 36, 100, 52);
            key(HIDE, "Hide controls", x, y + 102, 184, 46);
        } else if (rails) {
            float left = Math.min(84, leftBar / 2), right = w - Math.min(84, rightBar / 2);
            key(MORE, "•••", left - 42, 32, 44, 42);
            key(START, "Start", left + 24, 32, 78, 42);
            key(WORDS, "Words", left, h * .31f, 110, 46);
            baseX = left;
            baseY = h * .70f;
            radius = Math.min(leftBar * .42f, 62);
            key(R, "Look", right, 30, 102, 42);
            key(CAMERA, "C", right, h * .333f, 120, 120);
            key(B, "B", right - 33, h * .62f, 52, 52);
            key(A, "A", right + 29, h * .60f, 60, 60);
            key(Z, "Talk", right, h - 56, 120, 66);
        } else {
            // Keep the top dialogue strip and the status icons in the bottom corners clear.
            float top = leftBar < 65 ? h * .12f + 24 : (tablet ? 94 : 32);
            float gap = tablet ? 64 : 56;
            key(MORE, "•••", 42, top, 44, 42);
            key(START, "Start", 42, top + gap, 76, 44);
            key(WORDS, "Words", 42, top + 2 * gap, 78, 44);
            baseX = 64;
            baseY = h * .69f;
            radius = 54;
            key(R, "Look", w - 55, tablet ? h * .25f : 36, 96, 42);
            float size = tablet ? 86 : 74;
            key(CAMERA, "C", w - (tablet ? 48 : 42), h * (tablet ? .405f : .305f), size, size);
            if (tablet) {
                key(B, "B", w - 110, h * .56f, 56, 56);
                key(A, "A", w - 44, h * .64f, 66, 66);
                key(Z, "Talk", w - 60, h * .77f, 108, 64);
            } else {
                key(B, "B", w - 93, h * .51f, 52, 52);
                key(A, "A", w - 37, h * .585f, 60, 60);
                key(Z, "Talk", w - 57, h * .76f, 102, 56);
            }
        }
    }

    // A pointer belongs to its initial target until release. In particular a second
    // finger cannot prolong Talk, and sliding from another button cannot start it.
    int down(int id, float x, float y) {
        for (Key k : keys) {
            if (!k.contains(x, y)) continue;
            if (k.code < 0) return k.code;
            if (k.pointer < 0) {
                k.pointer = id;
                k.move(x, y);
            }
            return 0;
        }
        if (menu) {
            return Math.abs(x - width / 2) > PANEL_W / 2 || Math.abs(y - height / 2) > PANEL_H / 2
                ? CLOSE : 0;
        }
        if (hidden || hasStick()) return 0;
        if (rails) {
            if (Math.hypot(x - baseX, y - baseY) > radius * 1.4f) return 0;
        } else {
            if (x > width / 2 || y < height * .22f) return 0;
            baseX = x;
            baseY = y;
        }
        stickPointer = id;
        move(id, x, y);
        return 0;
    }

    void show(boolean hide, boolean extras) {
        reset();
        hidden = hide;
        menu = extras;
        rebuild();
    }

    boolean hasStick() { return stickPointer >= 0; }

    void move(int id, float x, float y) {
        if (stickPointer == id) {
            float dx = x - baseX, dy = baseY - y;
            float length = (float) Math.hypot(dx, dy);
            float travel = Math.max(length, radius);
            stickX = length < radius * .12f ? 0 : dx / travel;
            stickY = length < radius * .12f ? 0 : dy / travel;
        } else {
            for (Key k : keys) if (k.pointer == id) k.move(x, y);
        }
    }

    // The game sets walking speed from the largest change in Y, even though
    // sub-20 samples don't start walking. A thumb roll through 18, 21, 24...
    // can leave speed near the minimum all the way to full deflection.
    // Keep the knob continuous. Only shape the touch samples sent to the game.
    float movementY() {
        if ((buttons() & R) != 0) return stickY; // Hold-to-look needs fine aiming.
        float y = Math.abs(stickY) * 85;
        if (y < 20) return 0;
        if (y >= 60) return stickY;
        // At 60 Hz the speed cap needs a step of 32 forward or 41 back.
        // Allow for frame jitter, then blend back to the original diagonal.
        float start = stickY > 0 ? 34 : 44;
        return Math.copySign((start + (y - 20) * (60 - start) / 40) / 85, stickY);
    }

    void up(int id) {
        if (id == stickPointer) {
            stickPointer = -1;
            stickX = stickY = 0;
        }
        for (Key k : keys) {
            if (k.pointer == id) {
                k.pointer = -1;
                k.bits = 0;
            }
        }
    }

    int buttons() {
        int bits = 0;
        for (Key k : keys) bits |= k.bits;
        return bits;
    }

    void reset() {
        stickPointer = -1;
        stickX = stickY = 0;
        for (Key k : keys) {
            k.pointer = -1;
            k.bits = 0;
        }
    }
}
