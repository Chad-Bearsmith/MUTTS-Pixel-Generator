"""Extend the Shot 1 glove correction to six more verified armor keys."""
import argparse
from pathlib import Path

import patch_native_player_v125 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_armor_shot_glove_v126.wasm'
BASE_SHA256 = 'e12fac548da5d45811101f239fea118b71b7508970cb488ed444eb666a38848a'
w, k = previous.w, previous.k


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    compiled = dict(w.sections(HELPER.read_bytes()))
    assert compiled[1] == bytes.fromhex('01 60 03 7f 7f 7f 01 7f')
    assert compiled[3] == b'\x01\x00' and not set(compiled).intersection((8, 9, 11, 12))
    bodies = w.code_bodies(parts[10])
    assert bodies[-1] == w.body_from_helper(previous.HELPER)
    bodies[-1] = w.body_from_helper(HELPER)
    parts[10] = k.tail.code(bodies)
    return k.tail.module(parts.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
