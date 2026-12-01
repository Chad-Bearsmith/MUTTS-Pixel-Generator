#include <stdint.h>

typedef uint32_t u32;
enum { WIDTH = 576, HEIGHT = 928, TILE = 64, LENGTH = WIDTH * HEIGHT };

static inline __attribute__((always_inline)) int atlas(u32 ptr, uint64_t limit) {
    return ptr >= 4096 && (uint64_t)ptr + 16 + LENGTH * 4 <= limit &&
           *(const u32 *)(uintptr_t)(ptr + 12) == LENGTH;
}

/* The separate firearm sprite and Block 1 use the same 64 x 64 UV rectangle
   at different heights. Verify the opaque art and the five hand markers. */
static inline __attribute__((always_inline)) unsigned expected_alpha(int x, int y) {
    if (x < 30 || x > 41) return 0;
    if (y == 48) return x == 37 ? 255 : 0;
    if (y == 49 || y == 51) return x > 30 ? 255 : 0;
    if (y == 50) return 255;
    if (y == 52 || y == 53) {
        int end = y == 52 ? 34 : 33;
        if (x == 30 || x == end) return 255;
        return x < end ? 254 : 0;
    }
    return y == 54 && (x == 31 || x == 32) ? 255 : 0;
}

__attribute__((export_name("mutts_stels_block")))
int mutts_stels_block(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 12 > limit ||
        !atlas(source, limit) || !atlas(copy, limit)) return 0;
    uint64_t distance = source < copy ? copy - source : source - copy;
    if (distance < 16 + LENGTH * 4) return 0;
    u32 len = *(const u32 *)(uintptr_t)(key + 8);
    if (len < 12 || (uint64_t)key + 12 + 2ull * len > limit) return 0;
    const uint16_t *s = (const uint16_t *)(uintptr_t)(key + 12);
    if (s[0]!='S' || s[1]!='t' || s[2]!='e' || s[3]!='l' || s[4]!='s' ||
        s[5]!='P' || s[6]!='i' || s[7]!='s' || s[8]!='t' || s[9]!='o' ||
        s[10]!='l' || s[11]!='#') return 0;

    const u32 *original = (const u32 *)(uintptr_t)(source + 16);
    u32 *owned = (u32 *)(uintptr_t)(copy + 16);
    for (int y = 0; y < TILE; ++y) {
        for (int x = 0; x < TILE; ++x) {
            unsigned block = (HEIGHT - 1 - 736 - y) * WIDTH + x;
            unsigned gun = block + 640 * WIDTH;
            u32 pixel = original[block], donor = original[gun];
            unsigned alpha = expected_alpha(x, y);
            if (pixel != owned[block] || (pixel >> 24) != alpha ||
                (donor >> 24) != alpha || (alpha && donor != pixel)) return 0;
        }
    }
    for (int y = 48; y <= 54; ++y) {
        for (int x = 30; x <= 41; ++x) {
            unsigned block = (HEIGHT - 1 - 736 - y) * WIDTH + x;
            if (owned[block] >> 24) owned[block] = 0;
        }
    }
    return 1;
}
