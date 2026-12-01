"""Remove the duplicate Stels Pistol art from the private firearm in Block 1."""
import argparse
from pathlib import Path

import patch_native_player_v116 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_stels_block_v117.wasm'
BASE_SHA256 = 'd9ef48414e91f954ba4edafb4fd1b747ffa5f8624db1a0af3612e3b3a3ac89be'
k, w = previous.k, previous.w


def patch_builder(body, helper):
    # The v115 call has both the immutable source and the new firearm clone,
    # before shield composition or hand recoloring.
    args = k.key(k.FIREARM) + k.local(25) + k.local(13)
    roll = args + k.op(16, 71948) + b'\x1a'
    return k.v98.replace_once(body, roll, roll + args + k.op(16, helper) + b'\x1a')


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    sections = dict(w.sections(baseline))
    bodies = w.code_bodies(sections[10])
    count, offset = w.ul(sections[3], 0)
    assert count == len(bodies)
    helper = dict(w.sections(HELPER.read_bytes()))
    assert helper[1] == bytes.fromhex('01 60 03 7f 7f 7f 01 7f')
    assert helper[3] == b'\x01\x00' and not set(helper).intersection((8, 9, 11, 12))
    i = k.BUILDER - w.DEF_FUNCS
    bodies[i] = patch_builder(bodies[i], count + w.DEF_FUNCS)
    bodies.append(w.body_from_helper(HELPER))
    sections[3] = w.uleb(count + 1) + sections[3][offset:] + b'\x01'
    sections[10] = k.tail.code(bodies)
    return k.tail.module(sections.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
