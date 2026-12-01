#include "native_firearm_atlas.h"

INLINE int valid_key(u32 key, uint64_t limit) {
    if (key < 4096 || (uint64_t)key + 12 > limit) return 0;
    u32 length = *(const u32 *)(uintptr_t)(key + 8);
    return length < 128 && (uint64_t)key + 12 + 2 * length <= limit;
}

INLINE int species(u32 key) {
    const uint16_t *text = (const uint16_t *)(uintptr_t)(key + 12);
    u32 length = *(const u32 *)(uintptr_t)(key + 8);
    if (named(text, length, "Lizard", 6)) return 1;
    if (named(text, length, "FireLizard", 10)) return 2;
    return 0;
}

INLINE int restore(const u32 *art, u32 *layer, int left, int y, u32 shape,
                   int clear_corner) {
    if (!matches(art, layer, 352, left, shape)) return 0;
    // The bottom edge of this same fist supplies its swatched shade and outline.
    u32 edge = art[index_at(352, left, 39, y + 2)];
    u32 skin = art[index_at(352, left, 37, y + 2)];
    unsigned top = index_at(352, left, 36, y);
    if (clear_corner) layer[top] = 0;
    layer[top + 1] = layer[top + 2] = edge;
    layer[top - WIDTH] = edge;
    layer[top - WIDTH + 1] = layer[top - WIDTH + 2] = skin;
    layer[top - 2 * WIDTH] = edge;
    return 1;
}

__attribute__((export_name("mutts_jump_wrist")))
int mutts_jump_wrist(u32 body, u32 head, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (!valid_key(body, limit) || !valid_key(head, limit)) return 0;
    int kind = species(body);
    // Both reptilian heads have authored snout/hand overlaps in these tiles.
    if (!kind || species(head)) return 0;
    u32 length = *(const u32 *)(uintptr_t)(head + 8);
    const uint16_t *name = (const uint16_t *)(uintptr_t)(head + 12);
    if (length) {
        unsigned i = 0;
        while (i < length && name[i] != '#') ++i;
        if (!i || i + 1 >= length) return 0;
    }
    if (!atlas(source, limit) || !atlas(copy, limit) ||
        ((uint64_t)copy < (uint64_t)source + BYTES &&
         (uint64_t)source < (uint64_t)copy + BYTES)) return 0;
    const u32 *art = (const u32 *)(uintptr_t)(source + 16);
    u32 *layer = (u32 *)(uintptr_t)(copy + 16);
    int first = restore(art, layer, 64, 46, 0x50200501u, 0);
    return first + restore(art, layer, 128, 47,
                           kind == 2 ? 0xbd723c2bu : 0x41ebe51cu, kind == 2);
}
