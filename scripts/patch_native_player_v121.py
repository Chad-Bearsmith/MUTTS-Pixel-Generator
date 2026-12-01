"""Restore the two Revolver Fire tiles on the private firearm layer."""
import argparse
from pathlib import Path

import patch_native_player_v120 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_revolver_fire_v121.wasm'
BASE_SHA256 = 'a35f79c817c02caf270feb94d6b49f8c7ed7566a8e449c155207c4b38bcfe3ee'
k, w = previous.k, previous.w


def patch_builder(body, helper):
    # The v119 call has both the immutable source and the new firearm clone,
    # before shield composition or hand recoloring.
    args = k.key(k.FIREARM) + k.local(25) + k.local(13)
    block = args + k.op(16, 71952) + b'\x1a'
    # The original loop below clears baked firing poses for a detached gun
    # unless forceMerge was requested. Only repair poses Unity will keep.
    detached = k.local(0) + bytes.fromhex('28 02 0c 28 02 18 2d 00 20')
    branch = detached + bytes.fromhex('45 0d 00 20 01 0d 00')
    assert body.count(branch) == 1
    keep = detached + bytes.fromhex('45 20 01 72 04 40')
    return k.v98.replace_once(body, block, block + keep + args + k.op(16, helper) + b'\x1a\x0b')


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
