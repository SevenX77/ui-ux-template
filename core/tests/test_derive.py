import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build
from derive import DerivationError, contrast, delta_e, derive_tags, muddy_kind, oklch, require_keys


def theme(tid, data=None):
    data = data or json.loads(build.read("tokens/themes.json"))
    return next(t for t in data["themes"] if t["id"] == tid)


def policy():
    return json.loads(build.read("tokens/derive.json"))


class ThemeDerivationTests(unittest.TestCase):
    def test_final_values(self):
        """Decision 0021's final values of both gradient tag rows, as the build derives them."""
        expected = {
            "prism": {
                "mark": "#dbe3f7", "on-g": "#fff",
                "g": "#5a6ed7 #8468b7 #a75e92 #b35b6f #b35f4a #bd551d",
                "soft": "#e0e7ff #ebe3ff #fbdef1 #ffdee3 #ffe0d8 #fde2cd",
                "ink": "#3a47ad #5f438e #7d386b #88354a #ad2a00 #af4500",
            },
            "aurora": {
                "mark": "#261d43", "on-g": "#fff",
                "g": "#7a4dff #a151d4 #bb4ca0 #ab5b95 #6873aa #007faf",
                "soft": "#e6e5ff #f1e0ff #ffdcf3 #fdddf2 #e1e7fc #cfedff",
                "ink": "#5a14d2 #7620a5 #8d1c75 #80346d #475184 #005d81",
            },
        }
        themes = {t["id"]: t["tokens"] for t in build.themes()["themes"]}
        for tid, values in expected.items():
            tok = themes[tid]
            with self.subTest(theme=tid):
                self.assertEqual(tok["mark"], values["mark"])
                self.assertEqual(tok["on-g"], values["on-g"])
                self.assertEqual([tok[f"g{k}"] for k in range(1, 7)], values["g"].split())
                self.assertEqual([tok[f"g{k}-soft"] for k in range(1, 7)], values["soft"].split())
                self.assertEqual([tok[f"g{k}-ink"] for k in range(1, 7)], values["ink"].split())

    def test_other_themes_have_no_tags(self):
        themes = {t["id"]: t["tokens"] for t in build.themes()["themes"]}
        for tid in ("pure", "neon", "paper", "ember"):
            with self.subTest(theme=tid):
                self.assertFalse({"g1", "on-g", "g1-soft", "g1-ink"} & set(themes[tid]))

    def test_muddy_correction_turns_prism_sixth_dark_fill(self):
        p = policy()
        prism = theme("prism")
        report = []
        out = derive_tags(prism, p, lambda *args: None, report)
        fired = report[5]["fired"]["dark"]
        self.assertEqual(fired["muddy"], "dark")
        self.assertGreater(fired["turn"], 0)
        self.assertLess(oklch(out["g6"])[2], 45)
        self.assertIsNone(muddy_kind(prism, out["g6"], p["muddy"]))

    def test_close_neighbours_are_separated(self):
        """Aurora's fourth tag is 0.046 from its neighbour on the dark fill and 0.047 on the light text; with a minimum
        of 0.05 both are separated by raising the later colour's chroma, and the light fill is left alone."""
        p = policy()
        p["tags"]["minDeltaE"] = 0.05
        report = []
        out = derive_tags(theme("aurora"), p, lambda *args: None, report)
        fired = report[3]["fired"]
        self.assertEqual(fired["dark"]["separated_from"], "#ab5b95")
        self.assertEqual(fired["ink"]["separated_from"], "#80346d")
        self.assertEqual(fired["soft"], {})
        for k in range(2, 7):
            self.assertGreaterEqual(delta_e(out[f"g{k}"], out[f"g{k - 1}"]), 0.05)
            self.assertGreaterEqual(delta_e(out[f"g{k}-ink"], out[f"g{k - 1}-ink"]), 0.05)

    def test_prism_sixth_dark_fill_is_separated_at_the_policy_minimum(self):
        report = []
        derive_tags(theme("prism"), policy(), lambda *args: None, report)
        self.assertEqual(report[5]["fired"]["dark"]["separated_from"], "#b15f38")

    def build_with_signal(self, value):
        data = json.loads(build.read("tokens/themes.json"))
        theme("prism", data)["tokens"]["signal"] = value
        build.outputs(data)

    def test_contrast_failure(self):
        with self.assertRaisesRegex(DerivationError, r"prism signal #9aa6e0 .*ratio .*contrast below"):
            self.build_with_signal("#9aa6e0")

    def test_muddy_failure(self):
        with self.assertRaisesRegex(DerivationError, r"prism signal #ba7536 .*ratio .*muddy"):
            self.build_with_signal("#ba7536")

    def test_tag_contrast_failure(self):
        """A tag text that white cannot reach on any lightness fails the build, naming theme, token and ratio."""
        p = policy()
        p["tags"]["maxShift"] = 0.0
        p["tags"]["dark"]["text"] = "#fff"
        data = json.loads(build.read("tokens/themes.json"))
        theme("prism", data)["swatch"] = "linear-gradient(135deg,#c8d0f0,#d9779f,#e0985a)"
        with self.assertRaisesRegex(DerivationError, r"prism g1 #c8d0f0 against on-g #fff \(ratio .*contrast below 4\.5:1"):
            derive_tags(theme("prism", data), p, lambda *args: None)

    def test_missing_nested_policy_key(self):
        p = policy()
        schema = json.loads(build.read("tokens/derive.schema.json"))
        del p["muddy"]["dark"][0]["cusp"]
        with self.assertRaisesRegex(DerivationError, r"missing required key derive\.muddy\.dark\[0\]\.cusp"):
            require_keys(p, schema)

    def test_missing_tags_policy_key(self):
        p = policy()
        schema = json.loads(build.read("tokens/derive.schema.json"))
        del p["tags"]["soft"]["textL"]
        with self.assertRaisesRegex(DerivationError, r"missing required key derive\.tags\.soft\.textL"):
            require_keys(p, schema)


class InkAndOnlineTests(unittest.TestCase):
    """Decision 0023: the online dot colour and the three-tier ink contrast of rule 32."""

    # Measured --ink2 ratios below the 4.0:1 target of rule 32 on 2026-12-02. They are recorded rather than corrected:
    # raising these light-scheme --ink2 values changes every label of the handbook and is left to its own decision.
    # A change to any of these tokens fails here, so the gap can neither widen nor close unnoticed.
    INK2_GAPS = {("pure", "card"): 3.82, ("prism", "app"): 3.99, ("prism", "card"): 3.69, ("paper", "card"): 3.92}

    def tokens(self):
        return {t["id"]: (t["mode"], t["tokens"]) for t in build.themes()["themes"]}

    def test_online_token(self):
        for tid, (mode, tok) in self.tokens().items():
            with self.subTest(theme=tid):
                self.assertEqual(tok["online"], "#1f9d55" if mode == "light" else "#34c77b")

    def test_ink_reaches_ten_to_one(self):
        for tid, (_, tok) in self.tokens().items():
            for surface in ("app", "card"):
                with self.subTest(theme=tid, surface=surface):
                    self.assertGreaterEqual(contrast(tok["ink"], tok[surface]), 10.0)

    def test_ink2_reaches_four_to_one_except_recorded_gaps(self):
        for tid, (_, tok) in self.tokens().items():
            for surface in ("app", "card"):
                ratio = contrast(tok["ink2"], tok[surface])
                with self.subTest(theme=tid, surface=surface, ratio=round(ratio, 2)):
                    gap = self.INK2_GAPS.get((tid, surface))
                    if gap is None:
                        self.assertGreaterEqual(ratio, 4.0)
                    else:
                        self.assertAlmostEqual(ratio, gap, places=2)
                        self.assertGreaterEqual(ratio, 3.6)


if __name__ == "__main__":
    unittest.main()
