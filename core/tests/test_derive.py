import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build
from derive import DerivationError, require_keys


class ThemeDerivationTests(unittest.TestCase):
    def test_final_values(self):
        expected = {
            "prism": "#dbe3f7 #6276e0 #8d72c1 #c075aa #da7e91 #dd8b76 #e0985a #14151a",
            "aurora": "#261d43 #7f5aff #af5fe3 #e471c6 #de8ac6 #9ca9e3 #5ac8ff #0b0b0d",
        }
        themes = {theme["id"]: theme["tokens"] for theme in build.themes()["themes"]}
        names = ("mark", "g1", "g2", "g3", "g4", "g5", "g6", "on-g")
        for tid, values in expected.items():
            with self.subTest(theme=tid):
                self.assertEqual([themes[tid][name] for name in names], values.split())

    def build_with_signal(self, value):
        data = json.loads(build.read("tokens/themes.json"))
        prism = next(theme for theme in data["themes"] if theme["id"] == "prism")
        prism["tokens"]["signal"] = value
        build.outputs(data)

    def test_contrast_failure(self):
        with self.assertRaisesRegex(DerivationError, r"prism signal #9aa6e0 .*ratio .*contrast below"):
            self.build_with_signal("#9aa6e0")

    def test_muddy_failure(self):
        with self.assertRaisesRegex(DerivationError, r"prism signal #ba7536 .*ratio .*muddy"):
            self.build_with_signal("#ba7536")

    def test_missing_nested_policy_key(self):
        policy = json.loads(build.read("tokens/derive.json"))
        schema = json.loads(build.read("tokens/derive.schema.json"))
        del policy["muddy"]["dark"][0]["cusp"]
        with self.assertRaisesRegex(DerivationError, r"missing required key derive\.muddy\.dark\[0\]\.cusp"):
            require_keys(policy, schema)
