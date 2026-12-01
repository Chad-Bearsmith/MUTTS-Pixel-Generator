#include <stdint.h>

typedef uint32_t u32;
enum { WIDTH = 576, HEIGHT = 928, TILE = 64, LENGTH = WIDTH * HEIGHT };

static inline int atlas(u32 address, uint64_t limit) {
    return address >= 4096 && (uint64_t)address + 16 + LENGTH * 4 <= limit &&
           *(const u32 *)(uintptr_t)(address + 12) == LENGTH;
}

/* Tile coordinates refer to the actual 64x64 Roll UVs at the bottom of the atlas. */
static inline unsigned index_at(int column, int x, int y) {
    return (63 - y) * WIDTH + (column - 1) * TILE + x;
}

static inline __attribute__((always_inline)) int row_matches(const u32 *pixels, int y, unsigned opaque, unsigned hands) {
    for (unsigned x = 0; x < 10; ++x) {
        unsigned bit = 1u << x;
        unsigned alpha = (opaque & bit) ? 255 : (hands & bit) ? 254 : 0;
        if (pixels[index_at(8, 30 + x, y)] >> 24 != alpha) return 0;
    }
    return 1;
}

__attribute__((export_name("mutts_pistol_roll")))
int mutts_pistol_roll(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 26 > limit || source == copy ||
        !atlas(source, limit) || !atlas(copy, limit)) return 0;
    u32 length = *(const u32 *)(uintptr_t)(key + 8);
    if (length < 7 || (uint64_t)key + 12 + 2ull * length > limit) return 0;
    const uint16_t *s = (const uint16_t *)(uintptr_t)(key + 12);
    if (s[0] != 'P' || s[1] != 'i' || s[2] != 's' || s[3] != 't' ||
        s[4] != 'o' || s[5] != 'l' || s[6] != '#') return 0;

    const u32 *original = (const u32 *)(uintptr_t)(source + 16);
    u32 *pixels = (u32 *)(uintptr_t)(copy + 16);
    unsigned occupied = 0;
    for (int y = 0; y < TILE; ++y) {
        for (int x = 0; x < TILE; ++x) {
            unsigned target = index_at(7, x, y), donor = index_at(8, x, y);
            if (((pixels[target] | original[target]) >> 24) || pixels[donor] != original[donor])
                return 0;
            occupied += (pixels[donor] >> 24) != 0;
        }
    }
    /* These masks describe the complete Pistol silhouette and five grip markers. */
    if (occupied != 43 || !row_matches(pixels, 50, 0x3fe, 0) ||
        !row_matches(pixels, 51, 0x3ff, 0) || !row_matches(pixels, 52, 0x3fe, 0) ||
        !row_matches(pixels, 53, 0x1f1, 0xe) || !row_matches(pixels, 54, 0x009, 0x6) ||
        !row_matches(pixels, 55, 0x006, 0)) return 0;

    /* Both other compact pistols map frame 8 to 7 around this same pivot. */
    for (int y = 50; y <= 55; ++y) {
        for (int x = 30; x < 40; ++x) {
            u32 color = pixels[index_at(8, x, y)];
            if (color >> 24) pixels[index_at(7, 67 - x, 100 - y)] = color;
        }
    }
    return 1;
}
