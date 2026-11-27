import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, 'build_website.py'], cwd=ROOT, check=True, capture_output=True)

    def test_saved_decisions_validate_against_code_and_gold(self):
        subprocess.run([sys.executable, 'validate.py'], cwd=ROOT, check=True, capture_output=True)

    def test_public_build_uses_allowlist(self):
        dist = ROOT / 'website/dist'
        self.assertEqual({p.name for p in dist.iterdir()}, {'index.html', 'app.js', 'data.js', 'fonts', '.nojekyll'})
        text = '\n'.join(p.read_text() for p in dist.iterdir() if p.suffix in {'.js', '.html'})
        for private_marker in ['/Users/', 'professor-progress.json', 'Harsh_Kashyap_Resume', 'gmail.com', 'qa/axe']:
            self.assertNotIn(private_marker, text)

    def test_bundled_data_matches_saved_run(self):
        js = (ROOT / 'website/dist/data.js').read_text()
        data = json.loads(js.removeprefix('window.BENCH_DATA = ').removesuffix(';\n'))
        self.assertEqual(data['decisions'], json.loads((ROOT / 'results/decisions.json').read_text()))
        self.assertEqual(len(data['traces']), 120)
        self.assertNotIn('environment', data['summary'])
        self.assertNotIn('hashes', data['summary'])

    def test_edit_and_font_tools_are_in_built_page(self):
        page = (ROOT / 'website/dist/index.html').read_text()
        for marker in ['id="ui-content"', 'id="ui-toolbar"', 'id="ui-edit-bar"', 'id="ui-editor-modal"', 'var(--font-scale)']:
            self.assertIn(marker, page)
        self.assertIn('width:100vw', page)
        self.assertIn('ui-content-restored', (ROOT / 'website/app.js').read_text())


if __name__ == '__main__':
    unittest.main()
