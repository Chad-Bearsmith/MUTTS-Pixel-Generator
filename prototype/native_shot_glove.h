#pragma once
#include "native_firearm_atlas.h"

/* A zero copy queries the glove before the builder clones it. */
INLINE int align_shot_glove(u32 source, u32 copy, uint64_t limit) {
    if (!atlas(source, limit)) return 0;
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
