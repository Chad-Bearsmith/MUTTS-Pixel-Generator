#include "native_firearm_atlas.h"

INLINE int clear_strip(const u32 *art, u32 *layer, int top, int left,
                       u32 silhouette, int x, int y, int width) {
    if (!matches(art, layer, top, left, silhouette)) return 0;
    unsigned start = index_at(top, left, x, y);
    for (int i = 0; i < width; ++i) layer[start+i] = 0;
    return width;
}

/* Only the builder's private arm clone is written. Each frame is guarded
   separately so a changed tile cannot suppress a valid fix in another pose. */
__attribute__((export_name("mutts_arm_details")))
int mutts_arm_details(u32 key, u32 source, u32 copy) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (key < 4096 || (uint64_t)key + 12 > limit ||
        !atlas(source, limit) || !atlas(copy, limit)) return 0;
    if ((uint64_t)copy < (uint64_t)source + BYTES &&
        (uint64_t)source < (uint64_t)copy + BYTES) return 0;
    u32 length = *(const u32 *)(uintptr_t)(key + 8);
    if ((uint64_t)key + 12 + (uint64_t)length*2 > limit) return 0;
    const uint16_t *name = (const uint16_t *)(uintptr_t)(key + 12);
    const u32 *art = (const u32 *)(uintptr_t)(source + 16);
    u32 *layer = (u32 *)(uintptr_t)(copy + 16);
    if (named(name, length, "DarkElf", 7)) {
        int first = clear_strip(art, layer, 224, 64, 0x951a5f03u, 31, 51, 2);
        return first + clear_strip(art, layer, 224, 192, 0xcb05f79fu, 32, 51, 2);
    }
    if (named(name, length, "Skeleton", 8)) {
        int crouch = clear_strip(art, layer, 224, 64, 0x8ba9e920u, 33, 54, 1);
        return crouch + clear_strip(art, layer, 480, 0, 0x30fcef7bu, 30, 49, 1);
    }
    if (named(name, length, "Vampire", 7))
        return clear_strip(art, layer, 352, 0, 0xaadac373u, 19, 24, 1);
    return 0;
}
