// Android OpenGL ES fallback for the existing ultramodern graphics thread.
#include "hyp_render.h"
#include <SDL.h>
#include <SDL_syswm.h>
#include <EGL/egl.h>
#include <GLES3/gl3.h>
#include <m64p_plugin.h>
#include <atomic>
#include <chrono>
#include <cstdlib>
#include "hyp_trace.h"
#include <cstdio>
#include <cstring>

bool glideOpen(const GFX_INFO&, int, int, void (*)());
void glideDraw();
void glideResize(int, int);
void glideUpdate();
void glideClose();

namespace hyp::renderer {
namespace {
using namespace ultramodern::renderer;
std::atomic<bool> surfaceLost{false};
std::atomic<bool> suspended{false};

// GLideN64 has one DisplayWindow per process. EGL calls stay on this thread.
void swap() {
    if (hyp_trace_enabled()) {
        using Clock = std::chrono::steady_clock;
        static auto last = Clock::now();
        const auto now = Clock::now();
        const auto gap = std::chrono::duration_cast<std::chrono::milliseconds>(now - last).count();
        last = now;
        if (gap >= 50) std::printf("[glide] presentation gap %lld ms\n", (long long)gap);
    }
    if (!eglSwapBuffers(eglGetCurrentDisplay(), eglGetCurrentSurface(EGL_DRAW))) {
        std::printf("[glide] swap failed: 0x%x\n", eglGetError());
        surfaceLost = true;
    }
}

class GlideContext final : public RendererContext {
    SDL_Window* window;
    EGLDisplay display = EGL_NO_DISPLAY;
    EGLConfig format{};
    EGLSurface surface = EGL_NO_SURFACE;
    EGLContext context = EGL_NO_CONTEXT;
    EGLint width = 0, height = 0;
    bool opened = false;
    alignas(8) uint8_t dmem[4096]{}, imem[4096]{}, header[64]{};
    unsigned int mi{}, dp[8]{};

    bool bind() {
        if (surfaceLost.exchange(false) && surface != EGL_NO_SURFACE) {
            eglMakeCurrent(display, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT);
            eglDestroySurface(display, surface);
            surface = EGL_NO_SURFACE;
        }
        if (suspended) return false;
        if (surface == EGL_NO_SURFACE) {
            SDL_SysWMinfo info{};
            SDL_VERSION(&info.version);
            if (!SDL_GetWindowWMInfo(window, &info) || !info.info.android.window) return false;
            surface = eglCreateWindowSurface(display, format, info.info.android.window, nullptr);
            if (surface == EGL_NO_SURFACE) return false;
            if (!eglMakeCurrent(display, surface, surface, context)) {
                surfaceLost = true;
                return false;
            }
            eglSwapInterval(display, 0);
            std::printf("[glide] EGL surface attached\n");
        }
        EGLint w, h;
        if (!eglQuerySurface(display, surface, EGL_WIDTH, &w) ||
            !eglQuerySurface(display, surface, EGL_HEIGHT, &h) || w <= 0 || h <= 0) return false;
        if (width != w || height != h) {
            width = w;
            height = h;
            if (opened) glideResize(w, h);
        }
        return true;
    }

    bool initialize(uint8_t* ram) {
        display = eglGetDisplay(EGL_DEFAULT_DISPLAY);
        if (display == EGL_NO_DISPLAY || !eglInitialize(display, nullptr, nullptr)) return false;
        const EGLint attrs[] = {
            EGL_SURFACE_TYPE, EGL_WINDOW_BIT, EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT,
            EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8, EGL_ALPHA_SIZE, 8,
            EGL_DEPTH_SIZE, 16, EGL_NONE
        };
        EGLint count;
        if (!eglChooseConfig(display, attrs, &format, 1, &count) || !count) return false;
        const EGLint version[] = {EGL_CONTEXT_CLIENT_VERSION, 3, EGL_NONE};
        context = eglCreateContext(display, format, EGL_NO_CONTEXT, version);
        if (context == EGL_NO_CONTEXT || !bind()) return false;
        std::printf("[glide] GLideN64 %s / %s, %dx%d\n",
                    glGetString(GL_VERSION), glGetString(GL_RENDERER), width, height);

        // The plugin expects the title and region in word-swapped N64 layout.
        constexpr char title[] = "hey you, pikachu";
        for (int i = 0; i < 20; ++i) header[(32+i)^3] = i < sizeof(title)-1 ? title[i] : ' ';
        header[0x3e^3] = 'E';
        GFX_INFO g{};
        g.HEADER = header;
        g.DMEM = dmem;
        g.IMEM = imem;
        g.RDRAM = ram;
        g.MI_INTR_REG = &mi;
        g.DPC_START_REG = &dp[0];
        g.DPC_END_REG = &dp[1];
        g.DPC_CURRENT_REG = &dp[2];
        g.DPC_STATUS_REG = &dp[3];
        g.DPC_CLOCK_REG = &dp[4];
        g.DPC_BUFBUSY_REG = &dp[5];
        g.DPC_PIPEBUSY_REG = &dp[6];
        g.DPC_TMEM_REG = &dp[7];
        g.CheckInterrupts = [] {}; // ultramodern sends SP/DP events around send_dl.
        auto* vi = get_vi_regs();
        g.VI_STATUS_REG = &vi->VI_STATUS_REG;
        g.VI_ORIGIN_REG = &vi->VI_ORIGIN_REG;
        g.VI_WIDTH_REG = &vi->VI_WIDTH_REG;
        g.VI_INTR_REG = &vi->VI_INTR_REG;
        g.VI_V_CURRENT_LINE_REG = &vi->VI_V_CURRENT_LINE_REG;
        g.VI_TIMING_REG = &vi->VI_TIMING_REG;
        g.VI_V_SYNC_REG = &vi->VI_V_SYNC_REG;
        g.VI_H_SYNC_REG = &vi->VI_H_SYNC_REG;
        g.VI_LEAP_REG = &vi->VI_LEAP_REG;
        g.VI_H_START_REG = &vi->VI_H_START_REG;
        g.VI_V_START_REG = &vi->VI_V_START_REG;
        g.VI_V_BURST_REG = &vi->VI_V_BURST_REG;
        g.VI_X_SCALE_REG = &vi->VI_X_SCALE_REG;
        g.VI_Y_SCALE_REG = &vi->VI_Y_SCALE_REG;
        return glideOpen(g, width, height, swap);
    }

public:
    GlideContext(uint8_t* ram, SDL_Window* w) : window(w) {
        chosen_api = GraphicsApi::Auto; // ultramodern has no GLES enum
        opened = initialize(ram);
        setup_result = opened ? SetupResult::Success : SetupResult::GraphicsDeviceNotFound;
        if (!opened) std::printf("[glide] Initialization failed, EGL 0x%x\n", eglGetError());
    }
    ~GlideContext() override { shutdown(); }
    bool valid() override { return opened; }
    void send_dl(const OSTask* task) override {
        if (!bind()) return;
        // libultra places the task at DMEM 0xfc0. The HLE reads physical addresses.
        static_assert(sizeof(OSTask) == 64);
        auto physical = task->t;
        physical.ucode &= 0x3ffffff;
        physical.ucode_data &= 0x3ffffff;
        physical.data_ptr &= 0x3ffffff;
        std::memcpy(dmem + 0xfc0, &physical, sizeof(physical));
        glideDraw();
    }
    void update_screen() override {
        if (bind()) glideUpdate();
        static uint32_t vi = 0;
        if (++vi % 120 == 0 && hyp_trace_enabled())
            std::printf("[glide] VI=%u, origin=%08x\n", vi, get_vi_regs()->VI_ORIGIN_REG);
    }
    bool update_config(const GraphicsConfig&, const GraphicsConfig&) override { return false; }
    void enable_instant_present() override {}
    uint32_t get_display_framerate() const override { return 60; }
    float get_resolution_scale() const override { return 2.0f; }
    void shutdown() override {
        if (display == EGL_NO_DISPLAY) return;
        if (opened) glideClose();
        opened = false;
        eglMakeCurrent(display, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT);
        if (surface != EGL_NO_SURFACE) eglDestroySurface(display, surface);
        if (context != EGL_NO_CONTEXT) eglDestroyContext(display, context);
        eglTerminate(display);
        display = EGL_NO_DISPLAY;
    }
};
}

void set_glide_paused(bool paused) {
    suspended = paused;
    if (paused) surfaceLost = true;
}
std::unique_ptr<ultramodern::renderer::RendererContext> create_glide_context(uint8_t* ram, SDL_Window* w) {
    return std::make_unique<GlideContext>(ram, w);
}
}
