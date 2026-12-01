#include "native_firearm_atlas.h"

/* Alpha fingerprints of the detached firearm tiles captured from the 23
   selectable items. RGB is deliberately taken from the selected swatch. */
INLINE int known_ready(u32 hash) {
    switch (hash) {
        case 0x63371d6b: /* 2-Shotgun */
        case 0x908e1051: /* 6-Machine Gun */
        case 0xa6f3ddad: /* 6-Mini Machine Gun */
        case 0x4651ac13: /* Aim Bolt */
        case 0xb94c7900: /* AK-47 */
        case 0x974316c2: /* Bazuka */
        case 0xebe75bbd: /* Bolt */
        case 0x0bde3f7a: /* Crossbow */
        case 0x7c0f7292: /* DLT-19 */
        case 0x52798587: /* E-11 */
        case 0xfbe149b1: /* HKG36 */
        case 0xc97f566c: /* Launcher */
        case 0x8d7c1d47: /* M-16 */
        case 0x6afc4527: /* Machine Gun */
        case 0x6a4a5271: /* Pistol */
        case 0xd55cdba8: /* Power Bazuka */
        case 0xe42c69f1: /* Revolver */
        case 0xdebebcbc: /* SAWN-OFF */
        case 0xa7e79534: /* Shotgun */
        case 0x902b6c43: /* Sniper1 */
        case 0xf6f5193b: /* Sniper2 */
        case 0xa6e1aac2: /* Stels Pistol */
        case 0xda663a37: /* SVD */
            return 1;
        default:
            return 0;
    }
}

__attribute__((export_name("mutts_shot_block")))
int mutts_shot_block(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 12 > limit ||
        !*(const u32 *)(uintptr_t)(key + 8) ||
        !atlas(source, limit) || !atlas(copy, limit) ||
        (source < copy ? copy - source : source - copy) < BYTES) return 0;
    const u32 *src = (const u32 *)(uintptr_t)(source + 16);
    u32 *dst = (u32 *)(uintptr_t)(copy + 16);
    enum { READY = 96, SHOT = 608, BLOCK = 736 };
    u32 hash = 2166136261u;
    for (int y = 0; y < TILE; ++y) {
        for (int x = 0; x < TILE; ++x) {
            unsigned i = index_at(READY, 0, x, y);
            if (src[i] != dst[i]) return 0;
            hash = (hash ^ (src[i] >> 24)) * 16777619u;
        }
    }
    if (!known_ready(hash)) return 0;
    unsigned filled = 0;
    for (int frame = 0; frame < 6; ++frame) {
        int top = frame < 4 ? SHOT : BLOCK;
        int left = TILE * (frame < 4 ? frame : frame - 4);
        u32 occupied = 0;
        for (int y = 0; y < TILE; ++y) {
            for (int x = 0; x < TILE; ++x) {
                unsigned i = index_at(top, left, x, y);
                occupied |= src[i] | dst[i];
            }
        }
        if (occupied >> 24) continue;
        for (int y = 0; y < TILE; ++y) {
            for (int x = 0; x < TILE; ++x) {
                u32 pixel = src[index_at(READY, 0, x, y)];
                if (pixel >> 24) dst[index_at(top, left, x, y)] = pixel;
            }
        }
        ++filled;
    }
    return filled;
}
