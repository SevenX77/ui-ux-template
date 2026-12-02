"""Decision 0023 guards: version and rules, LF line endings, and the CSS facts rules 32 to 37 rely on."""
import re
from pathlib import Path
import sys
import unittest

CORE = Path(__file__).resolve().parents[1]
ROOT = CORE.parent
sys.path.insert(0, str(CORE))
import build  # noqa: E402

TEXT = {".css", ".js", ".mjs", ".ts", ".tsx", ".json", ".md", ".py", ".html", ".txt", ".schema"}


def rules_of(css, selector):
    """The declaration blocks of every rule whose selector list contains `selector` exactly."""
    out = []
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        if selector in [s.strip() for s in sel.split(",")]:
            out.append(body)
    return out


class VersionAndRulesTests(unittest.TestCase):
    def test_version(self):
        self.assertEqual(build.version(), "1.9.0")

    def test_rules_v013_define_32_to_37(self):
        text = (CORE / "rules" / "UI-RULES.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# UI rules v0.13"))
        for n in range(32, 38):
            with self.subTest(rule=n):
                self.assertRegex(text, rf"(?m)^{n}\. \*\*")


class LineEndingTests(unittest.TestCase):
    def files(self):
        roots = [CORE, ROOT / "templates" / "html" / "src", ROOT / "templates" / "react" / "src"]
        for r in roots:
            for p in r.rglob("*"):
                if p.is_file() and p.suffix in TEXT and "__pycache__" not in p.parts:
                    yield p
        yield from (ROOT / "docs" / "decisions").glob("0023-*.md")

    def test_no_crlf(self):
        bad = [str(p.relative_to(ROOT)) for p in self.files() if b"\r\n" in p.read_bytes()]
        self.assertEqual(bad, [])


class CssTests(unittest.TestCase):
    def css(self, name):
        return (CORE / "styles" / name).read_text(encoding="utf-8")

    def test_skeleton_sweeps_through_raise(self):
        body = " ".join(rules_of(self.css("scenes.css"), ".skel"))
        self.assertIn("linear-gradient(90deg,var(--sunk),var(--raise),var(--sunk))", body)

    def test_online_emitted_for_every_theme(self):
        tokens = (CORE / "dist" / "tokens.css").read_text(encoding="utf-8")
        for t in build.themes()["themes"]:
            with self.subTest(theme=t["id"]):
                rule = re.search(r"\[data-scheme=%s\]\{([^}]*)\}" % t["id"], tokens)
                self.assertIsNotNone(rule)
                self.assertIn("--online:" + t["tokens"]["online"], rule[1])

    def test_readable_labels_never_use_ink3(self):
        base = self.css("base.css")
        for selector in (".menu .mi", ".modal-nav-i", ".status-pill", ".status-pill.tag", ".tag", ".picker"):
            for body in rules_of(base, selector):
                with self.subTest(selector=selector):
                    self.assertNotIn("color:var(--ink3)", body.replace(" ", ""))

    def test_lite_motion_drops_blur_and_glass(self):
        base = self.css("base.css")
        self.assertIn(":root[data-motion=lite],[data-motion=lite] [data-scheme]{--glass:var(--raise)}", base)
        self.assertIn("backdrop-filter:none!important", base)


if __name__ == "__main__":
    unittest.main()
