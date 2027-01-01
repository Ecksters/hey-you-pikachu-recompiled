package com.hyprecomp.pikachu;

import static com.hyprecomp.pikachu.HypNative.*;
import static com.hyprecomp.pikachu.TouchControls.*;

/** Host-side checks. No Android framework, native library or ROM required. */
public final class TouchControlsTest {
    private final TouchControls pad = new TouchControls();

    private static void check(boolean ok, String message) {
        if (!ok) throw new AssertionError(message);
    }

    private Key key(int code) {
        for (Key k : pad.keys) if (k.code == code) return k;
        throw new AssertionError("Missing button " + code);
    }

    private int press(int id, int code) {
        Key k = key(code);
        return pad.down(id, k.x, k.y);
    }

    private void layout(int w, int h, int left, int right, boolean expectRails) {
        pad.layout(w - left - right, h, w, h, left, right, 1);
        check(pad.rails == expectRails, "Layout at " + w + "x" + h);
        check(pad.buttons() == 0 && !pad.hasStick(), "Resize left stale input");
        for (Key k : pad.keys) {
            float x = k.x - k.w / 2, y = k.y - k.h / 2;
            check(x >= 0 && x + k.w <= pad.width && y >= 0 && y + k.h <= h, "Offscreen " + k.label);
            if (pad.rails) {
                check(x + k.w <= pad.leftBar || x >= pad.width - pad.rightBar, "Rail covered picture");
            }
            for (Key other : pad.keys) {
                if (other == k) continue;
                check(Math.abs(k.x - other.x) >= (k.w + other.w) / 2
                   || Math.abs(k.y - other.y) >= (k.h + other.h) / 2, "Overlap " + k.label + other.label);
            }
        }
    }

    // A roll through the vertical dead zone must reach the game's speed cap
    // without a release, even when each drag sample moves only a few pixels.
    private void roll() {
        for (int side : new int[]{-1, 1}) {
            for (int direction : new int[]{-1, 1}) {
                float x = pad.rails ? pad.baseX : 150, y = pad.height * .70f;
                pad.down(9, x, y);
                int previous = 0;
                for (int angle = 0; angle <= 90; angle++) {
                    double radians = Math.toRadians(angle);
                    pad.move(9, x + side * 90 * (float) Math.cos(radians),
                                y - direction * 90 * (float) Math.sin(radians));
                    int raw = (int) (direction * pad.stickY * 85);
                    int value = (int) (direction * pad.movementY() * 85);
                    check(value >= previous && value <= 85, "Non-monotonic stick");
                    if (raw < 20) check(value == 0, "Unintended movement while turning");
                    if (previous == 0 && value != 0)
                        check(value >= (direction > 0 ? 32 : 41), "Slow first walking sample");
                    if (raw >= 60) check(value == raw, "Full diagonal changed");
                    previous = value;
                }
                check(previous == 85, "Full travel");
                pad.move(9, x, y - 15);
                press(2, R);
                check(pad.movementY() == pad.stickY, "Look lost fine control");
                pad.up(2);
                pad.up(9);
                check(pad.movementY() == 0, "Stale walking input");
            }
        }
    }

    private void play() {
        check(press(1, WORDS) == WORDS && press(2, MORE) == MORE, "Host actions");
        press(4, Z);
        pad.move(4, key(B).x, key(B).y);
        press(7, Z);
        check(pad.buttons() == Z, "Talk drifted");
        float x = pad.rails ? pad.baseX : 130, y = pad.height * .7f;
        pad.down(3, x, y);
        pad.move(3, x + 120, y - 120);
        check(pad.stickX > .70 && pad.stickY > .70 && Math.hypot(pad.stickX, pad.stickY) < 1.001,
              "Stick travel");
        pad.up(4);
        check(pad.buttons() == 0 && pad.hasStick(), "Second finger took over Talk");
        pad.up(7);
        press(5, A);
        pad.move(5, key(Z).x, key(Z).y);
        check(pad.buttons() == A, "Slide started Talk");
        pad.up(5);
        press(2, R);
        check(pad.hasStick() && pad.buttons() == R, "Look and stick");
        pad.up(2);
        press(1, Z);
        pad.up(3);
        check(pad.buttons() == Z && pad.stickX == 0 && pad.stickY == 0, "Stick release ended Talk");
        pad.reset();
        check(pad.buttons() == 0, "Cancellation");
        directions(CAMERA, 0);
        pad.show(false, true);
        directions(DPAD, 8);
        press(5, L);
        check(pad.buttons() == L, "L");
        pad.show(true, false);
        check(pad.buttons() == 0 && pad.keys.size() == 1 && press(1, HIDE) == HIDE, "Show");
        pad.down(2, x, y);
        check(!pad.hasStick(), "Hidden stick");
        pad.show(false, false);
        press(2, Z);
    }

    private void directions(int code, int shift) {
        Key k = key(code);
        press(6, code);
        check(pad.buttons() == 0, "Neutral");
        pad.move(6, k.x, k.y - 24);
        check(pad.buttons() == CU << shift, "Up");
        pad.move(6, k.x + 24, k.y);
        check(pad.buttons() == CR << shift, "Right");
        pad.move(6, k.x - 24, k.y);
        check(pad.buttons() == CL << shift, "Left");
        pad.move(6, k.x, k.y + 24);
        check(pad.buttons() == CD << shift, "Down");
        pad.up(6);
    }

    public static void main(String[] args) {
        TouchControlsTest test = new TouchControlsTest();
        test.layout(840, 378, 0, 0, true);
        test.roll();
        test.play();
        test.layout(840, 378, 24, 0, false);
        test.layout(840, 378, 0, 24, false);
        test.layout(840, 378, 22, 0, true);
        test.layout(720, 405, 0, 0, false);
        test.roll();
        test.play();
        test.layout(640, 360, 0, 0, false);
        test.layout(800, 360, 0, 0, true);
        test.layout(1024, 768, 0, 0, false);
        test.layout(1280, 800, 0, 0, false);
        test.roll();
        test.play();
        test.layout(1440, 600, 0, 0, false);
        System.out.println("Touch controls passed");
    }
}
