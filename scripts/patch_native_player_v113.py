"""Apply reviewed pose-specific pixels to v112's validated private Armor copy."""
import argparse
import json
from pathlib import Path

import patch_native_player_v112 as previous

ROOT = previous.ROOT
SITES = ROOT / 'prototype/armor_pose_sites_v113.json'
BASE_SHA256 = 'f84304e763fe60edb999df145cec2dbb728e9ca39b77108f583d7a4226099a09'
k, w = previous.k, previous.w
# Coordinates are absolute on the top-down atlas. These are v106's live Armor donors.
RECIPES = {
    'Alien': (4, {'outline': (28, 83)}),
    'Angel': (5, {'wing': (25, 83)}),
    'Dracula': (6, {'outline': (28, 83), 'shade': (27, 86), 'highlight': (29, 338)}),
}


def offset(x, y):
    assert 0 <= x < 576 and 0 <= y < 928
    return 16 + 4 * ((927 - y) * 576 + x)


def memory_op(opcode, address, alignment):
    return bytes([opcode, alignment]) + w.uleb(address)


def alpha(pointer, address):
    return k.local(pointer) + memory_op(0x2d, address + 3, 0)  # i32.load8_u


def pose_function():
    # Parameters are recipe, private Armor and rendered firearm. Local 3 holds a donor.
    code = bytearray(b'\x01\x01\x7f')
    poses = json.loads(SITES.read_text())
    assert poses.keys() == RECIPES.keys()
    for name, frames in poses.items():
        recipe, donors = RECIPES[name]
        seen = set()
        code.extend(k.local(0) + k.op(0x41, recipe) + b'\x46\x04\x40')
        for role, (x, y) in donors.items():
            donor = offset(x, y)
            # A missing donor skips only its own color role.
            code.extend(alpha(1, donor) + k.op(0x41, 255) + b'\x46\x04\x40')
            code.extend(k.local(1) + memory_op(0x28, donor, 2) + k.op(0x21, 3))
            for pose in frames:
                r, c = pose['row'], pose['frame']
                assert 1 <= r <= 14 and 1 <= c <= 9 and (r, c) != (1, 1)
                assert pose['pixels'].keys() <= donors.keys()
                for x, y in pose['pixels'].get(role, []):
                    assert 0 <= x < 64 and 0 <= y < 64
                    address = offset(64 * (c - 1) + x, 64 * r + y)
                    assert address not in seen
                    seen.add(address)
                    # Only recolor the existing wing. Alien and Dracula fill holes.
                    owner_ok = (k.op(0x41, 255) + b'\x46') if name == 'Angel' else b'\x45'
                    code.extend(alpha(2, address) + b'\x45' + alpha(1, address) + owner_ok +
                                b'\x71\x04\x40' + k.local(1) + k.local(3) +
                                memory_op(0x36, address, 2) + b'\x0b')
            code.append(0x0b)
        code.append(0x0b)
    code.append(0x0b)
    return bytes(code)


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    sections = dict(w.sections(baseline))
    bodies = w.code_bodies(sections[10])
    count, start = w.ul(sections[3], 0)
    assert count == len(bodies)
    # Existing type 2 is (i32, i32, i32) -> void.
    _, types = w.ul(sections[1], 0)
    assert sections[1][types:].startswith(bytes.fromhex('60 02 7f 7f 01 7f 60 03 7f 7f 7f 01 7f 60 03 7f 7f 7f 00'))
    builder = k.BUILDER - w.DEF_FUNCS
    gun = k.local(previous.previous.OWNED)
    armor = k.local(k.ARMOR_COPY)
    call = armor + k.local(k.SHADOW_COPY) + k.local(14) + gun + k.op(16, 71945)
    extension = armor + gun + k.op(16, count + w.DEF_FUNCS)
    bodies[builder] = k.v98.replace_once(bodies[builder], call + b'\x1a', call + extension)
    bodies.append(pose_function())
    sections[3] = w.uleb(count + 1) + sections[3][start:] + b'\x02'
    sections[10] = k.tail.code(bodies)
    return k.tail.module(sections.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
