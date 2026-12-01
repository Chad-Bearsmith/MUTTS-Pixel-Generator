#include "native_firearm_atlas.h"

enum { POSES = 6, PIXELS = POSES*TILE*TILE, COMPLETE = 0x53424f4b };

/* The builder owns this compact scratch buffer for one armed rebuild. Its
   unarmed pass stops at the ordered Color32[][] before making a texture.
   MergeLayers takes the last nontransparent texel at each coordinate. */
__attribute__((export_name("mutts_unarmed_poses")))
int mutts_unarmed_poses(u32 array, u32 scratch, u32 upload) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (scratch < 4096 || (uint64_t)scratch + (PIXELS+1)*4 > limit) return 0;
    u32 *status = (u32 *)(uintptr_t)scratch, *poses = status + 1;
    if (!upload) *status = 0;
    if (array < 4096 || (uint64_t)array + 16 > limit) return 0;
    u32 count = *(const u32 *)(uintptr_t)(array + 12);
    if (upload) {
        if (*status != COMPLETE || count != LENGTH ||
            (uint64_t)array + 16 + LENGTH*16 > limit) return 0;
        float *out = (float *)(uintptr_t)(array + 16);
        for (int pose = 0; pose < POSES; ++pose) {
            for (int y = 0; y < TILE; ++y) {
                unsigned i = index_at(pose < 4 ? 608 : 736, TILE*(pose < 4 ? pose : pose-4), 0, y);
                for (int x = 0; x < TILE; ++x) {
                    u32 rgba = *poses++;
                    for (int ch = 0; ch < 4; ++ch) {
                        out[4*(i+x)+ch] = (float)(rgba & 255) / 255.0f;
                        rgba >>= 8;
                    }
                }
            }
        }
        return 1;
    }

    if ((uint64_t)array + 16 + (uint64_t)count*4 > limit) return 0;
    const u32 *layers = (const u32 *)(uintptr_t)(array + 16);
    for (unsigned i = 0; i < PIXELS; ++i) poses[i] = 0;
    for (u32 layer = 0; layer < count; ++layer) {
        if (!layers[layer]) continue;
        if (!atlas(layers[layer],limit)) return 0;
        const u32 *source = (const u32 *)(uintptr_t)(layers[layer] + 16);
        for (int pose = 0; pose < POSES; ++pose) {
            for (int y = 0; y < TILE; ++y) {
                unsigned i = index_at(pose < 4 ? 608 : 736, TILE*(pose < 4 ? pose : pose-4), 0, y);
                for (int x = 0; x < TILE; ++x) {
                    u32 rgba = source[i+x];
                    if (rgba >> 24) poses[(pose*TILE+y)*TILE+x] = rgba;
                }
            }
        }
    }
    *status = COMPLETE;
    return 1;
}
