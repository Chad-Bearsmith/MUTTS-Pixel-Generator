"""Route preview shortcuts to Unity's character controller and keep horizontal movement in place."""
import argparse
from pathlib import Path

import patch_native_player_v132 as previous

ROOT = previous.ROOT
k, w = previous.k, previous.w
BASE_SHA256 = '80eefeb2eff1ef44520f7421de4848fdfb848bf879e649c4813b0d9dbce0714c'
UPDATE, MOVE, ATTACK, FIXED = 50013, 9190, 22118, 50018
METHODS = {
    'mutts_text_alignment': 11214,
    'mutts_text_size': 71459,
    'mutts_position': 1861,
    'mutts_main_camera': 4524,
    'mutts_project': 14131,
    'mutts_face': 9191,
    'mutts_character_idle': 12827,
}


def positive_i32(value):
    encoded = w.uleb(value)
    if encoded[-1] & 0x40:
        encoded = encoded[:-1] + bytes([encoded[-1] | 0x80, 0])
    return b'\x41' + encoded


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    count, start = w.ul(parts[6], 0)
    parts[6] = w.uleb(count + 3) + parts[6][start:] + bytes.fromhex('7f 01 41 00 0b') * 3
    held, down, up = range(count, count + 3)
    label = b'mutts_character_controls\x03'
    assert parts[7].count(label) == 1
    controls, _ = w.ul(parts[7], parts[7].index(label) + len(label))
    get = lambda slot: k.op(0x23, slot)
    registered = k.local(0) + get(controls) + b'\x46'
    bodies = w.code_bodies(parts[10])
    # Preserve the original Input call for any other character. A very short
    # tap still supplies a held sample on the update that consumes its press.
    for function, keys, query, slot in [
        (UPDATE, b'irbcdnh', 1138, down), (UPDATE, b'l', 8394, up),
        (ATTACK, b'jspo', 1138, down), (ATTACK, b'fq', 1651, held),
        (MOVE, (273, 274, 275, 276), 1651, held),
    ]:
        idx = function - w.DEF_FUNCS
        for key in keys:
            bit = key - 97 if key < 273 else key - 273 + 26
            original = positive_i32(key) + k.NULL + k.op(0x10, query)
            value = get(slot) + (get(down) + b'\x72' if slot == held else b'')
            masked = value + positive_i32(1 << bit) + b'\x71'
            bodies[idx] = k.v98.replace_once(bodies[idx], original,
                registered + b'\x04\x7f' + masked + b'\x05' + original + b'\x0b')
    idx = UPDATE - w.DEF_FUNCS
    assert bodies[idx].endswith(b'\x0b')
    bodies[idx] = bodies[idx][:-1] + registered + b'\x04\x40' + k.NULL + k.op(0x24, down) + k.NULL + k.op(0x24, up) + b'\x0b\x0b'
    idx = FIXED - w.DEF_FUNCS
    # The original controller computes facing and stance from horizontal input.
    # Zero only its final x velocity; the vertical jump and landing use physics.
    editor_controller = get(controls) + b'\x04\x7f' + get(controls) + bytes.fromhex('28 02 10 20 00 46 05 41 00 0b')
    # Local 0 becomes the rigidbody just before the velocity write. Gate the
    # change while it still holds the controller instance.
    load_rigidbody = bytes.fromhex('20 00 28 02 2c 21 00')
    stop_x = editor_controller + bytes.fromhex('04 40 43 00 00 00 00 21 04 0b')
    bodies[idx] = k.v98.replace_once(bodies[idx], load_rigidbody, stop_x + load_rigidbody)
    run = k.op(0x10, 22135)
    walk = k.op(0x41, 2) + k.local(0) + k.op(0x10, 3051)
    # Both calls take the animation component. Match the complete original
    # invocation, including its unused IL2CPP method parameter.
    original = bytes.fromhex('20 07 20 00') + run
    bodies[idx] = k.v98.replace_once(bodies[idx], original,
        editor_controller + get(held) + positive_i32(1 << 30) + b'\x71\x45\x71\x04\x40' +
        k.local(7) + walk + b'\x05' + original + b'\x0b')
    parts[10] = k.tail.code(bodies)
    n, start = w.ul(parts[7], 0)
    entries = [(name, 0, method) for name, method in METHODS.items()]
    entries += [('mutts_keys_' + name, 3, slot) for name, slot in zip(('held','down','up'), (held, down, up))]
    exports = bytearray(w.uleb(n + len(entries)) + parts[7][start:])
    for name, kind, index in entries:
        exports.extend(w.uleb(len(name)) + name.encode('ascii') + bytes([kind]) + w.uleb(index))
    parts[7] = bytes(exports)
    return k.tail.module(parts.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
