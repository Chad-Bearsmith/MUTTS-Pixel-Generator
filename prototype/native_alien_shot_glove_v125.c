#include "native_firearm_atlas.h"

/* A zero copy queries the unmodified glove before the builder clones it. */
__attribute__((export_name("mutts_alien_shot_glove")))
int mutts_alien_shot_glove(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 24 > limit ||
        !named((const uint16_t *)(uintptr_t)(key + 12),
               *(const u32 *)(uintptr_t)(key + 8), "Alien", 5) ||
        !atlas(source, limit)) return 0;
    if (copy && (!atlas(copy, limit) ||
        ((uint64_t)copy < (uint64_t)source + BYTES && (uint64_t)source < (uint64_t)copy + BYTES))) return 0;
    const u32 *art = (const u32 *)(uintptr_t)(source + 16);
    u32 *dest = (u32 *)(uintptr_t)((copy ? copy : source) + 16);
    if (!matches(art, dest, 608, 0, 0xc5bc9461u)) return 0;
    if (copy) {
        for (int y = 50; y <= 51; ++y) {
            unsigned i = index_at(608, 0, 35, y);
            dest[i] = art[i + 1];
            dest[i + 1] = art[i + 2];
            dest[i + 2] = 0;
        }
    }
    return 1;
}
