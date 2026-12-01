"""Handle missing arm textures and empty layer lists when rebuilding an outfit."""
import argparse
from pathlib import Path

import patch_native_player_v130 as previous

ROOT = previous.ROOT
k, w = previous.k, previous.w
BASE_SHA256 = '7d6852a8955e72807bf1aa60974281cd1e0d665002cfc79a21db639952092790'
ARM_LOOKUP = bytes.fromhex('20 09 28 02 00 41 00 20 03 10 f9 0f')
CLONE = bytes.fromhex('41 b4 bd bc 01 28 02 00 10 e4 47')


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    bodies = w.code_bodies(parts[10])
    builder = k.BUILDER - w.DEF_FUNCS
    body = bodies[builder]
    # Local 30 already retains the original unarmed arm for the v127–129
    # corrections. Both lookups can yield null when Body visibility is off.
    retain = k.op(0x22, 30)
    optional = retain + b'\x04\x7f' + k.local(30) + CLONE + b'\x05' + k.NULL + b'\x0b'
    for save in (retain, b''):
        body = k.v98.replace_once(body, ARM_LOOKUP + save + CLONE, ARM_LOOKUP + optional)
    bodies[builder] = body
    # The builder's private MergeLayers already allocates a zeroed Color[]
    # and uploads it after enumerating the list. Allow a valid empty list to
    # take that path, so hiding the final item replaces the previous texture.
    merge = 71956 - w.DEF_FUNCS
    require_layers = bytes.fromhex('02 7f 02 40 20 01 28 02 0c 04 40')
    require_list = bytes.fromhex('02 7f 02 40 20 01 04 40')
    bodies[merge] = k.v98.replace_once(bodies[merge], require_layers, require_list)
    parts[10] = k.tail.code(bodies)
    return k.tail.module(parts.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
