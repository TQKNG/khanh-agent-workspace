#!/usr/bin/env python3
"""Render the eight supported example views using the actual draw.io application."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'plugins/diagram-standards/skills/diagram-standards'


def run(script, *args):
    subprocess.run([sys.executable, '-I', str(SKILL / 'scripts' / script), *map(str, args)], check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT / 'diagram-smoke')
    args = parser.parse_args()
    sources = args.output / 'diagrams/src'
    sources.mkdir(parents=True, exist_ok=True)
    for key in ('sc', 'bc', 'l1-whitebox', 'l1-deployment', 'l2-component', 'seq', 'class', 'state'):
        number = f'TEST-{key}-001'
        out = sources / f'{number}.drawio'
        common = ['--title', f'Diagram plugin smoke test: {key}', '--author', 'Khanh Nguyen', '--date', '2026.12.04']
        if key in ('seq', 'class', 'state'):
            example = {'seq': 'sequence', 'class': 'class', 'state': 'state'}[key]
            source = out.with_suffix('.mmd')
            shutil.copyfile(SKILL / 'references' / f'{example}-example.mmd', source)
            run(f'mermaid_{key}_to_drawio.py', source, out, '--number', number, *common)
        else:
            run('new_diagram.py', key, number, '--out-dir', sources, *common)
        png = args.output / 'images/diagrams' / f'{number}.png'
        run('render_diagrams.py', out, png)
        run('validate_diagram.py', out, '--png', png)


if __name__ == '__main__':
    main()
