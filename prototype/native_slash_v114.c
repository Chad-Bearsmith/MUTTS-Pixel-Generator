/* Complete original Weapon tile silhouettes at animation row 9, frame 3.
   Each line gives y, opaque x interval, and slash x interval (half-open). */
#include <stdint.h>

typedef uint32_t u32;
#define INLINE static inline __attribute__((always_inline))
enum { WIDTH = 576, HEIGHT = 928, TILE = 64, PIXELS = WIDTH * HEIGHT };

#define AXE_ROWS(R) \
    R(9, 34, 40, 34, 40) \
    R(10, 37, 42, 37, 42) \
    R(11, 39, 44, 39, 44) \
    R(12, 40, 45, 40, 45) \
    R(13, 41, 46, 41, 46) \
    R(14, 42, 47, 42, 47) \
    R(15, 43, 47, 43, 47) \
    R(16, 43, 48, 43, 48) \
    R(17, 38, 49, 44, 49) \
    R(18, 39, 49, 44, 49) \
    R(19, 38, 49, 44, 49) \
    R(20, 44, 49, 44, 49) \
    R(21, 44, 49, 0, 0)

#define SWORD_ROWS(R) \
    R(9, 33, 40, 33, 40) \
    R(10, 34, 42, 34, 42) \
    R(11, 37, 44, 37, 44) \
    R(12, 38, 45, 38, 45) \
    R(13, 39, 46, 39, 46) \
    R(14, 39, 47, 39, 47) \
    R(15, 39, 48, 39, 48) \
    R(16, 38, 49, 39, 49) \
    R(17, 38, 49, 0, 0) \
    R(18, 38, 49, 0, 0) \
    R(19, 38, 48, 0, 0) \
    R(20, 38, 47, 0, 0) \
    R(21, 38, 39, 0, 0)

#define WAND_ROWS(R) \
    R(7, 30, 42, 30, 42) \
    R(8, 35, 44, 35, 44) \
    R(9, 38, 46, 38, 46) \
    R(10, 40, 47, 40, 47) \
    R(11, 41, 48, 41, 48) \
    R(12, 42, 49, 42, 49) \
    R(13, 42, 49, 42, 49) \
    R(14, 42, 49, 42, 49) \
    R(15, 41, 49, 41, 49) \
    R(16, 40, 49, 40, 49) \
    R(17, 39, 49, 39, 49) \
    R(18, 39, 49, 0, 0) \
    R(19, 39, 48, 0, 0)

INLINE u32 *row_at(u32 *pixels, int y) {
    return pixels + (HEIGHT - 1 - 9 * TILE - y) * WIDTH + 2 * TILE;
}

INLINE int matches_key(const uint16_t *s, unsigned size, const char *name, unsigned n) {
    if (size <= n || s[n] != '#') return 0;
    for (unsigned i = 0; i < n; ++i) if (s[i] != (unsigned char)name[i]) return 0;
    return 1;
}

INLINE int matches_row(u32 *row, int left, int right, int first, int end, u32 effect) {
    for (int x = left; x < right; ++x)
        if ((row[x] >> 24) != 255) return 0;
    for (int x = first; x < end; ++x)
        if (row[x] != effect) return 0;
    return 1;
}

#define CHECK(y,l,r,a,b) if (!matches_row(row_at(pixels,y), l,r,a,b,color)) return 0;
#define PAINT(y,l,r,a,b) for (int x = a; x < b; ++x) row_at(pixels,y)[x] = UINT32_MAX;
#define AREA(y,l,r,a,b) + (r - l)

__attribute__((export_name("mutts_slash")))
int mutts_slash(u32 key, u32 layer, u32 paint) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 12 > limit || layer < 4096 ||
        (uint64_t)layer + 16 + PIXELS * 4 > limit ||
        *(u32 *)(uintptr_t)(layer + 12) != PIXELS) return 0;
    unsigned size = *(u32 *)(uintptr_t)(key + 8);
    if ((uint64_t)key + 12 + 2ull * size > limit) return 0;
    const uint16_t *s = (const uint16_t *)(uintptr_t)(key + 12);
    int item;
    if (matches_key(s,size,"Axe",3)) item = 1;
    else if (matches_key(s,size,"Sword",5)) item = 2;
    else if (matches_key(s,size,"MagicWand",9)) item = 3;
    else return 0;

    u32 *pixels = (u32 *)(uintptr_t)(layer + 16);
    u32 color = item == 1 ? row_at(pixels,9)[34] :
                item == 2 ? row_at(pixels,9)[33] : row_at(pixels,7)[30];
    if ((color >> 24) != 255 || color == UINT32_MAX) return 0;
    /* Count the whole tile to rule out additional art outside the row spans. */
    unsigned occupied = 0;
    for (int y = 0; y < TILE; ++y)
        for (int x = 0; x < TILE; ++x) occupied += (row_at(pixels,y)[x] >> 24) != 0;

    if (item == 1) {
        if (occupied != (0 AXE_ROWS(AREA))) return 0;
        AXE_ROWS(CHECK)
        if (paint) { AXE_ROWS(PAINT) }
    } else if (item == 2) {
        if (occupied != (0 SWORD_ROWS(AREA))) return 0;
        SWORD_ROWS(CHECK)
        if (paint) { SWORD_ROWS(PAINT) }
    } else {
        if (occupied != (0 WAND_ROWS(AREA))) return 0;
        WAND_ROWS(CHECK)
        if (paint) { WAND_ROWS(PAINT) }
    }
    return item;
}
