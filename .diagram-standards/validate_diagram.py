#!/usr/bin/env python3
"""Validate editable draw.io sources and, optionally, their current PNG export.

Uses only the Python standard library. Source checks do not prove layout or architecture correctness.
"""
import argparse
import hashlib
import html
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

FILLS = {'none', '#ffffff', '#f2f2f2', '#000000', '#08427b', '#1168bd', '#438dd5', '#85bbf0'}
FIELDS = ('Document Title', 'Document Number', 'Version Number', 'Prepared By', 'Date')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def style_of(cell):
    return dict(part.split('=', 1) for part in cell.get('style', '').split(';') if '=' in part)


def plain(value):
    return html.unescape(re.sub(r'<[^>]*>', '', value)).strip()


def check_source(path):
    path = Path(path)
    root = ET.parse(path).getroot()
    models = list(root.iter('mxGraphModel'))
    if root.tag != 'mxfile' or not models:
        raise ValueError('Expected uncompressed draw.io XML with an mxGraphModel; save it uncompressed first.')
    vertices = edges = 0
    for model in models:
        cells = list(model.iter('mxCell'))
        ids = [cell.get('id') for cell in cells]
        if None in ids or len(ids) != len(set(ids)):
            raise ValueError('Every cell needs a unique ID within its page.')
        texts = [plain(cell.get('value', '')) for cell in cells]
        for label in FIELDS:
            if not any(re.search(re.escape(label) + r'\s*:\s*\S', text) for text in texts):
                raise ValueError(f'Missing or empty title-block field: {label}')
        if 'Legend' not in texts:
            raise ValueError('Missing Legend cell.')
        for cell in cells:
            sid = cell.get('id')
            style = style_of(cell)
            if plain(cell.get('value', '')):
                if style.get('fontFamily', '').lower() != 'roboto':
                    raise ValueError(f'{sid}: labelled cells must explicitly use Roboto.')
                faces = re.findall(r'(?:font-family\s*:\s*|face=[\"\x27])([^;\"\x27>]+)', cell.get('value', ''), re.I)
                if any(face.strip().strip('\"\x27').lower().split(',')[0] != 'roboto' for face in faces):
                    raise ValueError(f'{sid}: HTML label overrides Roboto.')
            if style.get('fillColor', 'none').lower() not in FILLS:
                raise ValueError(f'{sid}: unapproved fill colour {style["fillColor"]}.')
            if cell.get('vertex') == '1':
                vertices += 1
            if cell.get('edge') == '1':
                edges += 1
                for end in ('source', 'target'):
                    if cell.get(end) and cell.get(end) not in ids:
                        raise ValueError(f'{sid}: dangling {end} reference.')
    paired = path.with_suffix('.mmd')
    if paired.exists() and root.get('sourceSha256') != digest(paired):
        raise ValueError('Adjacent Mermaid source is newer or untracked; regenerate draw.io from the .mmd first.')
    return {'pages': len(models), 'vertices': vertices, 'edges': edges}


def check_png(path):
    data = Path(path).read_bytes()
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError('Export is not a PNG.')
    pos, kinds, packed, dimensions = 8, [], [], None
    while pos < len(data):
        if pos + 12 > len(data):
            raise ValueError('Truncated PNG chunk.')
        size = struct.unpack('>I', data[pos:pos + 4])[0]
        kind, payload = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + size]
        end = pos + 12 + size
        if end > len(data) or zlib.crc32(kind + payload) & 0xffffffff != struct.unpack('>I', data[end - 4:end])[0]:
            raise ValueError('Truncated PNG or invalid chunk checksum.')
        kinds.append(kind)
        if kind == b'IHDR':
            if size != 13 or len(kinds) != 1:
                raise ValueError('Invalid PNG header.')
            dimensions = struct.unpack('>II', payload[:8])
            if not all(0 < value <= 20000 for value in dimensions) or dimensions[0] * dimensions[1] > 100_000_000:
                raise ValueError('PNG dimensions are outside the supported range.')
        if kind == b'IDAT':
            packed.append(payload)
        pos = end
        if kind == b'IEND':
            break
    if dimensions is None or not packed or kinds[-1] != b'IEND' or pos != len(data):
        raise ValueError('Incomplete PNG.')
    decoder = zlib.decompressobj()
    pixels = decoder.decompress(b''.join(packed), 128 * 1024 * 1024)
    if not pixels or not decoder.eof:
        raise ValueError('PNG pixel data is invalid or too large.')
    return {'width': dimensions[0], 'height': dimensions[1]}


def verify(source, png=None):
    result = {'status': 'source_valid', 'source': str(source), **check_source(source)}
    if png:
        result.update(check_png(png))
        receipt = json.loads(Path(str(png) + '.json').read_text(encoding='utf-8'))
        if receipt.get('source_sha256') != digest(source) or receipt.get('png_sha256') != digest(png):
            raise ValueError('Export receipt does not match the current source and PNG; render again.')
        result.update(status='export_verified', png=str(png), renderer=receipt.get('renderer'))
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source', type=Path)
    ap.add_argument('--png', type=Path, help='Require a valid PNG and matching render receipt.')
    args = ap.parse_args()
    try:
        print(json.dumps(verify(args.source, args.png), indent=2))
    except (OSError, ValueError, ET.ParseError, zlib.error) as error:
        print(f'diagram-standards: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
