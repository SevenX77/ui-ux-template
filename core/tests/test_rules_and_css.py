"""Decisions 0023, 0026, 0028 and 0029 guards: version, Foundations and rules, the Core 2.0.0 module split, LF line endings,
the CSS facts rules 32 to 37 rely on, and crash-safe theme switching."""
import json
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
        self.assertEqual(build.version(), "2.0.0")
        self.assertEqual((CORE / "VERSION").read_text(encoding="utf-8"), "2.0.0\n")

    def test_foundations_exist(self):
        text = (CORE / "rules" / "FOUNDATIONS.md").read_text(encoding="utf-8")
        for axiom in ("P1", "P2", "P3", "P4"):
            with self.subTest(axiom=axiom):
                self.assertRegex(text, rf"(?m)^### {axiom}\. ")

    def test_rules_v1_organised_under_f1_to_f10(self):
        text = (CORE / "rules" / "UI-RULES.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# UI rules v1.0"))
        headings = " ".join(re.findall(r"(?m)^## (.+)$", text))
        for n in range(1, 11):
            with self.subTest(foundation=n):
                self.assertRegex(headings, rf"\bF{n}\b")
        for n in range(32, 38):
            with self.subTest(rule=n):
                self.assertRegex(text, rf"(?m)^{n}\. \*\*")


class ModuleSplitTests(unittest.TestCase):
    """Decision 0028 D1: the SRP modules exist and studio.css bundles them in STYLE_ORDER."""

    def test_modules_exist(self):
        for name in ("forms.css", "overlays.css", "nav.css", "advanced.css"):
            with self.subTest(style=name):
                self.assertTrue((CORE / "styles" / name).is_file())
        for name in ("forms.js", "float.js", "motion.js"):
            with self.subTest(behavior=name):
                self.assertTrue((CORE / "behavior" / name).is_file())

    def test_studio_css_bundles_every_module_in_order(self):
        studio = (CORE / "dist" / "studio.css").read_text(encoding="utf-8")
        self.assertIn(f"ui-ux-template core {build.version()}", studio)
        marks = [studio.index(f"/* ---------- core/styles/{name} ---------- */") for name in build.STYLE_ORDER]
        self.assertEqual(marks, sorted(marks))
        self.assertLess(studio.index("[data-scheme=pure]"), marks[0])
        self.assertEqual(sorted(build.STYLE_ORDER), sorted(p.name for p in (CORE / "styles").glob("*.css")))


class FoundationsContentTests(unittest.TestCase):
    """Decision 0026 A2: the Foundations showcase reads all its copy from core/content and every Chinese string is translated."""

    def strings(self, node):
        if isinstance(node, str):
            yield node
        elif isinstance(node, list):
            for item in node:
                yield from self.strings(item)
        elif isinstance(node, dict):
            for key, value in node.items():
                if key != "words":
                    yield from self.strings(value)

    def test_every_chinese_string_has_an_english_entry(self):
        content = json.loads((CORE / "content" / "foundations.json").read_text(encoding="utf-8"))
        text = build.dictionary()["text"]
        han = re.compile(r"[\u3400-\u9fff]")
        missing = [s for s in self.strings(content) if han.search(s) and s.strip() not in text]
        self.assertEqual(missing, [])
        self.assertTrue(all(s in text for s in (content["words"]["decrement"], content["words"]["increment"])))

    def test_foundations_is_first_in_navigation(self):
        nav = json.loads((CORE / "content" / "chrome.json").read_text(encoding="utf-8"))["nav"]
        self.assertEqual(nav[0], ["foundations", "设计理念"])


class LineEndingTests(unittest.TestCase):
    def files(self):
        roots = [CORE, ROOT / "templates" / "react" / "src", ROOT / "templates" / "react" / "verify"]
        for r in roots:
            for p in r.rglob("*"):
                if p.is_file() and p.suffix in TEXT and "__pycache__" not in p.parts and "out" not in p.relative_to(r).parts:
                    yield p
        yield from (ROOT / "docs" / "decisions").glob("*.md")
        yield from (ROOT / p for p in ("AGENTS.md", "docs/ARCHITECTURE.md", "templates/html/starter.html", "templates/html/README.md"))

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

    def test_ink2_never_stacks_opacity(self):
        """Rule 32: a rule that colours text with --ink2 never also fades it with partial opacity (opacity 0 hides, and is allowed)."""
        for path in sorted((CORE / "styles").glob("*.css")):
            for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", path.read_text(encoding="utf-8")):
                flat = body.replace(" ", "")
                if re.search(r"(^|;)color:var\(--ink2\)", flat):
                    with self.subTest(file=path.name, selector=sel.strip()[:80]):
                        self.assertIsNone(re.search(r"(^|;)opacity:0?\.\d*[1-9]\d*(;|$)", flat))

    def test_lite_motion_drops_blur_and_glass(self):
        base = self.css("base.css")
        self.assertIn(":root[data-motion=lite],[data-motion=lite] [data-scheme]{--glass:var(--raise)}", base)
        self.assertIn("backdrop-filter:none!important", base)



class ThemeSwitchTests(unittest.TestCase):
    """Decision 0029: Chrome 158 crashes the renderer when skipTransition() runs while the theme reveal animates."""

    def sources(self):
        yield from sorted((CORE / "behavior").glob("*.js"))
        yield from sorted((ROOT / "templates" / "react" / "src").rglob("*.ts*"))
        yield ROOT / "templates" / "html" / "starter.html"

    def test_nothing_calls_skip_transition(self):
        for path in self.sources():
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertIsNone(re.search(r"\.skipTransition\s*\(", path.read_text(encoding="utf-8")))

    def test_transition_ends_by_finishing_its_animations(self):
        ux = (CORE / "behavior" / "ux.js").read_text(encoding="utf-8")
        self.assertIn("pseudoElement?.startsWith('::view-transition'))try{a.finish()}", ux)
        self.assertRegex(ux, r"const instant=\(\)=>!document\.startViewTransition\|\|active\|\|")

    def test_retheme_turns_transitions_off_except_selection_geometry(self):
        base = (CORE / "styles" / "base.css").read_text(encoding="utf-8")
        self.assertIn(".ux-retheme,.ux-retheme :not(.seg-ind,.th),.ux-retheme ::before,.ux-retheme ::after{transition:none!important}", base)


if __name__ == "__main__":
    unittest.main()
