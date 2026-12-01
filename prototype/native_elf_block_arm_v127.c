#include "native_firearm_atlas.h"

/* CharacterBuilder has already cloned the selected, swatched arm array. */
__attribute__((export_name("mutts_elf_block_arm")))
int mutts_elf_block_arm(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 20 > limit ||
        !named((const uint16_t *)(uintptr_t)(key + 12),
               *(const u32 *)(uintptr_t)(key + 8), "Elf", 3) ||
        !atlas(source, limit) || !atlas(copy, limit)) return 0;
    if ((uint64_t)copy < (uint64_t)source + BYTES &&
        (uint64_t)source < (uint64_t)copy + BYTES) return 0;

    const u32 *art = (const u32 *)(uintptr_t)(source + 16);
    u32 *dest = (u32 *)(uintptr_t)(copy + 16);
    if (!matches(art, dest, 736, 64, 0x33a9c744u)) return 0;
    /* Walk backwards in sprite coordinates so clearing an old texel never
       erases one just moved from the preceding row. */
    for (int y = 53; y >= 49; --y) {
        for (int x = 25; x <= 36; ++x) {
            unsigned old = index_at(736, 64, x, y);
            if (art[old] >> 24) {
                dest[index_at(736, 64, x + 1, y + 1)] = art[old];
                dest[old] = 0;
            }
        }
    }
    return 1;
}
