"""Keep the authored Stels Pistol Block tile when Unity merges the firearm."""
import argparse
from pathlib import Path

import patch_native_player_v121 as previous

ROOT = previous.ROOT
BASE_SHA256 = '6cef6521f095a5acbbc747a6628eacc539fa4f24c10baa0df4b0d0e1f20d020c'
k, w = previous.k, previous.w


def patch_builder(body):
    # CharacterBuilder.Rebuild(forceMerge) clears duplicate firearm art only
    # when the character actually uses the separate firearm renderer.
    detached = k.local(0) + bytes.fromhex('28 02 0c 28 02 18 2d 00 20')
    assert body.count(detached + bytes.fromhex('45 0d 00 20 01 0d 00')) == 1
    clear_stels = k.key(k.FIREARM) + k.local(25) + k.local(13) + k.op(16, 71950) + b'\x1a'
    separate = detached + k.local(1) + bytes.fromhex('45 71 04 40')
    return k.v98.replace_once(body, clear_stels, separate + clear_stels + b'\x0b')


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    sections = dict(w.sections(baseline))
    bodies = w.code_bodies(sections[10])
    index = k.BUILDER - w.DEF_FUNCS
    bodies[index] = patch_builder(bodies[index])
    sections[10] = k.tail.code(bodies)
    return k.tail.module(sections.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
