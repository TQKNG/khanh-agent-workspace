"""Regression cases for the explicit source-to-image delivery workflow."""
import importlib.util
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'plugins/diagram-standards/skills/diagram-standards'
SCRIPTS = SKILL / 'scripts'
spec = importlib.util.spec_from_file_location('diagram_validator', SCRIPTS / 'validate_diagram.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


def command(*args):
    return subprocess.run([sys.executable, '-I', *map(str, args)], text=True, capture_output=True)


def png_bytes(pixel=b'\x00\x40\x80'):
    def chunk(kind, value):
        return struct.pack('>I', len(value)) + kind + value + struct.pack('>I', zlib.crc32(kind + value) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(b'\x00' + pixel)) + chunk(b'IEND', b''))


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'SC-Test-001.drawio'
        result = command(SCRIPTS / 'new_diagram.py', 'sc', self.source.stem,
                         '--title', 'Delivery smoke test', '--author', 'Khanh Nguyen', '--out-dir', self.root)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_valid_source_is_not_reported_as_completed_export(self):
        result = validator.verify(self.source)
        self.assertEqual(result['status'], 'source_valid')
        self.assertGreater(result['vertices'], 0)

    def test_font_and_colour_controls_fail(self):
        original = self.source.read_text()
        for old, new in [('fontFamily=Roboto', 'fontFamily=Times New Roman'), ('fillColor=#1168bd', 'fillColor=#ff00ff')]:
            self.source.write_text(original.replace(old, new))
            self.assertEqual(command(SCRIPTS / 'validate_diagram.py', self.source).returncode, 2)

    def test_html_font_override_fails(self):
        tree = ET.parse(self.source)
        cell = next(c for c in tree.iter('mxCell') if c.get('value'))
        cell.set('value', '<span style="font-family:serif">' + cell.get('value') + '</span>')
        tree.write(self.source)
        with self.assertRaisesRegex(ValueError, 'HTML label'):
            validator.check_source(self.source)

    def test_missing_metadata_invalid_xml_and_duplicate_ids_fail(self):
        original = self.source.read_text()
        for changed in [original.replace('Document Title', 'Missing Title'), '<mxfile/>', original.replace('<mxCell id="1"', '<mxCell id="0"', 1)]:
            self.source.write_text(changed)
            self.assertEqual(command(SCRIPTS / 'validate_diagram.py', self.source).returncode, 2)

    def test_workflow_existence_does_not_allow_missing_image(self):
        workflow = self.root / '.github/workflows/export-diagrams.yml'
        workflow.parent.mkdir(parents=True)
        workflow.write_text('name: configured\n')
        result = command(SCRIPTS / 'validate_diagram.py', self.source, '--png', self.root / 'missing.png')
        self.assertEqual(result.returncode, 2)

    def test_real_png_integrity_and_corruption(self):
        png = self.root / 'image.png'
        png.write_bytes(png_bytes())
        self.assertEqual(validator.check_png(png), {'width': 1, 'height': 1})
        for invalid in [b'png', png_bytes()[:-1], png_bytes().replace(b'IDAT', b'IDAX')]:
            png.write_bytes(invalid)
            with self.assertRaises(ValueError):
                validator.check_png(png)

    def test_receipt_rejects_changed_source_and_changed_png(self):
        png = self.root / 'image.png'
        png.write_bytes(png_bytes())
        receipt = Path(str(png) + '.json')
        receipt.write_text(json.dumps({'source_sha256': validator.digest(self.source), 'png_sha256': validator.digest(png), 'renderer': 'fixture'}))
        self.assertEqual(validator.verify(self.source, png)['status'], 'export_verified')
        original = self.source.read_bytes()
        self.source.write_bytes(original + b'\n')
        with self.assertRaisesRegex(ValueError, 'receipt'):
            validator.verify(self.source, png)
        self.source.write_bytes(original)
        png.write_bytes(png_bytes(b'\xff\x00\x00'))
        with self.assertRaisesRegex(ValueError, 'receipt'):
            validator.verify(self.source, png)

    def test_paired_mermaid_change_requires_regeneration(self):
        source = self.root / 'SEQ-Test-001.mmd'
        shutil.copyfile(SKILL / 'references/sequence-example.mmd', source)
        out = source.with_suffix('.drawio')
        result = command(SCRIPTS / 'mermaid_seq_to_drawio.py', source, out, '--title', 'Runtime', '--number', out.stem, '--author', 'Khanh Nguyen')
        self.assertEqual(result.returncode, 0, result.stderr)
        validator.check_source(out)
        source.write_text(source.read_text().replace('Request action', 'Changed request'))
        with self.assertRaisesRegex(ValueError, 'regenerate'):
            validator.check_source(out)

    def test_sequence_legend_captions_do_not_sit_on_arrow_strokes(self):
        source = self.root / 'sequence.mmd'
        shutil.copyfile(SKILL / 'references/sequence-example.mmd', source)
        out = source.with_suffix('.drawio')
        self.assertEqual(command(SCRIPTS / 'mermaid_seq_to_drawio.py', source, out, '--title', 'Runtime', '--number', 'SEQ-Test-001', '--author', 'Khanh Nguyen').returncode, 0)
        cells = list(ET.parse(out).iter('mxCell'))
        for label in ('Call', 'Return'):
            caption = next(c for c in cells if c.get('value') == label)
            self.assertEqual(caption.get('vertex'), '1')
            g = caption.find('mxGeometry')
            bottom = float(g.get('y')) + float(g.get('height'))
            midpoint = float(g.get('x')) + float(g.get('width')) / 2
            nearby = [c for c in cells if c.get('edge') == '1' and c.find('mxGeometry/mxPoint') is not None]
            lines = [c.find("mxGeometry/mxPoint[@as='sourcePoint']") for c in nearby]
            self.assertTrue(any(float(p.get('x')) < midpoint and 0 < float(p.get('y')) - bottom < 12 for p in lines))

    def test_ci_setup_is_idempotent_and_preserves_existing_custom_workflow(self):
        cmd = ['bash', str(SCRIPTS / 'setup_ci.sh'), str(self.root)]
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
        self.assertTrue((self.root / '.diagram-standards/render_diagrams.py').is_file())
        self.assertTrue((self.root / '.diagram-standards/validate_diagram.py').is_file())
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
        workflow = self.root / '.github/workflows/export-diagrams.yml'
        workflow.write_text('name: my custom workflow\n')
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
        self.assertEqual(workflow.read_text(), 'name: my custom workflow\n')

    def test_missing_renderer_is_a_clear_incomplete_result(self):
        if shutil.which('drawio') or shutil.which('draw.io'):
            self.skipTest('Real renderer is installed; exercised by the rendering workflow.')
        png = self.root / 'old.png'
        png.write_bytes(png_bytes())
        result = command(SCRIPTS / 'render_diagrams.py', self.source, png)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('GitHub Actions', result.stderr)
        self.assertEqual(png.read_bytes(), png_bytes())
        self.assertFalse(Path(str(png) + '.json').exists())


if __name__ == '__main__':
    unittest.main()
