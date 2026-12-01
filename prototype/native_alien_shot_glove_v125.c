#include "native_shot_glove.h"

/* A zero copy queries the unmodified glove before the builder clones it. */
__attribute__((export_name("mutts_alien_shot_glove")))
int mutts_alien_shot_glove(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 24 > limit ||
        !named((const uint16_t *)(uintptr_t)(key + 12),
               *(const u32 *)(uintptr_t)(key + 8), "Alien", 5)) return 0;
    return align_shot_glove(source, copy, limit);
}
