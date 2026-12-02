"""Register v4 artwork corrections in the pinned v135 player."""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import patch_native_player_v135 as previous

ROOT, k, w = previous.ROOT, previous.k, previous.w
BASE_SHA256 = '687eebf925e7ef462ef7182e6ecde120ba93d33ef3216b7fb6997d84bd0923ef'
ART = ROOT / 'prototype'
BODY = ART / 'body_pixels_v136.json'
SLASH = ART / 'slash_masks_v136.json'
DRAGON = ART / 'native_drakosha_v136.wasm'
JOINS = ART / 'native_joins_v136.wasm'
ITEMS = {'FireLizard': 2, 'Furry': 7, 'Lizard': 8, 'Merman': 9, 'Werewolf': 10}


def pixel(x, y):
    assert 0 <= x < 576 and 0 <= y < 928
    return (927 - y) * 576 + x


def rebuild_helpers(zig):
    masks = json.loads(BODY.read_text())
    tail = []
    for y, left, end in masks['drakoshaTailSpans']:
        tail.extend(f'body[{pixel(x, y)}] = 0;' for x in range(left, end))
    joins = []
    for name, shades in masks['armedBodyFills'].items():
        joins.append(f'if (item == {ITEMS[name]}) {{')
        for shade in shades:
            joins.append(f'color = body[{pixel(*shade["donor"])}];')
            joins.extend(f'fill(body, gun, {pixel(x, y)}, color);' for x, y in shade['targets'])
        joins.append('}')
    with tempfile.TemporaryDirectory() as tmp:
        for helper, lines in [(DRAGON, tail), (JOINS, joins)]:
            include = Path(tmp) / 'reviewed_pixels.inc'
            include.write_text('\n'.join(lines) + '\n')
            subprocess.run([zig, 'cc', '--target=wasm32-freestanding', '-O2',
                            '-fno-builtin', '-fno-jump-tables', '-nostdlib', '-I', tmp,
                            '-Wl,--no-entry', '-Wl,--import-memory', '-Wl,--strip-all',
                            '-o', str(helper), str(helper.with_suffix('.c'))], check=True)


def build(baseline=None):
    data = previous.build() if baseline is None else baseline
    assert k.tail.sha256(data) == BASE_SHA256
    sections = dict(w.sections(data))
    bodies = w.code_bodies(sections[10])
    first = w.DEF_FUNCS + len(bodies)
    old = previous.catalogue()
    expanded = old[:-1] + previous.catalogue(json.loads(SLASH.read_text()))
    old_segment = b'\x01' + w.uleb(len(old)) + old
    assert sections[11].endswith(old_segment)
    sections[11] = sections[11][:-len(old_segment)] + b'\x01' + w.uleb(len(expanded)) + expanded
    dispatch = bodies[-1]
    for a, b, count in [(len(old), len(expanded), 1),
                        ((len(old) + 15) & ~15, (len(expanded) + 15) & ~15, 2)]:
        assert dispatch.count(previous.const(a)) == count
        dispatch = dispatch.replace(previous.const(a), previous.const(b))
    bodies[-1] = dispatch

    for helper in (DRAGON, JOINS):
        unit = dict(w.sections(helper.read_bytes()))
        assert unit[1] == bytes.fromhex('01 60 03 7f 7f 7f 01 7f') and unit[3] == b'\x01\x00'
        assert not set(unit) & {8, 9, 11, 12}
        bodies.append(w.body_from_helper(helper))
    # Query and apply through the original private Body clone gate.
    gate = k.v98.TAIL - w.DEF_FUNCS
    groups, pos = w.ul(bodies[gate], 0)
    for _ in range(groups):
        _, pos = w.ul(bodies[gate], pos)
        pos += 1
    args = k.local(0) + k.local(1) + k.local(2)
    handled = args + k.op(16, first) + bytes.fromhex('04 40 41 01 0f 0b')
    bodies[gate] = bodies[gate][:pos] + handled + bodies[gate][pos:]

    # The v109 call already has the exact Body ID, private clone, firearm,
    # and non-Alien armor gate. Give earlier repairs priority over new fills.
    args = k.key(k.BODY) + k.NULL * 4 + k.op(16, 71941) + k.local(16) + k.local(13)
    call = args + k.op(16, 71942) + b'\x1a'
    builder = k.BUILDER - w.DEF_FUNCS
    bodies[builder] = k.v98.replace_once(bodies[builder], call, call + args + k.op(16, first + 1) + b'\x1a')
    n, pos = w.ul(sections[3], 0)
    sections[3] = w.uleb(n + 2) + sections[3][pos:] + b'\x01\x01'
    sections[10] = k.tail.code(bodies)
    return k.tail.module(sections.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zig', help='recompile the two pinned helpers')
    parser.add_argument('--base', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    args = parser.parse_args()
    if args.zig:
        rebuild_helpers(args.zig)
    args.output.write_bytes(build(args.base.read_bytes() if args.base else None))
