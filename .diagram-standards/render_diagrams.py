#!/usr/bin/env python3
"""Render a validated source using draw.io, then write a hash-bound export receipt.

The GitHub Actions workflow provides draw.io, Xvfb and Roboto automatically.
"""
import argparse
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_diagram import check_png, check_source, digest, style_of, verify


def render(source, output):
    source, output = Path(source).resolve(), Path(output).resolve()
    check_source(source)
    binary = next((shutil.which(name) for name in ('drawio', 'draw.io', '/Applications/draw.io.app/Contents/MacOS/draw.io', '/opt/drawio/drawio') if shutil.which(name)), None)
    if not binary:
        raise ValueError('draw.io CLI unavailable. Use the bundled GitHub Actions workflow; do not report PNG completion.')
    matcher = shutil.which('fc-match')
    if not matcher:
        raise ValueError('Font verification needs fontconfig. Use the bundled GitHub Actions workflow.')
    font = subprocess.check_output([matcher, '-f', '%{family}', 'Roboto'], text=True).strip()
    if 'roboto' not in font.lower():
        raise ValueError(f'Roboto is not installed (resolved to {font}); use the bundled workflow.')
    command = [binary]
    if sys.platform.startswith('linux') and not os.environ.get('DISPLAY'):
        if not shutil.which('xvfb-run'):
            raise ValueError('Headless rendering needs Xvfb; use the bundled workflow.')
        command = ['xvfb-run', '-a', binary]
    if sys.platform.startswith('linux'):
        command.append('--no-sandbox')
    version = subprocess.check_output(command + ['--version'], text=True, stderr=subprocess.STDOUT, timeout=30).strip()
    output.parent.mkdir(parents=True, exist_ok=True)
    # Stage every file before replacement so a failed render cannot certify an old PNG.
    with tempfile.TemporaryDirectory(prefix='.diagram-render-', dir=output.parent) as directory:
        stage = Path(directory)
        tree = ET.parse(source)
        for cell in tree.iter('mxCell'):
            value = cell.get('value', '')
            if value and style_of(cell).get('html') == '1':
                if '<' not in value:
                    value = html.escape(value)
                cell.set('value', '<span style="font-family:Roboto">' + value + '</span>')
        prepared = stage / source.name
        tree.write(prepared, encoding='utf-8', xml_declaration=True)
        png = stage / 'diagram.png'
        svg = stage / 'diagram.svg'
        for fmt, destination in [('png', png), ('svg', svg)]:
            subprocess.run(command + ['-x', '-f', fmt, '-s', '2', '-b', '20', '--crop', '-o', str(destination), str(prepared)], check=True, timeout=120)
        dimensions = check_png(png)
        svg_text = svg.read_text(encoding='utf-8')
        ET.fromstring(svg_text)
        if 'Roboto' not in svg_text:
            raise ValueError('SVG render omitted the declared Roboto font; inspect the export.')
        receipt = {
            'status': 'export_verified', 'source_sha256': digest(source),
            'png_sha256': digest(png), 'renderer': version, 'font_resolved': font,
            'scale': 2, 'border': 20, **dimensions,
            'limits': 'Font availability and SVG declarations checked. Inspect PNG for clipping, layout and actual glyph appearance.',
        }
        (stage / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
        png.replace(output)
        svg.replace(output.with_suffix('.svg'))
        (stage / 'receipt.json').replace(Path(str(output) + '.json'))
    return verify(source, output)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source', type=Path)
    ap.add_argument('output', type=Path)
    args = ap.parse_args()
    try:
        print(json.dumps(render(args.source, args.output), indent=2))
    except (OSError, ValueError, ET.ParseError, subprocess.SubprocessError) as error:
        print(f'diagram-standards: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
