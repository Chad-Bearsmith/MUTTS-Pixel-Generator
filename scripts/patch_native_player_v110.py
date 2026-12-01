"""Mask animation tails on the private Body copy selected by the v98 Alien gate."""
import argparse
import json
from pathlib import Path

import patch_native_player_v109 as previous
from generate_alien_masks_v110 import HEIGHT, OUTPUT as MASKS, TILE, WIDTH

ROOT = Path(__file__).resolve().parents[1]
BASE_SHA256 = '88f1fca6c02b22f3fd0a64376ed9c93485140d1e6be9377c9ec2bdd323f11a75'
keyed = previous.keyed
wasm = keyed.wasm
ITEMS = {'Both lizards': (2, 8), 'Fire Lizard': (2,), 'Lizard': (8,),
         'Furry': (7,), 'Merman': (9,), 'Werewolf': (10,)}


def mask_function():
    groups = json.loads(MASKS.read_text())
    assert groups.keys() == ITEMS.keys()
    code = bytearray(b'\x00')  # no additional locals; parameters are item ID and owned Color32[]
    for name, templates in groups.items():
        for index, item in enumerate(ITEMS[name]):
            code.extend(keyed.local(0) + keyed.op(0x41, item) + b'\x46')  # item == id
            if index:
                code.append(0x72)  # or
        code.extend(b'\x04\x40')  # if
        for entry in templates:
            for row, col, left, top in entry['placements']:
                assert 1 <= row <= 14 and 1 <= col <= 9 and (row, col) != (1, 1)
                for dy, line in enumerate(entry['bitmap']):
                    for dx, pixel in enumerate(line):
                        if pixel == '.':
                            continue
                        x, y = left + dx, top + dy
                        assert pixel == '#' and 0 <= x < TILE and 0 <= y < TILE and row * TILE + y < HEIGHT
                        i = (HEIGHT - 1 - row * TILE - y) * WIDTH + (col - 1) * TILE + x
                        # The v98 gate already validated the full managed array.
                        code.extend(keyed.local(1) + keyed.NULL + b'\x36\x02' + wasm.uleb(16 + 4 * i))
        code.append(0x0b)
    code.append(0x0b)
    return bytes(code)


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert keyed.tail.sha256(baseline) == BASE_SHA256
    sections = wasm.sections(baseline)
    before = dict(sections)
    bodies = wasm.code_bodies(before[10])
    count, start = wasm.ul(before[3], 0)
    assert count == len(bodies)
    _, start_types = wasm.ul(before[1], 0)
    # Existing type 3 is (i32, i32) -> void.
    assert before[1][start_types:].startswith(bytes.fromhex('60 02 7f 7f 01 7f 60 03 7f 7f 7f 01 7f '
                                                            '60 03 7f 7f 7f 00 60 02 7f 7f 00'))
    fn = count + wasm.DEF_FUNCS
    builder = keyed.BUILDER - wasm.DEF_FUNCS
    apply_idle = keyed.local(15) + keyed.local(17) + keyed.local(16) + keyed.op(0x10, keyed.v98.TAIL)
    # Only the application call receives an owned Body; leave the clone query alone.
    # v98 returns success here only for Alien Armor, a tailed Body, and a valid copy.
    selected = keyed.local(15) + keyed.NULL * 4 + keyed.op(0x10, fn - 2)  # v106 item-key lookup
    apply_poses = b'\x04\x40' + selected + keyed.local(16) + keyed.op(0x10, fn) + b'\x0b'
    bodies[builder] = keyed.v98.replace_once(bodies[builder], apply_idle + b'\x1a', apply_idle + apply_poses)
    bodies.append(mask_function())
    updates = {3: wasm.uleb(count + 1) + before[3][start:] + b'\x03', 10: keyed.tail.code(bodies)}
    return keyed.tail.module((sid, updates.get(sid, data)) for sid, data in sections)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
