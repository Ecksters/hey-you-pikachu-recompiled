// Interpret the audio task from the validated image. The port supplies the
// RSP instruction semantics, while the player's file supplies the program.
#include <array>
#include "librecomp/game.hpp"
#include "librecomp/rsp.hpp"
#include "librecomp/rsp_vu_impl.hpp"

namespace {
constexpr uint32_t start = 0x1080;
constexpr uint32_t text_offset = 0x60D20;
constexpr uint32_t text_size = 0xC60;
using Code = std::array<uint32_t, text_size / 4>;

Code read_text() {
    const auto rom = recomp::get_rom();
    Code code{};
    for (size_t i = 0; i < code.size(); ++i) {
        const auto* p = rom.data() + text_offset + 4 * i;
        code[i] = (uint32_t(p[0]) << 24) | (p[1] << 16) | (p[2] << 8) | p[3];
    }
    return code;
}

// librecomp specializes vector operations by element selector.
template<int E>
bool vector_op(RSP& rsp, uint32_t* r, uint32_t w) {
    const unsigned op = w >> 26, rs = (w >> 21) & 31, rt = (w >> 16) & 31;
    const unsigned rd = (w >> 11) & 31;
    auto& v = rsp.vpu.r;
    auto& t = v[rt];
    auto& s = v[rd];
    auto& d = v[(w >> 6) & 31];
    const int imm = int(w & 63) - int(w & 64);
    if (op == 0x32) {
        switch (rd) {
            case 1: rsp.LSV<E>(t, r[rs], imm); break;
            case 3: rsp.LDV<E>(t, r[rs], imm); break;
            case 4: rsp.LQV<E>(t, r[rs], imm); break;
            case 5: rsp.LRV<E>(t, r[rs], imm); break;
            default: return false;
        }
    } else if (op == 0x3A) {
        switch (rd) {
            case 1: rsp.SSV<E>(t, r[rs], imm); break;
            case 3: rsp.SDV<E>(t, r[rs], imm); break;
            case 4: rsp.SQV<E>(t, r[rs], imm); break;
            default: return false;
        }
    } else if (rs == 0) {
        rsp.MFC2<E>(r[rt], s);
    } else if (rs == 4) {
        rsp.MTC2<E>(r[rt], s);
    } else if (rs >= 16) {
        switch (w & 63) {
            case 0x00: rsp.VMULF<E>(d, s, t); break;
            case 0x04: rsp.VMUDL<E>(d, s, t); break;
            case 0x05: rsp.VMUDM<E>(d, s, t); break;
            case 0x06: rsp.VMUDN<E>(d, s, t); break;
            case 0x07: rsp.VMUDH<E>(d, s, t); break;
            case 0x08: rsp.VMACF<E>(d, s, t); break;
            case 0x0D: rsp.VMADM<E>(d, s, t); break;
            case 0x0E: rsp.VMADN<E>(d, s, t); break;
            case 0x0F: rsp.VMADH<E>(d, s, t); break;
            case 0x10: rsp.VADD<E>(d, s, t); break;
            case 0x11: rsp.VSUB<E>(d, s, t); break;
            case 0x14: rsp.VADDC<E>(d, s, t); break;
            case 0x1D: rsp.VSAR<E>(d, s); break;
            case 0x20: rsp.VLT<E>(d, s, t); break;
            case 0x23: rsp.VGE<E>(d, s, t); break;
            case 0x28: rsp.VAND<E>(d, s, t); break;
            case 0x2C: rsp.VXOR<E>(d, s, t); break;
            default: return false;
        }
    } else return false;
    return true;
}

constexpr decltype(&vector_op<0>) vectors[] = {
    vector_op<0>, vector_op<1>, vector_op<2>, vector_op<3>,
    vector_op<4>, vector_op<5>, vector_op<6>, vector_op<7>,
    vector_op<8>, vector_op<9>, vector_op<10>, vector_op<11>,
    vector_op<12>, vector_op<13>, vector_op<14>, vector_op<15>
};
}

RspExitReason n_aspMain(uint8_t* rdram, uint32_t) {
    static const Code text = read_text();
    RSP rsp{};
    uint32_t r[32]{};
    r[1] = 0xFC0; // rspboot passes the task descriptor in DMEM.
    uint32_t dma_mem_address = 0, dma_dram_address = 0;
    uint32_t pc = start, next = pc + 4;
    for (unsigned budget = 0; budget < 2000000; ++budget) {
        if (pc - start >= text_size || (pc & 3)) return RspExitReason::ImemOverrun;
        const uint32_t w = text[(pc - start) / 4];
        const unsigned op = w >> 26, rs = (w >> 21) & 31, rt = (w >> 16) & 31;
        const unsigned rd = (w >> 11) & 31, shift = (w >> 6) & 31;
        const int32_t imm = int16_t(w);
        const uint32_t target = pc + 4 + 4 * imm;
        // Branches change the instruction after the delay slot.
        pc = next;
        next += 4;
        r[0] = 0;
        switch (op) {
            case 0:
                switch (w & 63) {
                    case 0: r[rd] = r[rt] << shift; break;
                    case 2: r[rd] = r[rt] >> shift; break;
                    case 6: r[rd] = r[rt] >> (r[rs] & 31); break;
                    case 8: next = 0x1000 | (r[rs] & 0xFFF); break;
                    case 13: return RspExitReason::Broke;
                    case 32: case 33: r[rd] = r[rs] + r[rt]; break;
                    case 34: case 35: r[rd] = r[rs] - r[rt]; break;
                    default: return RspExitReason::Unsupported;
                }
                break;
            case 1:
                if (rt != 1) return RspExitReason::Unsupported;
                if (int32_t(r[rs]) >= 0) next = target;
                break;
            case 2: case 3:
                if (op == 3) r[31] = next;
                next = 0x1000 | ((w << 2) & 0xFFF);
                break;
            case 4: if (r[rs] == r[rt]) next = target; break;
            case 5: if (r[rs] != r[rt]) next = target; break;
            case 6: if (int32_t(r[rs]) <= 0) next = target; break;
            case 7: if (int32_t(r[rs]) > 0) next = target; break;
            case 8: case 9: r[rt] = r[rs] + imm; break;
            case 12: r[rt] = r[rs] & uint16_t(w); break;
            case 13: r[rt] = r[rs] | uint16_t(w); break;
            case 16:
                // Synchronous DMA means no busy or pending status bits.
                if (rs == 0) r[rt] = 0;
                else if (rs == 4) {
                    switch (rd) {
                        case 0: SET_DMA_MEM(r[rt]); break;
                        case 1: SET_DMA_DRAM(r[rt]); break;
                        case 2: DO_DMA_READ(r[rt]); break;
                        case 3: DO_DMA_WRITE(r[rt]); break;
                        case 4: case 7: break;
                        default: return RspExitReason::Unsupported;
                    }
                } else return RspExitReason::Unsupported;
                break;
            case 18: case 0x32: case 0x3A: {
                unsigned e = op == 18 && rs >= 16 ? rs & 15 : (w >> 7) & 15;
                if (!vectors[e](rsp, r, w)) return RspExitReason::Unsupported;
                break;
            }
            case 0x21: r[rt] = RSP_MEM_H_LOAD(imm, r[rs]); break;
            case 0x23: r[rt] = RSP_MEM_W_LOAD(imm, r[rs]); break;
            case 0x24: r[rt] = RSP_MEM_BU(imm, r[rs]); break;
            case 0x29: RSP_MEM_H_STORE(imm, r[rs], r[rt]); break;
            case 0x2B: RSP_MEM_W_STORE(imm, r[rs], r[rt]); break;
            default: return RspExitReason::Unsupported;
        }
    }
    return RspExitReason::Invalid;
}
