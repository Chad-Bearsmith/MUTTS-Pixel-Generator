"""Restore the Lizard and Fire Lizard jump wrist for heads without the reptilian snout."""
import argparse
from pathlib import Path

import patch_native_player_v128 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_jump_wrist_v129.wasm'
BASE_SHA256 = '7385084d2370c661eadda65a653b0039c38c1c149ecb8c1bf8f3fe33e936b59b'
k, w = previous.k, previous.w


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    compiled = dict(w.sections(HELPER.read_bytes()))
    assert compiled[1] == bytes.fromhex('01 60 04 7f 7f 7f 7f 01 7f')
    assert compiled[3] == b'\x01\x00' and not set(compiled).intersection((8, 9, 11, 12))
    bodies = w.code_bodies(parts[10])
    count, offset = w.ul(parts[3], 0)
    assert count == len(bodies)
    builder = k.BUILDER - w.DEF_FUNCS
    # CharacterBuilder field 20 is the effective Head key. A hidden Head uses
    # the empty string. The existing arm hook retains both source and clone.
    args = k.key(k.BODY) + k.local(30) + k.local(2)
    old_call = args + k.op(0x10, count + w.DEF_FUNCS - 1) + b'\x1a'
    new_args = k.key(k.BODY) + k.key(20) + k.local(30) + k.local(2)
    new_call = new_args + k.op(0x10, count + w.DEF_FUNCS) + b'\x1a'
    bodies[builder] = k.v98.replace_once(bodies[builder], old_call, old_call + new_call)
    bodies.append(w.body_from_helper(HELPER))
    parts[3] = w.uleb(count + 1) + parts[3][offset:] + b'\x08'  # (i32 × 4) -> i32 in the pinned player
    parts[10] = k.tail.code(bodies)
    return k.tail.module(parts.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
