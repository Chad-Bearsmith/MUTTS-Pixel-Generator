#include "native_firearm_atlas.h"

__attribute__((export_name("mutts_revolver_fire")))
int mutts_revolver_fire(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 12 > limit) return 0;
    u32 length = *(const u32 *)(uintptr_t)(key + 8);
    if ((uint64_t)key + 12 + 2ull * length > limit ||
        !named((const uint16_t *)(uintptr_t)(key + 12), length, "Revolver", 8))
        return 0;
    if (!atlas(source,limit) || !atlas(copy,limit) ||
        (source < copy ? copy - source : source - copy) < BYTES) return 0;
    const u32 *src = (const u32 *)(uintptr_t)(source + 16);
    u32 *dest = (u32 *)(uintptr_t)(copy + 16);
    enum { READY = 96, FIRE = 672 };
    if (!matches(src, dest, READY, 0, 0xe42c69f1u)) return 0;
    /* Verify both complete target tiles before writing either pose. */
    for (int y = 0; y < TILE; ++y) {
        for (int x = 0; x < 2*TILE; ++x) {
            unsigned i = index_at(FIRE, 0, x, y);
            if ((src[i] | dest[i]) >> 24) return 0;
        }
    }
    /* Preserve the live material and grip markers from Ready. The second
       pose recoils one texel left, as in 21 of the 22 authored peers. */
    for (int y = 48; y < 55; ++y) {
        for (int x = 30; x < 41; ++x) {
            u32 pixel = src[index_at(READY, 0, x, y)];
            if (pixel >> 24) {
                dest[index_at(FIRE, 0, x, y)] = pixel;
                dest[index_at(FIRE, TILE, x - 1, y)] = pixel;
            }
        }
    }
    return 1;
}
