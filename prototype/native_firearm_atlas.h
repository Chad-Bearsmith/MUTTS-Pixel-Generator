#pragma once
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
