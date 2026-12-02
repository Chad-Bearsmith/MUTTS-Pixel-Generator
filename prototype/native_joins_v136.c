#include <stdint.h>
typedef uint32_t Pixel;
enum { Count = 576 * 928, Bytes = 16 + 4 * Count };

static inline int atlas(uint32_t pointer, uint64_t limit) {
    return pointer >= 4096 && !(pointer % 4) && (uint64_t)pointer + Bytes <= limit &&
           *(const uint32_t *)(uintptr_t)(pointer + 12) == Count;
}

static inline void fill(Pixel *body, const Pixel *gun, unsigned index, Pixel color) {
    if (!(body[index] >> 24) && !(gun[index] >> 24) && (color >> 24) == 255)
        body[index] = color;
}

__attribute__((export_name("body_joins")))
int body_joins(unsigned item, uint32_t owned, uint32_t firearm) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) << 16;
    if (!atlas(owned, limit) || !atlas(firearm, limit) ||
        ((uint64_t)owned + Bytes > firearm && (uint64_t)firearm + Bytes > owned)) return 0;
    Pixel *body = (Pixel *)(uintptr_t)(owned + 16);
    const Pixel *gun = (const Pixel *)(uintptr_t)(firearm + 16);
    Pixel color;
    #include "reviewed_pixels.inc"
    return 1;
}
