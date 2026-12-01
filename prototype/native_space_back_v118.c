#include <stdint.h>

typedef uint32_t u32;
enum { WIDTH = 576, HEIGHT = 928, TILE = 64, LENGTH = WIDTH * HEIGHT,
       BYTES = 16 + LENGTH * 4, DEATH_TOP = 800 };

static inline __attribute__((always_inline)) int atlas(u32 address, uint64_t limit) {
    return address >= 4096 && (uint64_t)address + BYTES <= limit &&
           *(const u32 *)(uintptr_t)(address + 12) == LENGTH;
}

/* One silhouette byte per row of Space Back in the original first Die tile. */
static inline __attribute__((always_inline)) unsigned alpha_at(int x, int y) {
    if (x < 22 || x > 29 || y < 40 || y > 53) return 0;
    uint64_t rows = y < 48 ? 0x3e3f3f3f3e020202ull : 0xf83c3e3e3e3eull;
    return (rows >> (((y - 40) % 8) * 8 + x - 22) & 1) * 255;
}

__attribute__((export_name("mutts_space_back")))
int mutts_space_back(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 12 > limit || !atlas(source, limit)) return 0;
    u32 len = *(const u32 *)(uintptr_t)(key + 8);
    if (len < 10 || (uint64_t)key + 12 + 2ull * len > limit) return 0;
    const uint16_t *s = (const uint16_t *)(uintptr_t)(key + 12);
    if (s[0]!='S' || s[1]!='p' || s[2]!='a' || s[3]!='c' || s[4]!='e' ||
        s[5]!='B' || s[6]!='a' || s[7]!='c' || s[8]!='k' || s[9]!='#') return 0;
    if (copy && (!atlas(copy, limit) ||
        (source < copy ? copy - source : source - copy) < BYTES)) return 0;

    const u32 *original = (const u32 *)(uintptr_t)(source + 16);
    u32 *owned = (u32 *)(uintptr_t)(copy + 16);
    for (int y = 0; y < TILE; ++y) {
        for (int x = 0; x < TILE; ++x) {
            unsigned i = (HEIGHT - 1 - DEATH_TOP - y) * WIDTH + x;
            if ((original[i] >> 24) != alpha_at(x, y) || original[i + TILE] >> 24) return 0;
            if (copy && (original[i] != owned[i] || original[i + TILE] != owned[i + TILE])) return 0;
        }
    }
    if (!copy) return 1;
    for (int y = 40; y <= 53; ++y) {
        for (int x = 22; x <= 29; ++x) {
            unsigned i = (HEIGHT - 1 - DEATH_TOP - y) * WIDTH + x;
            if (original[i] >> 24) owned[i + TILE - WIDTH] = original[i];
        }
    }
    return 1;
}
