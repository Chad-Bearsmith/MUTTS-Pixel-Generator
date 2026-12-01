"""Bound the scene character's travel and expose the completed Unity atlas."""
import argparse
from pathlib import Path

import patch_native_player_v133 as previous

ROOT, k, w = previous.ROOT, previous.k, previous.w
BASE_SHA256 = '4fc2568d1455c03a5e006df1c80305301a0435700828fad3e40cbf131dcf54a5'
BUTTON_PRESS, BUILDER = 17081, 5031


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    count, start = w.ul(parts[6], 0)
    button, left, right, capture = range(count, count + 4)
    parts[6] = (w.uleb(count + 4) + parts[6][start:] + bytes.fromhex('7f 01 41 00 0b')
                + bytes.fromhex('7d 01 43 00 00 00 00 0b') * 2 + bytes.fromhex('7f 01 41 00 0b'))
    def exported_global(name):
        label = name.encode() + b'\x03'
        assert parts[7].count(label) == 1
        return w.ul(parts[7], parts[7].index(label) + len(label))[0]

    bodies = w.code_bodies(parts[10])
    idx = BUTTON_PRESS - w.DEF_FUNCS
    original = k.local(0) + k.op(0x23, exported_global('mutts_export_button')) + b'\x46\x04\x40'
    dispatch = (k.local(0) + k.op(0x23, button) + b'\x46\x04\x40\x41\x02'
                + k.op(0x24, exported_global('mutts_export_pending')) + b'\x0f\x0b')
    bodies[idx] = k.v98.replace_once(bodies[idx], original, dispatch + original)
    idx = previous.FIXED - w.DEF_FUNCS
    # The v133 guard already limits this block to the editor character.
    # Constrain the next physics step using its current world x and fixed dt.
    # The existing 48-byte stack frame has 12 free scratch bytes at +32 here.
    scratch = k.local(1) + k.op(0x41, 32) + b'\x6a'
    position = scratch + k.local(0) + k.NULL + k.op(0x10, 731) + k.NULL + k.op(0x10, 1861)
    def limit(slot):
        return k.op(0x23, slot) + scratch + b'\x2a\x02\x00\x93' + k.NULL + k.op(0x10, 3928) + b'\x95'
    # The original controller uses a single horizontal speed. Halve it for Walk.
    held = k.op(0x23, exported_global('mutts_keys_held'))
    speed = (k.local(4) + held + previous.positive_i32(1 << 30) + b'\x71\x04\x7d'
             + bytes.fromhex('43 00 00 80 3f 05 43 00 00 00 3f 0b 94'))
    original = bytes.fromhex('43 00 00 00 00 21 04 0b 20 00 28 02 2c 21 00')
    bodies[idx] = k.v98.replace_once(bodies[idx], original,
        k.op(0x23, left) + k.op(0x23, right) + b'\x5d\x04\x7d' + position
        + speed + limit(left) + b'\x97' + limit(right) + b'\x96\x05'
        + bytes.fromhex('43 00 00 00 00 0b') + original[5:])
    # Capture the completed texture before Rebuild clears its top-left 32x32
    # firearm tile on the CPU. Unity has already uploaded the intact texture.
    # Copy into caller-owned memory immediately; no unrooted managed pointer
    # survives another Unity allocation. The following block reassigns local 2.
    idx = BUILDER - w.DEF_FUNCS
    store_texture = k.op(0x10, 71956) + bytes.fromhex('36 02 4c')
    size = 576 * 928
    read_pixels = k.key(76) + k.NULL + k.op(0x10, 6134) + k.op(0x22, 2)
    array_length = k.local(2) + bytes.fromhex('28 02 0c')
    copy_rgba = (k.op(0x23, capture) + k.local(2) + previous.positive_i32(16) + b'\x6a'
                 + previous.positive_i32(4 * size) + bytes.fromhex('fc 0a 00 00'))
    snapshot = (k.op(0x23, capture) + b'\x04\x40' + read_pixels + b'\x04\x40'
                + array_length + previous.positive_i32(size) + b'\x46\x04\x40'
                + copy_rgba + k.NULL + k.op(0x24, capture) + b'\x0b' * 3)
    bodies[idx] = k.v98.replace_once(bodies[idx], store_texture, store_texture + snapshot)
    parts[10] = k.tail.code(bodies)
    entries = [('mutts_atlas_button', 3, button), ('mutts_left_limit', 3, left),
               ('mutts_right_limit', 3, right), ('mutts_world_position', 0, 5040),
               ('mutts_velocity', 0, 11329), ('mutts_build_outfit', 0, 5031),
               ('mutts_capture_rgba', 3, capture)]
    n, start = w.ul(parts[7], 0)
    parts[7] = w.uleb(n + len(entries)) + parts[7][start:] + b''.join(
        w.uleb(len(name)) + name.encode() + bytes([kind]) + w.uleb(index)
        for name, kind, index in entries)
    return k.tail.module(parts.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
