#include "native_firearm_atlas.h"

INLINE u32 silhouette(const uint16_t *s, u32 n) {
    if (named(s, n, "AnimeMask", 9)) return 0xef51ff1eu;
    if (named(s, n, "BanditMask", 10)) return 0xaeab9b2cu;
    if (named(s, n, "BlackMask", 9)) return 0x89f7be52u;
    if (named(s, n, "DarkMask", 8)) return 0xab6026a0u;
    if (named(s, n, "IronMask", 8)) return 0xd2400a18u;
    if (named(s, n, "PlagueDoctorMask", 16)) return 0xea3a8c03u;
    if (named(s, n, "Shadow", 6)) return 0x5d0d161au;
    if (named(s, n, "SuperMask", 9)) return 0xac3ecc1fu;
    return 0;
}

// A zero copy requests a check before allocating a private texture.
__attribute__((export_name("mutts_block_mask")))
int mutts_block_mask(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 12 > limit || !atlas(source, limit)) return 0;
    u32 length = *(const u32 *)(uintptr_t)(key + 8);
    if ((uint64_t)key + 12 + 2ull * length > limit) return 0;
    u32 expected = silhouette((const uint16_t *)(uintptr_t)(key + 12), length);
    if (!expected) return 0;
    if (copy && (!atlas(copy, limit) || ((uint64_t)copy < (uint64_t)source + BYTES &&
                                        (uint64_t)source < (uint64_t)copy + BYTES))) return 0;
    const u32 *art = (const u32 *)(uintptr_t)(source + 16);
    u32 *layer = copy ? (u32 *)(uintptr_t)(copy + 16) : 0;
    u32 hash = 2166136261u;
    for (int y = 0; y < TILE; ++y) {
        for (int x = 0; x < TILE; ++x) {
            unsigned i = index_at(736, 64, x, y);
            u32 first = art[i - TILE], second = art[i];
            if ((first != second && ((first | second) >> 24)) ||
                (layer && layer[i] != second)) return 0;
            hash = (hash ^ (second >> 24)) * 16777619u;
        }
    }
    if (hash != expected) return 0;
    if (!copy) return 1;
    for (int y = 0; y < TILE; ++y) {
        for (int x = 0; x < TILE; ++x) {
            unsigned i = index_at(736, 64, x, y);
            u32 above = y ? art[i + WIDTH] : 0;
            if (above >> 24) layer[i] = above;
            else if (art[i] >> 24) layer[i] = 0;
        }
    }
    return 1;
}
