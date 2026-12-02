#include <stdint.h>
static __attribute__((always_inline)) inline int key(uint32_t address, const char *text,
                                                     unsigned length, uint64_t limit) {
    if (address < 4096 || (address & 3) || (uint64_t)address + 14 + 2 * length > limit ||
        *(const unsigned *)(uintptr_t)(address + 8) <= length) return 0;
    const uint16_t *value = (const uint16_t *)(uintptr_t)(address + 12);
    if (value[length] != '#') return 0;
    for (unsigned i = 0; i < length; ++i) if (value[i] != text[i]) return 0;
    return 1;
}

__attribute__((export_name("drakosha_tail")))
int drakosha_tail(uint32_t body_key, uint32_t armor_key, uint32_t owned) {
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) << 16;
    if (!key(body_key, "Drakosha", 8, limit) || !key(armor_key, "Alien", 5, limit)) return 0;
    if (!owned) return 1;
    if (owned < 4096 || (owned & 3) || (uint64_t)owned + 16 + 4 * 576 * 928 > limit ||
        *(const unsigned *)(uintptr_t)(owned + 12) != 576 * 928) return 0;
    uint32_t *body = (uint32_t *)(uintptr_t)(owned + 16);
    #include "reviewed_pixels.inc"
    return 1;
}
