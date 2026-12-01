#include <stdint.h>

typedef uint32_t u32;
enum { WIDTH = 576, HEIGHT = 928, TILE = 64, LENGTH = WIDTH * HEIGHT, BYTES = 16 + 4 * LENGTH };
#define INLINE static inline __attribute__((always_inline))

INLINE int atlas(u32 address, uint64_t limit) {
    return address >= 4096 && (uint64_t)address + BYTES <= limit &&
           *(const u32 *)(uintptr_t)(address + 12) == LENGTH;
}
INLINE int named(const uint16_t *str, u32 length, const char *name, unsigned n) {
    if (length <= n || str[n] != '#') return 0;
    for (unsigned i = 0; i < n; ++i)
        if (str[i] != (unsigned char)name[i]) return 0;
    return 1;
}
INLINE unsigned index_at(int top, int left, int x, int y) {
    return (HEIGHT - 1 - top - y) * WIDTH + left + x;
}
/* Hash the complete top-down alpha plane, including original hand markers.
   Reject a changed clone before writing any part of this firearm. */
INLINE int matches(const u32 *src, const u32 *dest, int top, int left, u32 expected) {
    u32 hash = 2166136261u;
    for (int y = 0; y < TILE; ++y) {
        for (int x = 0; x < TILE; ++x) {
            unsigned i = index_at(top,left,x,y);
            if (src[i] != dest[i]) return 0;
            hash = (hash ^ (src[i] >> 24)) * 16777619u;
        }
    }
    return hash == expected;
}

__attribute__((export_name("mutts_death_firearms")))
int mutts_death_firearms(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 12 > limit ||
        !atlas(source,limit) || !atlas(copy,limit) ||
        (source < copy ? copy - source : source - copy) < BYTES) return 0;
    u32 length = *(const u32 *)(uintptr_t)(key + 8);
    if ((uint64_t)key + 12 + 2ull * length > limit) return 0;
    const uint16_t *s = (const uint16_t *)(uintptr_t)(key + 12);
    const u32 *src = (const u32 *)(uintptr_t)(source + 16);
    u32 *dest = (u32 *)(uintptr_t)(copy + 16);
    if (named(s,length,"Shotgun",7)) {
        if (!matches(src,dest,800,0,0xa7e79534) || !matches(src,dest,800,64,0xf7e14c6d) ||
            !matches(src,dest,800,128,0x10bc254d)) return 0;
        /* Both late poses repeat the first shotgun with these translations. */
        for (int y = 49; y < 54; ++y) {
            for (int x = 27; x < 43; ++x) {
                unsigned i = index_at(800,0,x,y);
                if (!(src[i] >> 24)) continue;
                u32 middle = src[i + 65 - 3*WIDTH], last = src[i + 133 - 3*WIDTH];
                if (middle != last) return 0;
                /* The marked stock texel is alpha 252 only in Die 1. */
                if ((x != 29 || y != 51) && src[i] != middle) return 0;
            }
        }
        for (int c = 1; c <= 2; ++c) {
            for (int y = 52; y < 57; ++y) {
                for (int x = 0; x < 16; ++x) {
                    unsigned i = index_at(800,c*TILE,(c==1 ? 28 : 32)+x,y);
                    if (src[i] >> 24) dest[i] = 0;
                }
            }
        }
        /* The other original Shotgun texture and Bolt have the same bare
           hand here. Use this marked Shotgun's own outline and hand donor. */
        u32 outline = src[index_at(800,0,32,49)], hand = src[index_at(800,0,31,51)];
        for (int y = 0; y < 4; ++y) {
            for (int x = 0; x < 4; ++x) {
                int edge_x = x == 0 || x == 3, edge_y = y == 0 || y == 3;
                if (!(edge_x && edge_y))
                    dest[index_at(800,128,29+x,52+y)] = edge_x || edge_y ? outline : hand;
            }
        }
        return 1;
    }
    u32 pattern;
    if (named(s,length,"Revolver",8)) pattern = 0xe3b996c2;
    else if (named(s,length,"StelsPistol",11)) pattern = 0xa87693d2;
    else return 0;
    if (!matches(src,dest,544,0,pattern) || !matches(src,dest,800,0,0x76efddc5)) return 0;
    /* Pistol uses the exact same upright artwork in Slash 1 and Die 1. */
    for (int y = 41; y < 54; ++y) {
        for (int x = 25; x < 38; ++x) {
            u32 pixel = src[index_at(544,0,x,y)];
            if (pixel >> 24) dest[index_at(800,0,x,y)] = pixel;
        }
    }
    return 1;
}
