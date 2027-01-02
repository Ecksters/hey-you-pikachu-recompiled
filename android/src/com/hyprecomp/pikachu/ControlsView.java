package com.hyprecomp.pikachu;

import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.SharedPreferences;
import android.os.BatteryManager;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RectF;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.os.Build;
import android.os.SystemClock;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowInsets;

import java.text.DateFormat;
import java.util.Date;

import static com.hyprecomp.pikachu.TouchControls.*;

public class ControlsView extends View {
    private final HypActivity activity;
    private final TouchControls pad = new TouchControls();
    private int lastBits;
    private float lastX, lastY;
    private float originX, originY, unit = 1;
    private final Runnable refresh = this::poll;
    private final Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG), line = new Paint(Paint.ANTI_ALIAS_FLAG),
        text = new Paint(Paint.ANTI_ALIAS_FLAG), banner = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Vibrator vibrator;
    private final SharedPreferences prefs;
    private String heard = "";
    private long fadeAt, fastPollUntil;
    private static final int FADE_MS = 260;
    private int micStatus = 0;
    private String status = "";                          // "12:34  87%" in the extra controls panel
    private long statusAt = 0;
    private final RectF rect = new RectF();

    public ControlsView(HypActivity a) {
        super(a);
        activity = a;
        prefs = a.getSharedPreferences("controls", Context.MODE_PRIVATE);
        pad.hidden = prefs.getBoolean("hidden", false);
        vibrator = (Vibrator) a.getSystemService(Context.VIBRATOR_SERVICE);
        line.setStyle(Paint.Style.STROKE);
        text.setTextAlign(Paint.Align.CENTER);
        text.setColor(Color.WHITE);
        text.setFakeBoldText(true);
        banner.setTextAlign(Paint.Align.CENTER);
        banner.setFakeBoldText(true);
        setFocusable(false);
    }

    @Override protected void onAttachedToWindow() {
        super.onAttachedToWindow();
        requestApplyInsets();
        post(refresh);
    }

    @Override protected void onDetachedFromWindow() {
        removeCallbacks(refresh);
        releaseInputs();
        super.onDetachedFromWindow();
    }

    void showNotice(String message) {
        heard = message;
        fadeAt = SystemClock.uptimeMillis() + 1500;
        invalidate();
        postInvalidateDelayed(1500);
    }

    /** Poll promptly around a press. Repaint only for a change or a fade. */
    private void poll() {
        try {
            String h = HypNative.takeHeard();
            if (h != null) showNotice(h);
            int s = HypNative.getMicStatus();
            if (s != micStatus) {
                micStatus = s;
                invalidate();
            }
        } catch (UnsatisfiedLinkError e) {
            // libmain.so not loaded yet
        }
        long now = System.currentTimeMillis();
        if (pad.menu && now - statusAt > 5000) {
            statusAt = now;
            String s = updateStatus();
            if (!s.equals(status)) {
                status = s;
                invalidate();
            }
        }
        boolean active = (lastBits & HypNative.Z) != 0 || SystemClock.uptimeMillis() < fastPollUntil;
        postDelayed(refresh, active ? 32 : 160);
    }

    /** Time (the phone's 12/24 h setting) and battery percent, with a bolt while charging. */
    private String updateStatus() {
        String time = DateFormat.getTimeInstance(DateFormat.SHORT).format(new Date());
        if (android.text.format.DateFormat.is24HourFormat(getContext())) {
            time = new java.text.SimpleDateFormat("HH:mm", java.util.Locale.getDefault()).format(new Date());
        }
        Intent b = getContext().registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
        if (b == null) return time;
        int level = b.getIntExtra(BatteryManager.EXTRA_LEVEL, -1), scale = b.getIntExtra(BatteryManager.EXTRA_SCALE, 100);
        int plugged = b.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0);
        if (level < 0 || scale <= 0) return time;
        return time + "   " + (plugged != 0 ? "\u26A1" : "") + Math.round(100f * level / scale) + "%";
    }

    @Override public WindowInsets onApplyWindowInsets(WindowInsets insets) {
        requestLayout();
        return super.onApplyWindowInsets(insets);
    }

    @Override protected void onConfigurationChanged(android.content.res.Configuration config) {
        super.onConfigurationChanged(config);
        requestLayout();
    }

    @Override protected void onLayout(boolean changed, int l, int t, int r, int b) {
        int left = 0, right = 0, top = 0, bottom = 0;
        WindowInsets insets = getRootWindowInsets();
        if (Build.VERSION.SDK_INT >= 28 && insets != null && insets.getDisplayCutout() != null) {
            android.view.DisplayCutout cutout = insets.getDisplayCutout();
            left = cutout.getSafeInsetLeft();
            right = cutout.getSafeInsetRight();
            top = cutout.getSafeInsetTop();
            bottom = cutout.getSafeInsetBottom();
        }
        if (Build.VERSION.SDK_INT >= 29 && insets != null) {
            android.graphics.Insets gestures = insets.getMandatorySystemGestureInsets();
            left = Math.max(left, gestures.left);
            right = Math.max(right, gestures.right);
            top = Math.max(top, gestures.top);
            bottom = Math.max(bottom, gestures.bottom);
        }
        int w = getWidth() - left - right, h = getHeight() - top - bottom;
        if (w <= 0 || h <= 0) return;
        // Scale down together only in very small windows. Never resize the game surface.
        float density = getResources().getDisplayMetrics().density;
        float scale = Math.min(density, Math.min(w / 400f, h / 360f));
        if (!changed && scale == unit && originX == left && originY == top
                && pad.width == w / scale && pad.height == h / scale) return;
        unit = scale;
        originX = left;
        originY = top;
        pad.layout(w / unit, h / unit, getWidth() / unit, getHeight() / unit, left / unit, right / unit, density / unit);
        publish();
    }

    private void publish() {
        int bits = pad.buttons();
        if (bits != lastBits) {
            if ((bits & ~lastBits) != 0) buzz();
            if (((bits ^ lastBits) & HypNative.Z) != 0) {
                if ((bits & HypNative.Z) != 0) heard = "";
                fastPollUntil = SystemClock.uptimeMillis() + 1500;
                removeCallbacks(refresh);
                if (isAttachedToWindow()) post(refresh);
            }
            lastBits = bits;
            HypNative.setButtons(bits);
        }
        float y = pad.movementY();
        // Keep the remapped vector in the unit circle so the native input
        // normalizer doesn't shrink the initial walking step.
        float x = pad.stickX;
        if (x * x + y * y > 1) x = Math.copySign((float) Math.sqrt(1 - y * y), x);
        if (lastX != x || lastY != y) {
            lastX = x;
            lastY = y;
            HypNative.setStick(lastX, lastY);
        }
        invalidate();
    }

    void releaseInputs() {
        pad.reset();
        publish();
    }

    @Override public void onWindowFocusChanged(boolean focused) {
        super.onWindowFocusChanged(focused);
        if (!focused) releaseInputs();
    }

    @Override public boolean onTouchEvent(MotionEvent e) {
        int idx = e.getActionIndex();
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN:
            case MotionEvent.ACTION_POINTER_DOWN: {
                int action = pad.down(e.getPointerId(idx), (e.getX(idx) - originX) / unit,
                                      (e.getY(idx) - originY) / unit);
                // Opening a modal with a second finger would cut off an active recording.
                if (action != 0 && (pad.buttons() & HypNative.Z) == 0) {
                    buzz();
                    if (action == WORDS) {
                        releaseInputs();
                        activity.showWords();
                    } else if (action == HIDE) {
                        pad.show(!pad.hidden, false);
                        prefs.edit().putBoolean("hidden", pad.hidden).apply();
                    } else {
                        if (action == MORE) status = updateStatus();
                        pad.show(false, action == MORE);
                    }
                }
                break;
            }
            case MotionEvent.ACTION_MOVE:
                for (int i = 0; i < e.getPointerCount(); i++) {
                    pad.move(e.getPointerId(i), (e.getX(i) - originX) / unit,
                             (e.getY(i) - originY) / unit);
                }
                break;
            case MotionEvent.ACTION_POINTER_UP:
                pad.up(e.getPointerId(idx));
                break;
            case MotionEvent.ACTION_UP:
            case MotionEvent.ACTION_CANCEL:
                pad.reset();
                break;
        }
        publish();
        return true;
    }

    private void buzz() {
        if (vibrator != null && vibrator.hasVibrator()) {
            vibrator.vibrate(VibrationEffect.createOneShot(12, 60));
        }
    }

    private void pill(Canvas c, float x, float y, float w, float h, int color, int border) {
        rect.set(x - w / 2, y - h / 2, x + w / 2, y + h / 2);
        fill.setColor(color);
        c.drawRoundRect(rect, h / 2, h / 2, fill);
        line.setColor(border);
        line.setStrokeWidth(1.4f);
        c.drawRoundRect(rect, h / 2, h / 2, line);
    }

    private void label(Canvas c, String s, float x, float y, float size, int color) {
        text.setTextSize(size);
        text.setColor(color);
        c.drawText(s, x, y - (text.ascent() + text.descent()) / 2, text);
    }

    private static final int[] DIRECTIONS = { HypNative.CU, HypNative.CR, HypNative.CD, HypNative.CL };

    private void drawPad(Canvas c, Key k) {
        float r = k.w / 2;
        int gold = k.code == CAMERA ? 0xffffd357 : 0xffbfd5ef;
        pill(c, k.x, k.y, k.w, k.h, 0xef172336, gold);
        c.save();
        c.translate(k.x, k.y);
        boolean compact = !pad.rails && !pad.menu;
        for (int i = 0; i < 4; i++) {
            int dir = DIRECTIONS[i];
            boolean on = (k.bits & (k.code == CAMERA ? dir : dir << 8)) != 0;
            if (on || !compact) {
                fill.setColor(on ? gold : k.code == CAMERA ? 0xff574b30 : 0xff455873);
                c.drawArc(-r + 4, -r + 4, r - 4, r - 4, -129, 78, true, fill);
            }
            label(c, "▲", 0, -r * .68f, r * .32f, on ? 0xff172336 : gold);
            c.rotate(90);
        }
        c.restore();
        pill(c, k.x, k.y, r * .70f, r * .70f, gold, 0xff172336);
        label(c, k.label, k.x, k.y, r * .44f, 0xff172336);
    }

    private void drawKey(Canvas c, Key k) {
        if (k.code == CAMERA || k.code == DPAD) {
            drawPad(c, k);
            return;
        }
        boolean pressed = k.pointer >= 0;
        int color = 0xdf263a55, border = 0xff67819f, ink = Color.WHITE;
        float size = 16, offset = 0;
        switch (k.code) {
            case HypNative.Z:
                color = pressed ? 0xffffa52e : 0xffffd34b;
                border = 0xffffed98;
                ink = 0xff162339;
                size = 19;
                offset = 13;
                break;
            case HypNative.A:
            case HypNative.B:
                color = k.code == HypNative.A ? 0xe43b73ea : 0xe4108977;
                border = k.code == HypNative.A ? 0xffa2ceff : 0xff89ebd1;
                size = k.w * .42f;
                break;
            case HypNative.R:
                if (!pad.menu) offset = 13;
                break;
            case CLOSE: size = 25; break;
        }
        if (pressed) {
            border = Color.WHITE;
            if (k.code != HypNative.Z) color = 0xff516f9a;
        }
        pill(c, k.x, k.y, k.w, k.h, color, border);
        if (offset != 0) {
            float x = k.x - 23, y = k.y;
            line.setColor(ink);
            line.setStrokeWidth(2);
            if (k.code == HypNative.Z) {
                c.drawRoundRect(x - 4, y - 11, x + 4, y + 2, 4, 4, line);
                c.drawArc(x - 8, y - 9, x + 8, y + 7, 0, 180, false, line);
                c.drawLine(x, y + 7, x, y + 11, line);
                c.drawLine(x - 5, y + 11, x + 5, y + 11, line);
            } else {
                c.drawOval(x - 10, y - 6.5f, x + 10, y + 6.5f, line);
                c.drawCircle(x, y, 2.5f, line);
            }
        }
        label(c, k.label, k.x + offset, k.y, size, ink);
    }

    private void drawStick(Canvas c) {
        boolean idle = !pad.rails && !pad.hasStick();
        float x = idle ? 64 : pad.baseX, y = idle ? pad.height * .69f : pad.baseY;
        float r = idle ? 32 : pad.radius;
        pill(c, x, y, r * 2, r * 2, pad.rails ? 0xff0d1728 : 0x5017263c, idle ? 0x70becde4 : 0xff6583a7);
        if (idle) {
            fill.setColor(0x80e1eeff);
            c.drawCircle(x, y, 10, fill);
        } else {
            line.setColor(0xff334c69);
            c.drawCircle(x, y, r * .82f, line);
            pill(c, x + r * pad.stickX, y - r * pad.stickY, r * .9f, r * .9f,
                 pad.hasStick() ? 0xff7097bf : 0xff405875, 0xff87a1c0);
        }
    }

    private void feedback(Canvas c) {
        long now = SystemClock.uptimeMillis();
        if (now >= fadeAt + FADE_MS) heard = "";
        boolean listening = heard.isEmpty() && (lastBits & HypNative.Z) != 0;
        if (!listening && heard.isEmpty()) return;

        String msg = heard;
        boolean warning = false;
        if (listening) {
            msg = micStatus == 1 ? "Listening…" : micStatus == 0 ? "Loading voice…"
                : micStatus == 2 ? "Use Words" : "Check microphone";
            warning = micStatus >= 2;
        } else if (msg.startsWith("?") || msg.equals("(nothing)")) {
            msg = "Try again";
            warning = true;
        } else if (msg.startsWith("(") && msg.endsWith(")")) {
            msg = msg.substring(1, msg.length() - 1);
            warning = true;
        }

        // Anchor to the actual Talk hitbox. With a controller and the overlay
        // hidden, use the bottom center instead. The label never handles touches.
        float right = pad.width - 12, y = pad.height - 32;
        for (Key key : pad.keys) {
            if (key.code == HypNative.Z) {
                right = key.x - key.w / 2 - 12;
                y = key.y;
                break;
            }
        }
        int alpha = listening ? 255 : (int)Math.min(255, (fadeAt + FADE_MS - now) * 255 / FADE_MS);
        if (!listening && now >= fadeAt) postInvalidateOnAnimation();
        int accent = warning ? 0xffffac85 : 0xffffd357;
        banner.setTextSize(pad.tablet ? 19 : 16);
        float available = Math.max(80, Math.min(262, right - 176));
        if (banner.measureText(msg) > available)
            banner.setTextSize(banner.getTextSize() * available / banner.measureText(msg));
        float w = banner.measureText(msg) + 50;
        float x = pad.hidden ? pad.width / 2 : right - w / 2;
        float icon = x - w / 2 + 20;
        pill(c, x, y, w, pad.tablet ? 42 : 36, (alpha * 93 / 100 << 24) | 0x102036,
             (alpha << 24) | (accent & 0xffffff));
        fill.setColor(accent);
        fill.setAlpha(alpha);
        for (int i = -1; i <= 1; i++) {
            float bar = i == 0 ? 8 : 4;
            float dx = icon + i * 5;
            c.drawRoundRect(dx - 1.5f, y - bar, dx + 1.5f, y + bar, 1.5f, 1.5f, fill);
        }
        banner.setColor(warning || listening ? accent : Color.WHITE);
        banner.setAlpha(alpha);
        c.drawText(msg, x + 10, y - (banner.descent() + banner.ascent()) / 2, banner);
    }

    @Override protected void onDraw(Canvas c) {
        if (pad.width == 0) return;
        c.save();
        c.translate(originX, originY);
        c.scale(unit, unit);
        if (pad.menu) {
            c.drawColor(0x77071322);
            float x = pad.width / 2, y = pad.height / 2;
            fill.setColor(0xff142339);
            c.drawRoundRect(x - PANEL_W / 2, y - PANEL_H / 2, x + PANEL_W / 2, y + PANEL_H / 2, 24, 24, fill);
            label(c, "Extra controls", x, y - 114, 19, Color.WHITE);
            label(c, status, x, y - 89, 14, 0xffb6c9de);
        } else if (!pad.hidden) {
            if (pad.rails) {
                fill.setColor(0xff162337);
                c.drawRect(-originX / unit, -originY / unit, pad.leftBar, getHeight() / unit, fill);
                c.drawRect(pad.width - pad.rightBar, -originY / unit, getWidth() / unit, getHeight() / unit, fill);
            }
            drawStick(c);
        }
        for (Key k : pad.keys) drawKey(c, k);
        if (!pad.menu) feedback(c);
        c.restore();
    }
}
