// GLideN64's common plugin code handles the emulated registers, RSP and VI.
// Only the host services normally supplied by Mupen64Plus live here.
#include "PluginAPI.h"
#include "mupenplus/GLideN64_mupenplus.h"
#include "Config.h"
#include "DisplayWindow.h"
#include "Graphics/OpenGLContext/GLFunctions.h"
#include "Graphics/OpenGLContext/ThreadedOpenGl/opengl_Wrapper.h"
#include "GBI.h"
#include "MemoryStatus.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cwchar>
#include <filesystem>
#include <fstream>
#include <sstream>
#include "RSP.h"

// Upstream's optional threaded wrapper references these host entry points.
// The standalone DisplayWindow presents directly on the graphics thread.
ptr_VidExt_Init CoreVideo_Init = nullptr;
ptr_VidExt_Quit CoreVideo_Quit = nullptr;
ptr_VidExt_SetVideoMode CoreVideo_SetVideoMode = nullptr;
ptr_VidExt_SetVideoModeWithRate CoreVideo_SetVideoModeWithRate = nullptr;
ptr_VidExt_GL_SetAttribute CoreVideo_GL_SetAttribute = nullptr;
ptr_VidExt_GL_GetAttribute CoreVideo_GL_GetAttribute = nullptr;
ptr_VidExt_GL_SwapBuffers CoreVideo_GL_SwapBuffers = nullptr;

Config config;

// Scenery loads reuse depth-buffer memory for compressed input. GLideN64
// still mirrors fill rectangles into RDRAM with both copy options disabled.
// Keep clears on the GPU so a queued frame cannot overwrite a pending load.
bool isMemoryWritable(void*, size_t) {
    return false;
}

// Seed GLideN64's v5 combiner list on a cold install. These are RDP mux
// values with GLideN64's mode bits, traced on the US title screen and
// motions 46-51. The driver builds its own binaries before gameplay.
// Never replace a cache that already includes the player's other scenes.
static void seedCombiners() {
    static constexpr uint64_t keys[] = {
        // Startup and title screen
        0x3dfffffffffcf279ULL,
        0x3ffffffffffe793cULL,
        0x39fffffffffdf6fbULL,
        0x19ffffffffffffffULL,
        0x39ff97ffff2cfe7fULL,
        0x3afffeacf0fe7838ULL,
        0x3a127eacf0fff838ULL,
        0x3a127eacf0fff238ULL,
        0x3aff99fffffe7e38ULL,
        0x3a30feac40fe7838ULL,
        0x39119623ff2fffffULL,
        // Talking and electric attacks
        0x3a127e03ff0ff3ffULL,
        0x3afffe03ff0df3ffULL,
        0x3aff97fffffcfe38ULL,
        0x3a3417ff4ffe7e38ULL,
        0x3a3099ff4ffe7e38ULL,
        0x3affb3fffffdfe38ULL,
        0x3affb3fffffcfe38ULL,
        0x3a30b3ff4ffe7e38ULL
    };
    const char* home = std::getenv("HOME");
    if (!home) return;
    const auto folder = std::filesystem::path(home) / "shaders";
    std::error_code ec;
    std::filesystem::create_directories(folder, ec);
    if (ec) return;
    // Match glsl_ShaderStorage.cpp::getStorageFileName in the pinned release.
    std::ostringstream name;
    name << "GLideN64." << std::hex << uint32_t(std::hash<std::string>{}(RSP.romname)) << ".GLES.keys";
    const auto path = folder / name.str();
    if (std::filesystem::exists(path, ec) || ec) return;
    const auto tmp = path.string() + ".tmp";
    std::ofstream out(tmp);
    out << std::hex << 5 << '\n' << std::size(keys) << '\n';
    for (auto key : keys) out << key << '\n';
    out.close();
    if (out) std::filesystem::rename(tmp, path, ec);
}

void Config_LoadConfig() {
    config.resetToDefaults();
    config.video.threadedVideo = 0;
    config.video.asyncShaderCompilation = 0;
    config.generalEmulation.enableShadersStorage = 1;
    seedCombiners();
    config.generalEmulation.enableDitheringQuantization = 0;
    auto& fb = config.frameBufferEmulation;
    fb.enable = 1;
    fb.copyToRDRAM = Config::ctDisable;
    fb.copyDepthToRDRAM = Config::cdDisable;
    // ultramodern queues VI updates independently from the display lists.
    // Do not present the same buffer again on every retrace.
    fb.bufferSwapMode = Config::bsOnVIOriginChange;
    fb.nativeResFactor = 2;
    fb.enableOverscan = 1;
    // The NTSC VI origin is one scanline below the framebuffer base.
    fb.overscanNTSC = {20, 21, 19, 22};
    config.validate();
}

int PluginAPI::InitiateGFX(const GFX_INFO& info) {
    _initiateGFX(info);
    return 1;
}

void PluginAPI::GetUserDataPath(wchar_t* path) {
    const char* home = std::getenv("HOME");
    std::mbstowcs(path, home ? home : ".", PLUGIN_PATH_SIZE - 1);
    path[PLUGIN_PATH_SIZE - 1] = 0;
}
void PluginAPI::GetUserCachePath(wchar_t* path) { GetUserDataPath(path); }
void PluginAPI::FindPluginPath(wchar_t* path) { GetUserDataPath(path); }

class GameWindow final : public DisplayWindow {
public:
    void size(u32 w, u32 h) {
        m_screenWidth = w;
        m_screenHeight = h;
        const double scale = std::min(w / 279.0, h / 199.0);
        m_width = std::lround(279 * scale);
        m_height = std::lround(199 * scale);
    }
    void (*present)() = nullptr;

private:
    bool _start() override {
        opengl::FunctionWrapper::setThreadedMode(0);
        initGLFunctions();
        return true;
    }
    void _swapBuffers() override { present(); }
    graphics::ObjectHandle _getDefaultFramebuffer() override { return graphics::ObjectHandle(0); }
    bool _resizeWindow() override { size(m_resizeWidth, m_resizeHeight); return true; }
    void _stop() override {}
    void _restart() override {}
    void _changeWindow() override {}
    void _saveScreenshot() override {}
    void _saveBufferContent(graphics::ObjectHandle, CachedTexture*) override {}
    void _readScreen(void**, long*, long*) override {}
    void _readScreen2(void*, int*, int*, int) override {}
};

DisplayWindow& DisplayWindow::get() {
    static GameWindow window;
    return window;
}

bool glideOpen(const GFX_INFO& info, int width, int height, void (*swap)()) {
    auto& window = static_cast<GameWindow&>(dwnd());
    window.size(width, height);
    window.present = swap;
    return api().InitiateGFX(info) && api().RomOpen();
}

void glideResize(int w, int h) { dwnd().setWindowSize(w, h); }
void glideDraw() {
    api().ProcessDList();
    static unsigned seen = 0;
    const int type = GBI.getMicrocodeType();
    if (type >= 0 && type < 32 && !(seen & (1u << type))) {
        std::printf("[glide] microcode %d (F3DAM=%d L3DEX2=%d)\n", type, F3DAM, L3DEX2);
        seen |= 1u << type;
    }
}
void glideUpdate() { api().UpdateScreen(); }
void glideClose() { api().RomClosed(); }
