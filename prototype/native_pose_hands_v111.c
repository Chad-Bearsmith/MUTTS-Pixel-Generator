/* Both arrays belong to this rebuild. Unity clones the selected firearm
   before pose pruning, and can clone it again when combining a shield. */
#include <stdint.h>

enum {
    WIDTH = 576, HEIGHT = 928, TILE = 64, LENGTH = WIDTH * HEIGHT,
    STATUS = 446696, CHOSEN = 446704, REFERENCE = 486171,
    ARM_FRESH = 446608, OVERLAY_FRESH = 446612, OVERLAY_ABSENT = 411668,
    ARM = 2584832, OVERLAY = 4722944
};

static inline uint32_t word(uint32_t address) {
    return *(const uint32_t *)(uintptr_t)address;
}

static inline int atlas(uint32_t address, uint64_t limit) {
    return address >= 4096 && (uint64_t)address + 16 + LENGTH * 4 <= limit &&
           word(address + 12) == LENGTH;
}

__attribute__((export_name("mutts_pose_hands")))
uint32_t mutts_pose_hands(uint32_t source, uint32_t owned, uint32_t scratch, uint32_t fallback) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (!atlas(source, limit) || !atlas(owned, limit) || scratch < 4096 ||
        (uint64_t)scratch + OVERLAY + (REFERENCE + 1) * 4 > limit) return 0;

    uint32_t status = word(scratch + STATUS), color;
    /* The non-unique-firearm exit precedes the stored diagnostic status.
       The fallback itself consumes that return code and validates the copy. */
    if (fallback == 1 && word(scratch + ARM_FRESH) == 1) {
        color = word(scratch + ARM + REFERENCE * 4);
        if (word(scratch + OVERLAY_FRESH) == 1) {
            uint32_t glove = word(scratch + OVERLAY + REFERENCE * 4);
            if (glove >> 24) color = glove;
        } else if (word(scratch + OVERLAY_ABSENT) != 1) return 0;
    } else if (!fallback && status == 1) {
        color = word(scratch + CHOSEN);
    } else return 0;
    if (color >> 24 != 255) return 0;
    uint32_t marker = color - 0x01000000u;
    const uint32_t *gun = (const uint32_t *)(uintptr_t)(source + 16);
    uint32_t *dest = (uint32_t *)(uintptr_t)(owned + 16);
    int count = 0;
    for (int y = HEIGHT - 2 * TILE; y < HEIGHT - TILE; ++y) {
        for (int i = y * WIDTH; i < y * WIDTH + TILE; ++i) {
            if ((gun[i] >> 24) == 254) {
                if (dest[i] != marker) return 0;
                ++count;
            } else if ((dest[i] >> 24) == 254) return 0;
        }
    }
    if (count != 7 && count != 9) return 0;
    /* Leave the atlas header alone. A covered or pruned marker stays covered. */
    for (int i = 0; i < (HEIGHT - TILE) * WIDTH; ++i)
        if ((gun[i] >> 24) == 254 && (dest[i] >> 24) == 254) dest[i] = marker;
    return marker;
}
