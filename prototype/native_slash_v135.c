/* Protect only the reviewed Slash 3 effect on the swatched item layer.
   The patcher supplies the immutable mask catalogue for this call. */
#include <stdint.h>
typedef uint32_t u32;
enum { WIDTH = 576, HEIGHT = 928, SIDE = 64, TILE_X = 128, TILE_Y = 544 };

typedef struct __attribute__((packed)) {
    uint8_t name_length, category, spans;
    u32 silhouette;
    uint8_t data[];  /* ASCII key, then triples of y, left, exclusive right */
} Record;

static inline u32 *row(u32 *pixels, unsigned y) {
    return pixels + (HEIGHT - 1 - TILE_Y - y) * WIDTH + TILE_X;
}

__attribute__((export_name("slash_arc")))
int slash_arc(u32 key, u32 layer, unsigned mode, const Record *record) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) << 16;
    if (key < 4096 || layer < 4096 || (uint64_t)key + 12 > limit ||
        (uint64_t)layer + 16 + 4 * WIDTH * HEIGHT > limit ||
        *(const u32 *)(uintptr_t)(layer + 12) != WIDTH * HEIGHT) return 0;
    unsigned length = *(const u32 *)(uintptr_t)(key + 8);
    if ((uint64_t)key + 12 + 2ull * length > limit) return 0;
    const uint16_t *name = (const uint16_t *)(uintptr_t)(key + 12);
    while (record->name_length) {
        unsigned n = record->name_length;
        if (record->category == (mode >> 1) && length > n && name[n] == '#') {
            unsigned i = 0;
            while (i < n && name[i] == record->data[i]) ++i;
            if (i == n) break;
        }
        record = (const Record *)(record->data + n + 3 * record->spans);
    }
    if (!record->name_length) return 0;
    const uint8_t *spans = record->data + record->name_length;
    u32 *pixels = (u32 *)(uintptr_t)(layer + 16);
    u32 effect = row(pixels, spans[0])[spans[1]];
    if ((effect >> 24) != 255 || effect == UINT32_MAX) return 0;
    u32 hash = 2166136261u;
    for (unsigned y = 0; y < SIDE; ++y) {
        const u32 *line = row(pixels, y);
        for (unsigned x = 0; x < SIDE; ++x)
            hash = (hash ^ (line[x] >> 24 != 0)) * 16777619u;
    }
    if (hash != record->silhouette) return 0;
    for (unsigned i = 0; i < record->spans; ++i) {
        const uint8_t *span = spans + 3 * i;
        const u32 *line = row(pixels, span[0]);
        for (unsigned x = span[1]; x < span[2]; ++x)
            if (line[x] != effect) return 0;
    }
    if (mode & 1) {
        for (unsigned i = 0; i < record->spans; ++i) {
            const uint8_t *span = spans + 3 * i;
            u32 *line = row(pixels, span[0]);
            for (unsigned x = span[1]; x < span[2]; ++x) line[x] = UINT32_MAX;
        }
    }
    return 1;
}
