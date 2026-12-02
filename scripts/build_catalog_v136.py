"""Build the v136 Unity data from the pinned player and reviewed package PNGs."""
import argparse
from bisect import bisect_right
import ctypes
from ctypes.util import find_library
import hashlib
import io
import json
import re
from pathlib import Path
import struct
import tarfile

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'prototype/catalog_v136.json'
BASE = ROOT / 'game/Build/WebGL.data'
BASE_HASH = '4f5ca8b0a0fa4fc894ae25c434bf31c821da4360d6f3ff9e93d1b7e8bd8cfc62'
SIZE = 576 * 928 * 4
BLOCK = 131072


def align(size, boundary):
    return (size + boundary - 1) // boundary * boundary


def cstring(stream):
    value = bytearray()
    while (ch := stream.read(1)) != b'\0':
        if not ch:
            raise ValueError('Unterminated Unity string')
        value.extend(ch)
    return bytes(value)


def png_textures(package):
    from PIL import Image
    catalog = json.loads(CATALOG.read_text())
    textures = {}
    groups = {}
    with tarfile.open(package, 'r|gz') as archive:
        for member in archive:
            guid, _, field = member.name.partition('/')
            if not member.isfile() or field not in ('pathname', 'asset'):
                continue
            groups.setdefault(guid, {})[field] = archive.extractfile(member).read()
    parent = 'Assets/PixelFantasy/PixelHeroes/FantasyHeroes/Sprites/'
    for group in groups.values():
        path = group.get('pathname', b'').decode().partition('\n')[0]
        if not path.startswith(parent) or not path.endswith('.png'):
            continue
        layer, _, item = path[len(parent):-4].partition('/')
        if item not in catalog.get(layer, {}):
            continue
        with Image.open(io.BytesIO(group['asset'])) as sprite:
            assert sprite.format == 'PNG' and sprite.size == (576, 928)
            pixels = sprite.convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
        assert hashlib.sha256(pixels).hexdigest() == catalog[layer][item]
        assert (layer, item) not in textures
        textures[layer, item] = pixels
    assert len(textures) == sum(map(len, catalog.values()))
    return catalog, textures


class Bundle:
    """Keep original UnityFS compressed blocks when copying unchanged ranges."""
    def __init__(self, source):
        self.source = source
        self.lz4 = ctypes.CDLL(find_library('lz4'))
        stream = io.BytesIO(source)
        assert cstring(stream) == b'UnityFS' and stream.read(4) == struct.pack('>I', 8)
        cstring(stream)
        cstring(stream)
        self.prefix = source[:stream.tell()]
        size, compressed, size_index, self.flags = struct.unpack('>QIII', stream.read(20))
        assert size == len(source) and self.flags == 579
        stream.seek(align(stream.tell(), 16))
        index = io.BytesIO(self.decode(stream.read(compressed), size_index))
        index.seek(16)
        count, = struct.unpack('>I', index.read(4))
        self.original = [struct.unpack('>IIH', index.read(10)) for _ in range(count)]
        count, = struct.unpack('>I', index.read(4))
        self.files = [(*struct.unpack('>QQI', index.read(20)), cstring(index)) for _ in range(count)]
        self.starts = [0]
        self.compressed = [align(stream.tell(), 16)]
        for raw, encoded, compression in self.original:
            assert compression in (2, 3)
            self.starts.append(self.starts[-1] + raw)
            self.compressed.append(self.compressed[-1] + encoded)
        self.blocks = []
        self.output = bytearray()

    def decode(self, encoded, length):
        out = ctypes.create_string_buffer(length)
        assert self.lz4.LZ4_decompress_safe(encoded, out, len(encoded), length) == length
        return out.raw

    def encode(self, data):
        out = ctypes.create_string_buffer(self.lz4.LZ4_compressBound(len(data)))
        size = self.lz4.LZ4_compress_default(bytes(data), out, len(data), len(out))
        assert size > 0
        return out.raw[:size]

    def append(self, data):
        for i in range(0, len(data), BLOCK):
            chunk = data[i:i + BLOCK]
            encoded = self.encode(chunk)
            self.blocks.append((len(chunk), len(encoded), 2))
            self.output.extend(encoded)

    def ranges(self, start, length):
        end = start + length
        while start < end:
            i = bisect_right(self.starts, start) - 1
            stop = min(end, self.starts[i + 1])
            yield i, start - self.starts[i], stop - self.starts[i]
            start = stop

    def encoded(self, i):
        return self.source[self.compressed[i]:self.compressed[i + 1]]

    def read(self, offset, length):
        return b''.join(self.decode(self.encoded(i), self.original[i][0])[a:b]
                        for i, a, b in self.ranges(offset, length))

    def copy(self, offset, length):
        for i, a, b in self.ranges(offset, length):
            encoded = self.encoded(i)
            if a == 0 and b == self.original[i][0]:
                self.blocks.append(self.original[i])
                self.output.extend(encoded)
            else:
                self.append(self.decode(encoded, self.original[i][0])[a:b])

    def finish(self, files):
        index = (bytes(16) + struct.pack('>I', len(self.blocks)) +
                 b''.join(struct.pack('>IIH', *block) for block in self.blocks) +
                 struct.pack('>I', len(files)) +
                 b''.join(struct.pack('>QQI', o, n, f) + name + b'\0' for o, n, f, name in files))
        compressed = self.encode(index)
        header_end = align(len(self.prefix) + 20, 16)
        data_start = align(header_end + len(compressed), 16)
        header = self.prefix + struct.pack('>QIII', data_start + len(self.output),
                                            len(compressed), len(index), self.flags & ~63 | 2)
        return (header.ljust(header_end, b'\0') + compressed).ljust(data_start, b'\0') + self.output


def item_sort_key(texture):
    # Unity removes equipment tags and spaces camel-case names for display.
    label = re.sub(r'\[\w+\]', '', texture)
    label = re.sub(r'([a-z])([A-Z])', r'\1 \2', label).strip().casefold()
    # The original Crossbow texture starts with a Cyrillic capital Es.
    label = label.replace('с', 'c')
    return tuple(int(part) if i % 2 else part
                 for i, part in enumerate(re.split(r'(\d+)', label)))


def resource_texture_offsets(bundle):
    offset, size, _, _ = next(entry for entry in bundle.files if entry[3] == b'resources.assets')
    header = bundle.read(offset, 22240)
    _, file_size, data = struct.unpack_from('>IQQ', header, 20)
    count, = struct.unpack_from('<I', header, 448)
    assert (size, data, count) == (file_size, len(header), 901)
    return {key: offset + data + start
            for key, start, _, kind in struct.iter_unpack('<qqIi', header[452:452 + 24 * count])
            if kind == 0}  # Texture2D in resources.assets


def extend_collection(bundle, offset, size, catalog, textures, alphabetize=False):
    # Pinned Unity 2021 serialized file. Its existing object IDs and offsets
    # relative to the data section stay fixed, including all cross-file links.
    header = bytearray(bundle.read(offset, 12112))
    metadata, original_size, data = struct.unpack_from('>IQQ', header, 20)
    assert size == original_size and data == len(header) and metadata == 12058
    table_end, object_count = 11880, 480
    table_start = table_end - 24 * object_count
    count_at = 354
    assert struct.unpack_from('<I', header, count_at)[0] == object_count
    assert align(count_at + 4, 4) == table_start
    objects = {}
    for pos in range(table_start, table_end, 24):
        key, start, length, kind = struct.unpack_from('<qqIi', header, pos)
        objects[key] = (start, length, kind, pos)
    coll_start, coll_size, _, record = objects[477]
    collection = bundle.read(offset + data + coll_start, coll_size)
    assert collection[32:48] == b'SpriteCollection'
    # Clone just the Unity texture settings of the first Body atlas (DarkElf).
    tex_start, tex_size, tex_type, _ = objects[363]
    template = bundle.read(offset + data + tex_start, 100)
    assert template[4:11] == b'DarkElf' and tex_size == 12 + 88 + SIZE + 16
    settings = template[12:100]
    trailer = bundle.read(offset + data + tex_start + tex_size - 16, 16)
    added_names = {}
    if alphabetize:
        locations = {
            0: {key: offset + data + obj[0] for key, obj in objects.items() if obj[2] == tex_type},
            4: resource_texture_offsets(bundle),
        }

        def reference_sort_key(reference):
            if reference in added_names:
                return item_sort_key(added_names[reference])
            file_id, key = reference
            pointer = locations[file_id][key]
            length, = struct.unpack('<I', bundle.read(pointer, 4))
            assert 0 < length < 256
            return item_sort_key(bundle.read(pointer + 4, length).decode('utf8'))

    pos = 52
    updated = bytearray(collection[:pos])
    additions = bytearray()
    entries = bytearray()
    payload_size = size - data

    def append_object(content):
        start = align(payload_size + len(additions), 8)
        additions.extend(bytes(start - payload_size - len(additions)))
        additions.extend(content)
        return start

    for _ in range(16):
        start = pos
        length, = struct.unpack_from('<I', collection, pos)
        layer = collection[pos + 4:pos + 4 + length].decode()
        pos = align(pos + 4 + length, 4) + 12
        updated.extend(collection[start:pos])
        count, = struct.unpack_from('<I', collection, pos)
        names = catalog.get(layer, {})
        updated.extend(struct.pack('<I', count + len(names)))
        references = list(struct.iter_unpack('<iq', collection[pos + 4:pos + 4 + count * 12]))
        pos += 4 + count * 12
        for name in names:
            key = object_count + len(entries) // 24 + 1
            text = name.encode('ascii')
            content = (struct.pack('<I', len(text)) + text.ljust(align(len(text), 4), b'\0') +
                       settings + textures[layer, name] + trailer)
            entries.extend(struct.pack('<qqIi', key, append_object(content), len(content), tex_type))
            references.append((0, key))
            added_names[0, key] = name
        if alphabetize:
            # Sort the references themselves, so Unity creates both icons and
            # selection callbacks from the same order. Empty is added by Unity.
            references.sort(key=reference_sort_key)
        for reference in references:
            updated.extend(struct.pack('<iq', *reference))
    updated.extend(collection[pos:])
    struct.pack_into('<qI', header, record + 8, append_object(updated), len(updated))
    struct.pack_into('<I', header, count_at, object_count + len(entries) // 24)
    header[table_end:table_end] = entries
    header.extend(bytes(align(len(header), 16) - len(header)))
    new_size = len(header) + payload_size + len(additions)
    struct.pack_into('>IQQ', header, 20, metadata + len(entries), new_size, len(header))
    bundle.append(header)
    bundle.copy(offset + data, payload_size)
    bundle.append(additions)
    return new_size


def build(package, *, alphabetize=False):
    original = BASE.read_bytes()
    assert hashlib.sha256(original).hexdigest() == BASE_HASH
    header_size, = struct.unpack_from('<I', original, 16)
    pos = 20
    files = []
    catalog, textures = png_textures(package)
    while pos < header_size:
        offset, length, name_size = struct.unpack_from('<III', original, pos)
        name = original[pos + 12:pos + 12 + name_size]
        pos += 12 + name_size
        content = original[offset:offset + length]
        if name == b'data.unity3d':
            bundle = Bundle(content)
            updated, new_offset = [], 0
            for start, length, flags, entry in bundle.files:
                if entry == b'sharedassets0.assets':
                    length = extend_collection(bundle, start, length, catalog, textures, alphabetize)
                else:
                    bundle.copy(start, length)
                updated.append((new_offset, length, flags, entry))
                new_offset += length
            content = bundle.finish(updated)
        files.append((name, content))
    header = bytearray(original[:20])
    offset = header_size
    for name, content in files:
        header.extend(struct.pack('<III', offset, len(content), len(name)) + name)
        offset += len(content)
    return header + b''.join(content for _, content in files)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('--alphabetize', action='store_true', help='build the v137 menu order')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    version = 137 if args.alphabetize else 136
    output = args.output or ROOT / f'game/Build/WebGL-v{version}.data'
    output.write_bytes(build(args.package, alphabetize=args.alphabetize))
