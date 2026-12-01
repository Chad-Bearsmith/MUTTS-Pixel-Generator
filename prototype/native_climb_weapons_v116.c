/* Back-carried melee artwork for the two climbing frames in animation row 5. */
#include <stdint.h>

typedef uint32_t u32;
#define INLINE static inline __attribute__((always_inline))
enum { WIDTH = 576, HEIGHT = 928, TILE = 64, LENGTH = WIDTH * HEIGHT };

INLINE unsigned at(int x, int y) {
    return (HEIGHT - 1 - y) * WIDTH + x;
}

INLINE int named(const uint16_t *s, u32 length, const char *name, unsigned n) {
    if (length <= n || s[n] != '#') return 0;
    for (unsigned i = 0; i < n; ++i)
        if (s[i] != (unsigned char)name[i]) return 0;
    return 1;
}

/* One occupancy byte per inventory-icon row, from top to bottom. */
#define ROWS(a,b,c,d,e,f,g,h) ((uint64_t)(a) | ((uint64_t)(b)<<8) | ((uint64_t)(c)<<16) | \
    ((uint64_t)(d)<<24) | ((uint64_t)(e)<<32) | ((uint64_t)(f)<<40) | ((uint64_t)(g)<<48) | ((uint64_t)(h)<<56))

INLINE int carry(u32 *pixels, int paint, int left, int top, int width, int height,
                 int dest_x, int dest_y, int skip_row, int turn, uint64_t upper, uint64_t lower) {
    for (int y = 0; y < TILE; ++y) {
        for (int x = 0; x < TILE; ++x) {
            unsigned first = at(x, 5 * TILE + y);
            if ((pixels[first] | pixels[first + TILE]) >> 24) return 0;
            int dx = x - left, dy = y - top;
            unsigned expected = 0;
            if ((unsigned)dx < (unsigned)width && (unsigned)dy < (unsigned)height) {
                uint64_t rows = dy < 8 ? upper : lower;
                expected = ((rows >> ((dy % 8) * 8 + dx)) & 1) * 255;
            }
            if ((pixels[at(x,y)] >> 24) != expected) return 0;
        }
    }
    if (!paint) return 1;
    for (int y = 0; y < height; ++y) {
        if (y == skip_row) continue;
        int carried_y = y - (y > skip_row);
        if (turn) carried_y = height - 2 - carried_y;
        for (int x = 0; x < width; ++x) {
            u32 color = pixels[at(left + x, top + y)];
            if (!(color >> 24)) continue;
            int carried_x = turn ? width - 1 - x : x;
            unsigned first = at(dest_x + carried_x, 5 * TILE + dest_y + carried_y);
            pixels[first] = pixels[first + TILE] = color;
        }
    }
    return 1;
}

__attribute__((export_name("mutts_climb_weapon")))
int mutts_climb_weapon(u32 key, u32 layer, u32 paint) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 12 > limit || layer < 4096 ||
        (uint64_t)layer + 16 + LENGTH * 4 > limit ||
        *(const u32 *)(uintptr_t)(layer + 12) != LENGTH) return 0;
    u32 length = *(const u32 *)(uintptr_t)(key + 8);
    if ((uint64_t)key + 12 + 2ull * length > limit) return 0;
    const uint16_t *s = (const uint16_t *)(uintptr_t)(key + 12);
    u32 *p = (u32 *)(uintptr_t)(layer + 16);

    /* The two axe controls carry the head up with the handle ending on row 21. */
    if (named(s,length,"Axe",3))
        return carry(p,paint,13,11,6,10,30,13,7,0,
                     ROWS(63,63,63,63,63,7,7,7), ROWS(7,7,0,0,0,0,0,0));
    /* Blades and wands carry the grip up. Compact one row of the handle. */
    if (named(s,length,"Sword",5))
        return carry(p,paint,13,9,6,14,29,13,12,1,
                     ROWS(4,14,30,30,30,30,30,30), ROWS(30,63,30,30,30,12,0,0));
    if (named(s,length,"Broadsword",10))
        return carry(p,paint,13,8,6,14,29,13,12,1,
                     ROWS(12,30,30,30,30,30,30,30), ROWS(30,63,30,30,30,12,0,0));
    if (named(s,length,"Knife",5))
        return carry(p,paint,14,12,4,10,30,13,8,1,
                     ROWS(2,7,15,15,15,15,15,15), ROWS(15,6,0,0,0,0,0,0));
    if (named(s,length,"MagicWand",9))
        return carry(p,paint,14,11,3,11,30,12,9,1,
                     ROWS(2,7,7,7,7,7,7,7), ROWS(7,7,7,0,0,0,0,0));
    return 0;
}
