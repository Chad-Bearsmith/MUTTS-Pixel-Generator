#include "native_shot_glove.h"

__attribute__((export_name("mutts_armor_shot_glove")))
int mutts_armor_shot_glove(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 12 > limit) return 0;
    u32 length = *(const u32 *)(uintptr_t)(key + 8);
    if ((uint64_t)key + 12 + (uint64_t)length * 2 > limit) return 0;
    const uint16_t *name = (const uint16_t *)(uintptr_t)(key + 12);
#define ARMOR(s) named(name, length, s, sizeof(s) - 1)
    if (!(ARMOR("Alien") || ARMOR("DudeMaul") || ARMOR("DudeVader") ||
          ARMOR("ExpertSheef") || ARMOR("ImperialStormDuder") ||
          ARMOR("Predator") || ARMOR("SnowRider"))) return 0;
#undef ARMOR
    return align_shot_glove(source, copy, limit);
}
