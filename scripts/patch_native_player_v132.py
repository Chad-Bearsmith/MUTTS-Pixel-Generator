"""Expose Unity preview controls and remember the scene's CharacterControls instance."""
import argparse
from pathlib import Path

import patch_native_player_v131 as previous

ROOT = previous.ROOT
k, w = previous.k, previous.w
BASE_SHA256 = '7ea1413c76a4d8b504ed210c76afc2b29d2ec21b1c88c68057d68970bfb073ee'
CONTROLS_START = 50014
METHODS = {
    'mutts_enable_behaviour': 5046,
    'mutts_animator_play': 34324,
    'mutts_animator_hash': 8341,
    'mutts_animator_has_state': 17150,
    'mutts_preview_fire': 12825,
    'mutts_option_text': 564,
    'mutts_option_image': 707,
    'mutts_refresh_dropdown': 2780,
    'mutts_rect_size': 1094,
    'mutts_anchor_min': 1183,
    'mutts_anchor_max': 1148,
    'mutts_pivot': 3055,
}


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    count, start = w.ul(parts[6], 0)
    parts[6] = w.uleb(count + 1) + parts[6][start:] + bytes.fromhex('7f 01 41 00 0b')
    bodies = w.code_bodies(parts[10])
    idx = CONTROLS_START - w.DEF_FUNCS
    assert bodies[idx].startswith(bytes.fromhex('00 41 b1 e7 ee 01'))
    bodies[idx] = bodies[idx][:1] + k.local(0) + k.op(0x24, count) + bodies[idx][1:]
    parts[10] = k.tail.code(bodies)
    n, start = w.ul(parts[7], 0)
    entries = [(name, 0, idx) for name, idx in METHODS.items()]
    entries.append(('mutts_character_controls', 3, count))
    exports = bytearray(w.uleb(n + len(entries)) + parts[7][start:])
    for name, kind, idx in entries:
        exports.extend(w.uleb(len(name)) + name.encode('ascii') + bytes([kind]) + w.uleb(idx))
    parts[7] = bytes(exports)
    return k.tail.module(parts.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
