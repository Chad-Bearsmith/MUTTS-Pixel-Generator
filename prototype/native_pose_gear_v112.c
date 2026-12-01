/* The builder passes the successful v106 recipe, private item and v111's
   tracked firearm copy. Each placement was compared with the idle fixture. */
#include <stdint.h>

typedef uint32_t u32;
enum { WIDTH = 576, HEIGHT = 928, TILE = 64, PIXELS = WIDTH * HEIGHT,
       CAPE = 1, APACHE = 3, ALIEN = 4, ANGEL = 5, DRACULA = 6, HELLSING = 11 };

static inline u32 *data(u32 address) { return (u32 *)(uintptr_t)(address + 16); }
static inline int array(u32 address, u32 length, uint64_t limit) {
    return address >= 4096 && (uint64_t)address + 16 + 4 * length <= limit &&
           *(u32 *)(uintptr_t)(address + 12) == length;
}
static inline int at(int x, int y) { return (HEIGHT - 1 - TILE - y) * WIDTH + x; }
static inline int opaque(u32 color) { return color >> 24 == 255; }
static inline void paint(u32 *item, const u32 *gun, int index, u32 color) {
    if (!(gun[index] >> 24)) item[index] = color;
}
static inline __attribute__((always_inline)) int apache_shadow(const u32 *item) {
    u32 hash = 2166136261u;
    for (int y = 0; y < TILE; ++y)
        for (int x = 0; x < TILE; ++x)
            hash = (hash ^ ((item[at(x,y)] >> 24) != 0)) * 16777619u;
    /* The v106 idle erase can have removed (27,17) before this pass. */
    return hash == 0x7e3fff48u || hash == 0xf58234e3u;
}

__attribute__((export_name("mutts_pose_gear")))
int mutts_pose_gear(u32 recipe, u32 owned, u32 companion, u32 list, u32 firearm) {
    if (recipe != CAPE && recipe != APACHE && recipe != ALIEN && recipe != ANGEL &&
        recipe != DRACULA && recipe != HELLSING) return 0;
    uint64_t limit = (uint64_t)__builtin_wasm_memory_size(0) * 65536;
    if (owned == firearm || !array(owned, PIXELS, limit) || !array(firearm, PIXELS, limit) ||
        list < 4096 || (uint64_t)list + 16 > limit) return 0;
    u32 count = *(u32 *)(uintptr_t)(list + 12);
    if (count < 2 || count > 24 || !array(list, count, limit)) return 0;
    unsigned owners = 0, guns = 0, shadows = 0;
    for (unsigned i = 0; i < count; ++i) {
        u32 slot = data(list)[i];
        owners += slot == owned;
        guns += slot == firearm;
        shadows += slot == companion;
    }
    if (owners != 1 || guns != 1) return 0;

    u32 *item = data(owned), *shadow = 0;
    const u32 *gun = data(firearm);
    if (recipe == APACHE && shadows == 1 && companion != firearm && companion != owned &&
        array(companion, PIXELS, limit) && apache_shadow(data(companion))) shadow = data(companion);

    u32 main = item[at(28,19)], shade = 0, highlight = 0;
    if (recipe == CAPE) main = item[at(27,19)];
    if (recipe == ANGEL) main = item[at(25,19)];
    if (recipe == ALIEN) shade = item[at(26,19)];
    if (recipe == DRACULA) {
        shade = item[at(27,22)];
        highlight = item[at(29,274)];
    }
    if (recipe != APACHE && !opaque(main)) return 0;
    if ((recipe == ALIEN || recipe == DRACULA) && !opaque(shade)) return 0;

    /* One-based poses. Collars and the lower seam can move independently. */
    for (int row = 1; row <= 14; ++row) {
        for (int frame = 1; frame <= 3; ++frame) {
            int common = frame == 1 && (row == 2 || row == 7 || row == 9 ||
                         row == 11 || row == 12 || row == 13);
            int shifted = row == 2 && frame == 2;
            int second = row == 11 && frame == 2;
            int left = 0, right = 0;
            if (recipe == CAPE) {
                if (row != 1 || frame != 2) continue;
            } else if (recipe == ALIEN) {
                if (row != 2 || frame > 2) continue;
            } else if (recipe == DRACULA) {
                shifted |= (row == 7 && frame >= 2) || (row == 12 && frame == 2);
                left = common || shifted || second || (row == 14 && frame == 1);
                right = common || second ||
                        (frame == 2 && (row == 2 || row == 7 || row == 9 || row == 12)) ||
                        (row == 8 && frame == 1) || (row == 10 && frame <= 2);
                if (!left && !right) continue;
            } else if (!common && !second && !shifted) continue;
            int delta = (frame - 1) * TILE - ((row - 1) * TILE + shifted) * WIDTH;
#define SITE(x,y) (at(x,y) + delta)
#define WRITE(x,y,color) paint(item,gun,SITE(x,y),color)
            if (recipe == CAPE || recipe == HELLSING) {
                if (!(item[SITE(27,17)] >> 24)) WRITE(27,17,main);
            } else if (recipe == APACHE) {
                WRITE(27,17,0);
                if (shadow) paint(shadow,gun,SITE(27,17),0);
            } else if (recipe == ANGEL) {
                if (!shifted) WRITE(27,17,main);
                for (int y = 18; y <= 20; ++y) {
                    WRITE(26,y,main);
                    if (!shifted) WRITE(27,y,main);
                }
            } else if (recipe == ALIEN) {
                WRITE(27,18,main); WRITE(27,19,shade);
                WRITE(27,20,shade); WRITE(27,21,main);
            } else {
                if (right) {
                    WRITE(37,14,main); WRITE(37,15,shade); WRITE(38,15,main);
                    WRITE(37,16,shade); WRITE(38,16,main);
                }
                if (!left) continue;
                WRITE(26,14,main); WRITE(25,15,main);
                if (opaque(highlight)) WRITE(26,15,highlight);
                WRITE(25,16,main); WRITE(26,16,shade); WRITE(27,16,shade);
                WRITE(27,17,main);
                if (common)
                    for (int y = 18; y <= 21; ++y) WRITE(27,y,shade);
            }
#undef WRITE
#undef SITE
        }
    }
    return (int)recipe;
}
