// The executable contains a symbol map and OS replacements. Game instructions
// only enter the live recompiler after the runtime validates the player's ROM.
#include <array>
#include <cstdio>
#include <cstring>
#include <sstream>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#endif
#include "rabbitizer.hpp"
#include "recompiler/live_recompiler.h"
#include "librecomp/game.hpp"
#include "librecomp/overlays.hpp"
#include "hyp_extra_decls.h"
#include "hyp_game.h"

namespace {
struct Segment { uint32_t rom, ram, size; };
struct Symbol { uint16_t section; uint32_t address, size; recomp_func_t* host; };
#include "runtime_layout.inc"

constexpr size_t count = std::size(symbols);
constexpr size_t num_sections = std::size(segments);
std::array<SectionTableEntry, num_sections> tables{};
std::array<std::vector<FuncEntry>, num_sections> entries;
N64Recomp::LiveGeneratorOutput program;
int overlay_indices[] = {-1};

void dispatch(uint8_t* ram, recomp_context* ctx, size_t index) {
    const auto& s = symbols[index];
    if (s.host) return s.host(ram, ctx);
    switch (s.address) {
        case 0x800135C0: return hyp_on_overlay_load(ram, ctx);
        case 0x80037B1C: return hyp_trace_dma(ram, ctx);
        case 0x8002D010: return hyp_trace_decompress(ram, ctx);
        case 0x80033A70: return hyp_trace_stage_load(ram, ctx);
        case 0x80003938: return hyp_trace_save_request(ram, ctx);
        // LiveRecomp has function boundary hooks. Run the debug tick at entry
        // to the same game-thread frame function used by the static build.
        case 0x8000BB8C: return hyp_force_save_check(ram, ctx);
        case 0x8000E914:
            if (!hyp_trace_motion(ram, ctx)) program.functions[count](ram, ctx);
            return;
    }
}

bool hook(uint32_t address) {
    switch (address) {
        case 0x800135C0: case 0x80037B1C: case 0x8002D010: case 0x80033A70:
        case 0x80003938: case 0x8000BB8C: case 0x8000E914: return true;
        default: return false;
    }
}
}

gpr get_entrypoint_address() { return (gpr)(int32_t)0x80000400u; }
extern "C" void recomp_entrypoint(uint8_t* ram, recomp_context* ctx) {
    program.functions[0](ram, ctx);
}

// The motion player and save diagnostics use these resident entry points.
#define GAME_CALL(name, addr) extern "C" void name(uint8_t* ram, recomp_context* ctx) { \
    get_function(static_cast<int32_t>(addr))(ram, ctx); \
}
GAME_CALL(func_800120AC, 0x800120AC)
GAME_CALL(func_8000F404, 0x8000F404)
GAME_CALL(func_80008DE8, 0x80008DE8)
GAME_CALL(func_80032D44, 0x80032D44)
#undef GAME_CALL

bool hyp::register_overlays() {
    const auto image = recomp::get_rom();
    if (image.size() != 0x1000000 || image[0] != 0x80) return false;
    // Match the CLI decoder. The live backend expects canonical branch opcodes.
    RabbitizerConfig_Cfg.pseudos.pseudoMove = false;
    RabbitizerConfig_Cfg.pseudos.pseudoBeqz = false;
    RabbitizerConfig_Cfg.pseudos.pseudoBnez = false;
    RabbitizerConfig_Cfg.pseudos.pseudoNot = false;
    RabbitizerConfig_Cfg.pseudos.pseudoBal = false;
    N64Recomp::Context context{};
    context.rom.assign(image.begin(), image.end());
    context.trace_mode = false;
    context.sections.resize(num_sections);
    context.section_functions.resize(num_sections);
    for (size_t i = 0; i < num_sections; ++i) {
        auto& section = context.sections[i];
        const auto& seg = segments[i];
        section.ram_addr = seg.ram;
        section.rom_addr = seg.rom;
        section.size = seg.size;
        section.executable = true;
        section.name = std::to_string(i);
        tables[i] = {seg.rom, seg.ram, seg.size, nullptr, 0, nullptr, 0, i};
    }
    N64Recomp::LiveGeneratorInputs inputs{
        .cop0_status_write = cop0_status_write, .cop0_status_read = cop0_status_read,
        .switch_error = switch_error, .do_break = do_break, .get_function = get_function,
        .pause_self = pause_self, .run_hook = dispatch
    };
    size_t motion = count;
    for (size_t i = 0; i < count; ++i) {
        const auto& s = symbols[i];
        auto& seg = context.sections[s.section];
        uint32_t offset = seg.rom_addr + s.address - seg.ram_addr;
        if (offset > image.size() || s.size > image.size() - offset) return false;
        std::vector<uint32_t> words(s.size / 4);
        std::memcpy(words.data(), image.data() + offset, s.size);
        context.functions_by_vram[s.address].push_back(i);
        context.section_functions[s.section].push_back(i);
        seg.function_addrs.push_back(s.address);
        context.functions.emplace_back(s.address, offset, std::move(words), "fn_" + std::to_string(i), s.section);
        if (s.host || hook(s.address)) inputs.entry_func_hooks.emplace(i, i);
        if (s.address == 0x8000E914) motion = i;
    }
    if (motion == count) return false;
    // A conditional entry hook can replace a motion. Keep its original body
    // separate, so the callback can run it without re-entering the hook.
    context.functions.push_back(context.functions[motion]);
    N64Recomp::LiveGenerator gen(context.functions.size(), inputs);
    std::vector<std::vector<uint32_t>> statics(num_sections);
    for (size_t i = 0; i < context.functions.size(); ++i) {
        if (i < count && (symbols[i].host || i == motion)) {
            gen.emit_function_start(context.functions[i].name, i);
            gen.emit_return(context, i);
            gen.emit_function_end();
            continue;
        }
        std::ostringstream unused;
        if (!N64Recomp::recompile_function_live(gen, context, i, unused, statics, false)) {
            std::fprintf(stderr, "Live compilation failed at %08X\n", context.functions[i].vram);
            return false;
        }
    }
    program = gen.finish();
    if (!program.good || !program.code || program.functions.size() != count + 1) return false;
    for (size_t i = 0; i < count; ++i) {
        const auto& s = symbols[i];
        if (!program.functions[i]) return false;
        entries[s.section].push_back({s.host ? s.host : program.functions[i],
            s.address - segments[s.section].ram, s.host ? 0u : s.size});
    }
    for (size_t i = 0; i < num_sections; ++i) {
        tables[i].funcs = entries[i].data();
        tables[i].num_funcs = entries[i].size();
    }
    recomp::overlays::register_overlays({tables.data(), num_sections, num_sections}, {overlay_indices, 1});
    std::printf("[rom] built %zu slots in %zu sections locally (%zu native bytes)\n",
        count, num_sections, program.code_size);
    return true;
}
