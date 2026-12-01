#include "native_firearm_atlas.h"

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
