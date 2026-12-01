"""Recreate the reviewed animation masks from Unity's extracted sharedassets0.assets."""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

WIDTH, HEIGHT, TILE = 576, 928, 64
OUTPUT = Path(__file__).resolve().parents[1] / 'prototype/alien_tail_masks_v110.json'
# First byte of each original bottom-up RGBA32 Body texture.
SOURCES = {
    'Orc': (284851176, 'd9783e2febe28069e85ed0bd28d1f741f26bef31701ec29fd8a901b831d05ff8'),
    'Werewolf': (119966380, '7f71c033b7a2afb62d10bff8f1a74dd21cfb656b6e0a8bd8a561d80887367be8'),
    'Furry': (299818796, '70b876d10c80f2c1e3b92dbe3976233ef1b124315ad7f65c89ec8bc0f1ed8183'),
    'Merman': (137072244, '4b464a749ffc7dd64067585670aee6a7c35e397bbeb2622bc53110203383f255'),
    'Lizard': (87892580, 'e7dd24f6a6056144d259d80b9d6adbb7715513555492d67fd7b33a9bfd3732df'),
    'Fire Lizard': (162731072, 'dfb9e90b79ba7e6a58770d50441be3f4a2116d155b0e27b98585c324c6cb9f17'),
}


def visible(file, offset, digest):
    file.seek(offset)
    data = file.read(WIDTH * HEIGHT * 4)
    assert hashlib.sha256(data).hexdigest() == digest
    cells = defaultdict(set)
    for i, alpha in enumerate(data[3::4]):
        if alpha:
            x, y = i % WIDTH, HEIGHT - 1 - i // WIDTH
            row, col = y // TILE, x // TILE + 1
            if row and (row, col) != (1, 1):
                cells[row, col].add((x % TILE, y % TILE))
    return cells


def shapes(cells):
    groups = defaultdict(list)
    for (row, col), points in sorted(cells.items()):
        if not points:
            continue
        xs, ys = zip(*points)
        left, top = min(xs), min(ys)
        bitmap = tuple(''.join('#' if (x, y) in points else '.' for x in range(left, max(xs) + 1))
                       for y in range(top, max(ys) + 1))
        groups[bitmap].append([row, col, left, top])
    return [{'bitmap': bitmap, 'placements': placements} for bitmap, placements in groups.items()]


def generate(file):
    sources = {name: visible(file, *info) for name, info in SOURCES.items()}
    # Orc, Vampire and Zombie A share the tailless torso silhouette in these poses.
    core = sources.pop('Orc')
    masks = {name: {cell: pixels - core[cell] for cell, pixels in cells.items()}
             for name, cells in sources.items()}

    # In Roll 3, Furry also has a separate six-pixel detail to the right of the torso.
    cell = (14, 3)
    detail = {(x, 19) for x in range(36, 41)} | {(41, 18)}
    assert detail <= masks['Furry'][cell]
    masks['Furry'][cell] -= detail

    # The lizards share the same tail, but Fire Lizard has additional torso art
    # in the Roll strip. Only the outline at the joint in Roll 9 differs.
    green, fire = masks.pop('Lizard'), masks.pop('Fire Lizard')
    masks['Both lizards'] = {cell: pixels & fire[cell] for cell, pixels in green.items()}
    cell = (14, 9)
    assert green[cell] - fire[cell] == {(27, 23)} and fire[cell] - green[cell] == {(26, 18)}
    masks['Lizard'] = {cell: green[cell] - fire[cell]}
    masks['Fire Lizard'] = {cell: fire[cell] - green[cell]}
    return {name: shapes(cells) for name, cells in masks.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assets', type=Path)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args()
    with args.assets.open('rb') as file:
        groups = generate(file)
    # Keep one distinct template and its placements together for review.
    sections = [f'  {json.dumps(name)}: [\n' + ',\n'.join('    ' + json.dumps(group) for group in groups[name]) + '\n  ]'
                for name in groups]
    args.output.write_text('{\n' + ',\n'.join(sections) + '\n}\n')
