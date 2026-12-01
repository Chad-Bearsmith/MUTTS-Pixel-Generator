"""Remove verified excess arm texels in crouch, crawl, Jab and jump poses."""
import argparse
from pathlib import Path

import patch_native_player_v127 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_arm_details_v128.wasm'
BASE_SHA256 = '33af11ff95f0aa3307a6afbc8a178b6869618b208ca6b4f3f633df85eda943f1'
k, w = previous.k, previous.w


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    compiled = dict(w.sections(HELPER.read_bytes()))
    assert compiled[1] == bytes.fromhex('01 60 03 7f 7f 7f 01 7f')
    assert compiled[3] == b'\x01\x00' and not set(compiled).intersection((8, 9, 11, 12))
    bodies = w.code_bodies(parts[10])
    count, offset = w.ul(parts[3], 0)
    assert count == len(bodies)
    builder = k.BUILDER - w.DEF_FUNCS
    # v127 retains both the selected unarmed source and its private clone.
    # Apply the new frame checks at the same point before the arm is layered.
    args = k.key(k.BODY) + k.local(30) + k.local(2)
    old_call = args + k.op(0x10, count + w.DEF_FUNCS - 1) + b'\x1a'
    new_call = args + k.op(0x10, count + w.DEF_FUNCS) + b'\x1a'
    bodies[builder] = k.v98.replace_once(bodies[builder], old_call, old_call + new_call)
    bodies.append(w.body_from_helper(HELPER))
    parts[3] = w.uleb(count + 1) + parts[3][offset:] + b'\x01'
    parts[10] = k.tail.code(bodies)
    return k.tail.module(parts.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
