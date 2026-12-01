"""Restore the private Body tail in source-identified armed animation cells."""
import argparse
from pathlib import Path

import patch_native_player_v106 as keyed
import patch_native_player_v107 as catalog

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / 'prototype/native_pose_tails_v109.wasm'
BASE_SHA256 = '03c112f15db713ce54d52a77467510b109f896b1df33a5027792162aaefaaa06'
wasm = keyed.wasm


def build(baseline=None):
    baseline = catalog.build() if baseline is None else baseline
    assert keyed.tail.sha256(baseline) == BASE_SHA256
    sections = wasm.sections(baseline)
    before = dict(sections)
    helper = dict(wasm.sections(HELPER.read_bytes()))
    assert helper[1] == bytes.fromhex('01 60 03 7f 7f 7f 01 7f') and helper[3] == b'\x01\x00'
    imported_memory = b'\x01\x03env\x06memory\x02\x00'
    assert helper[2].startswith(imported_memory)
    _, end = wasm.ul(helper[2], len(imported_memory))
    assert end == len(helper[2])
    assert not set(helper) & {8, 9, 11, 12}

    bodies = wasm.code_bodies(before[10])
    count, start = wasm.ul(before[3], 0)
    assert count == len(bodies)
    pose_fn = wasm.DEF_FUNCS + count
    keyed_fn, idle_fn = pose_fn - 1, pose_fn - 2
    def invoke(index):
        return keyed.op(0x10, index)

    def selected(field):
        return keyed.key(field) + keyed.NULL * 4 + invoke(keyed_fn)

    # Reuse the v.106 selected-item query for Armor and Body. v.99 provides
    # the owned Body and original firearm immediately before the Alien mask.
    idle = keyed.local(15) + keyed.local(16) + keyed.local(13) + invoke(idle_fn) + b'\x1a'
    skip_alien = selected(keyed.ARMOR) + bytes.fromhex('41 04 47 04 40')
    pose = selected(keyed.BODY) + keyed.local(16) + keyed.local(13) + invoke(pose_fn) + b'\x1a'
    index = keyed.BUILDER - wasm.DEF_FUNCS
    bodies[index] = keyed.v98.replace_once(bodies[index], idle, idle + skip_alien + pose + b'\x0b')
    bodies.append(wasm.body_from_helper(HELPER))
    updates = {3: wasm.uleb(count + 1) + before[3][start:] + b'\x01', 10: keyed.tail.code(bodies)}
    return keyed.tail.module((sid, updates.get(sid, data)) for sid, data in sections)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
