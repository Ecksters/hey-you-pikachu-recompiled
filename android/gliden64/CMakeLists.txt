# Use upstream's renderer, RSP and VI. The game already supplies the
# emulated CPU, SDL window, input, audio and graphics thread.
include(FetchContent)
set(glide_revision a04081ad6a966a9413bea63a55f502e0dc98bb18)
FetchContent_Declare(gliden64
    URL https://codeload.github.com/gonetz/GLideN64/zip/${glide_revision}
    URL_HASH SHA256=d73efee8b5bb960ac749b9cd79a95d6262d372fab51affd4cb32142d71e0bc13)
FetchContent_MakeAvailable(gliden64)
set(src "${gliden64_SOURCE_DIR}/src")

# Reuse the common source list without the desktop build, configuration UI,
# texture packs, OSD fonts or the Mupen64Plus dynamic plugin entry point.
file(READ "${src}/CMakeLists.txt" upstream)
string(REGEX MATCH "set\\(GLideN64_SOURCES([^)]*)\\)" block "${upstream}")
if(NOT block)
    message(FATAL_ERROR "Missing GLideN64 core source list")
endif()
string(REGEX MATCHALL "[A-Za-z0-9_./]+\\.cpp" sources "${CMAKE_MATCH_1}")
list(REMOVE_ITEM sources Log.cpp TextDrawer.cpp CRC32.cpp 3DMath.cpp RSP_LoadMatrix.cpp)
list(APPEND sources
    Log_android.cpp TxFilterStub.cpp TextDrawerStub.cpp
    Neon/3DMathNeon.cpp Neon/gSPNeon.cpp Neon/RSP_LoadMatrixNeon.cpp Neon/CRC_OPT_NEON.cpp
    Graphics/OpenGLContext/opengl_ColorBufferReaderWithEGLImage.cpp
    Graphics/OpenGLContext/GraphicBuffer/PrivateApi/GraphicBuffer.cpp
    Graphics/OpenGLContext/GraphicBuffer/PrivateApi/libhardware.cpp
    Graphics/OpenGLContext/GraphicBuffer/PublicApi/android_hardware_buffer_compat.cpp
    Graphics/OpenGLContext/GraphicBuffer/GraphicBufferWrapper.cpp
    mupenplus/MemoryStatus_mupenplus.cpp osal/osal_files_unix.c osal/osal_keys_unix.c)
list(TRANSFORM sources PREPEND "${src}/")
file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/Revision.h" "#define PLUGIN_REVISION \"${glide_revision}\"\n")
configure_file("${gliden64_SOURCE_DIR}/LICENSE" "${CMAKE_CURRENT_BINARY_DIR}/LICENSE-GLideN64.txt" COPYONLY)
add_library(hyp_glide STATIC host.cpp ${sources})
set_target_properties(hyp_glide PROPERTIES CXX_STANDARD 17 CXX_EXTENSIONS ON
    CXX_VISIBILITY_PRESET hidden VISIBILITY_INLINES_HIDDEN ON)
target_compile_options(hyp_glide PRIVATE -ffunction-sections -fdata-sections)
target_include_directories(hyp_glide INTERFACE "${src}/inc")
target_include_directories(hyp_glide PRIVATE "${src}" "${src}/inc" "${src}/osal" "${CMAKE_CURRENT_BINARY_DIR}")
target_compile_definitions(hyp_glide PRIVATE OS_ANDROID EGL EGL_EGLEXT_PROTOTYPES MUPENPLUSAPI TXFILTER_LIB __NEON_OPT __VEC4_OPT)
target_link_libraries(hyp_glide PRIVATE GLESv3 EGL android log dl)
