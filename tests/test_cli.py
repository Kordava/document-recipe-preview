"""Verify document-recipe-preview through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('preview and activation', {'active': 'A', 'recipes': {'A': {'margin': 4}, 'B': {'margin': 7}}, 'events': [{'preview': 'B'}, {'order': {}}, {'activate': 'B'}, {'order': {}}, {'order': {'recipe': 'A'}}]}, {'active': 'B', 'runs': [{'kind': 'preview', 'recipe': 'B', 'margin': 7}, {'kind': 'order', 'recipe': 'A', 'margin': 4}, {'kind': 'order', 'recipe': 'B', 'margin': 7}, {'kind': 'order', 'recipe': 'A', 'margin': 4}]}, None), ('no default mutation', {'active': 'A', 'recipes': {'A': {'margin': 4}, 'B': {'margin': 7}}, 'events': [{'preview': 'B'}, {'order': {}}]}, {'active': 'A', 'runs': [{'kind': 'preview', 'recipe': 'B', 'margin': 7}, {'kind': 'order', 'recipe': 'A', 'margin': 4}]}, None), ('unknown activation', {'active': 'A', 'recipes': {'A': {'margin': 4}, 'B': {'margin': 7}}, 'events': [{'activate': 'C'}]}, None, 'unknown recipe: C')]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["document-recipe-preview", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
