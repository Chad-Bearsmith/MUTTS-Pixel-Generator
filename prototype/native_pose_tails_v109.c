// Body tail joins in the 28 armed animation cells listed in diagnostics/animation.
// The builder resolves the selected Body and supplies its own private Color32[].
#include <stdint.h>

typedef uint32_t Pixel;
enum { WIDTH = 576, HEIGHT = 928, TILE = 64, HEADER = 16,
       COUNT = WIDTH * HEIGHT, BYTES = HEADER + COUNT * sizeof(Pixel),
       FURRY = 7, MERMAN = 9, WEREWOLF = 10 };

static inline int valid(uint32_t addr, uint64_t limit) {
    return addr >= 4096 && !(addr % 4) && (uint64_t)addr + BYTES <= limit &&
           *(const uint32_t *)(uintptr_t)(addr + 12) == COUNT;
}

// Animation rows and columns are one-based. The first 64 atlas rows precede idle.
static inline unsigned at(unsigned row, unsigned col, unsigned x, unsigned y) {
    return (HEIGHT - 1 - TILE * row - y) * WIDTH + TILE * (col - 1) + x;
}

#define INLINE static inline __attribute__((always_inline))
INLINE void fill(Pixel *body, const Pixel *gun, unsigned i, Pixel color) {
    if (!(body[i] >> 24) && !(gun[i] >> 24)) body[i] = color;
}

INLINE void bridge(Pixel *body, const Pixel *gun, unsigned start, unsigned width,
                   Pixel outline, Pixel shade) {
    for (unsigned x = 0; x < width; ++x) {
        fill(body, gun, start + x, outline);
        fill(body, gun, start + x - WIDTH, shade);
        fill(body, gun, start + x - 2 * WIDTH, outline);
    }
}

// The tapered fin enters the body diagonally. Keep its leading edge outlined.
INLINE void fin(Pixel *body, const Pixel *gun, unsigned start, unsigned width,
                Pixel outline, Pixel shade) {
    bridge(body, gun, start, width, outline, shade);
    fill(body, gun, start - WIDTH - 1, outline);
}

__attribute__((export_name("mutts_pose_tails")))
int mutts_pose_tails(unsigned item, uint32_t owned_body, uint32_t firearm) {
    const uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if ((item != FURRY && item != MERMAN && item != WEREWOLF) ||
        !valid(owned_body, limit) || !valid(firearm, limit) ||
        ((uint64_t)owned_body + BYTES > firearm && (uint64_t)firearm + BYTES > owned_body))
        return 0;
    Pixel *body = (Pixel *)(uintptr_t)(owned_body + HEADER);
    const Pixel *gun = (const Pixel *)(uintptr_t)(firearm + HEADER);
    const Pixel outline = body[at(1, 1, 28, 19)];
    const Pixel shade = item == MERMAN ? body[at(1, 1, 26, 21)] : body[at(1, 1, 25, 19)];
    if ((outline >> 24) != 255 || (shade >> 24) != 255) return 0;

#define JOIN(row, col, x, y, w) bridge(body, gun, at(row, col, x, y), w, outline, shade)
#define FIN(row, col, x, y, w) fin(body, gun, at(row, col, x, y), w, outline, shade)
    if (item == WEREWOLF) {
        JOIN(1, 2, 27, 18, 1);
        JOIN(2, 1, 26, 18, 2);
        JOIN(3, 1, 26, 19, 2);
        JOIN(3, 2, 25, 19, 3);
        JOIN(3, 3, 27, 19, 2);
        JOIN(6, 1, 25, 20, 3);
        JOIN(7, 1, 26, 18, 2);
        JOIN(7, 2, 26, 19, 2);
        JOIN(7, 3, 26, 19, 2);
        JOIN(9, 1, 26, 18, 2);
        JOIN(11, 1, 26, 18, 2);
        JOIN(11, 2, 26, 18, 2);
        JOIN(12, 1, 26, 18, 2);
        JOIN(12, 2, 26, 19, 2);
        JOIN(13, 1, 26, 18, 2);
        JOIN(14, 1, 26, 18, 2);
    } else if (item == FURRY) {
        JOIN(2, 1, 27, 18, 1);
        JOIN(2, 2, 27, 19, 1);
        JOIN(7, 1, 27, 18, 1);
        JOIN(7, 2, 27, 19, 1);
        JOIN(7, 3, 27, 19, 1);
        JOIN(12, 2, 27, 19, 1);
    } else {
        FIN(2, 1, 27, 19, 1);
        FIN(2, 2, 27, 20, 1);
        FIN(3, 1, 27, 19, 1);
        FIN(3, 2, 26, 19, 2);
        JOIN(3, 3, 26, 19, 3);
        FIN(7, 2, 27, 20, 1);
    }
    return 1;
}
