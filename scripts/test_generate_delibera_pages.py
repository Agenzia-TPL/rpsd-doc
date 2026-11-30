#!/usr/bin/env python3
"""Test di generate_delibera_pages.py (design D5).

Parte 1, su un bundle minimo scritto a mano:
  python scripts/test_generate_delibera_pages.py
Parte 2, sul sito costruito (dopo `zensical build --strict`) con il bundle vero:
  python scripts/test_generate_delibera_pages.py --site site
      ogni paragrafo del bundle è reso con lo stesso testo e nello stesso ordine, ogni
      formula è un blocco arithmatex con il LaTeX del bundle, ogni ancora esiste.
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_delibera_pages as gen  # noqa: E402


def para(anchor, *blocks):
    return {"anchor": anchor, "level": "punto", "number": anchor.rsplit("-", 1)[-1],
            "blocks": list(blocks)}


BUNDLE = {
    "generator": "rpsd-tools 0.0.0",
    "source": {"id": "art-delibera-53-2024", "title": "Delibera di prova – Allegato A",
               "package": "art-delibera-53-2024", "version": "2024-04-18",
               "file": "prova.pdf", "sha256": "0" * 64, "url": "https://example.org/prova.pdf"},
    "chapters": [
        {"anchor": "capo-i", "number": "I", "title": "Primo", "indicators": [
            {"code": "POT", "name": "Potenzialità",
             "measure": {"anchor": "misura-10", "number": "10", "title": "Misura dieci."},
             "formulas": [{"anchor": "misura-10-punto-2-formula-1", "latex": "x"}],
             "text": para("misura-10-punto-2",
                          {"text": "14. La CMQ con Dist_regolari e posti offerti*km"},
                          {"formula": {"anchor": "misura-10-punto-2-formula-1",
                                       "latex": r"\mathit{Puntualità} = \frac{a}{b}"}},
                          {"text": "a) voce < uno"},
                          {"text": "i. voce > due"},
                          {"text": "- trattino {graffa} (tonda)"})},
            {"code": "H_CTR", "name": "Controlli",
             "measure": {"anchor": "misura-15", "number": "15", "title": "Misura quindici"},
             "text": para("misura-15-punto-1", {"text": "1. Testo"})},
        ]},
        {"anchor": "capo-ii", "number": "II", "title": "Secondo"},
        {"anchor": "capo-iii", "number": "III", "title": "Terzo", "indicators": [
            {"name": "Puntualità flex",
             "measure": {"anchor": "misura-12", "number": "12", "title": "Misura dodici"},
             "text": para("misura-12-punto-1",
                          {"formula": {"anchor": "misura-12-punto-1-formula-1", "latex": "y"}},
                          {"text": "dove:"})},
        ]},
    ],
    "sections": [
        {"anchor": "misura-5", "level": "misura", "number": "5", "title": "Penali", "sections": [
            para("misura-5-punto-1", {"text": "1. Primo punto"}),
            para("misura-5-punto-2", {"text": "2. Secondo"}, {"text": "a) lettera"}),
        ]},
    ],
}


class GenerateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.bundle = self.tmp / "site.yaml"
        self.write_bundle(BUNDLE)
        self.out = self.tmp / "out"

    def write_bundle(self, data):
        self.bundle.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")

    def run_gen(self, *extra):
        return gen.main([str(self.bundle), str(self.out), *extra])

    def page(self, name):
        return (self.out / name).read_text(encoding="utf-8")

    def test_files_and_front_matter(self):
        self.assertEqual(self.run_gen(), 0)
        self.assertEqual(sorted(p.name for p in self.out.iterdir()),
                         [".nav.yml", "index.md", "indicatori.md", "penali.md"])
        for name in ("index.md", "indicatori.md", "penali.md"):
            self.assertTrue(self.page(name).startswith(
                "---\ngenerato: true\ngenerato_da: rpsd-tools 0.0.0\n---\n"
                "<!-- GENERATED — DO NOT EDIT · doc-export art-delibera-53-2024 · 2024-04-18 -->"),
                name)
        self.assertIn("title: Delibera ART 53/2024", self.page(".nav.yml"))

    def test_index(self):
        self.run_gen()
        text = self.page("index.md")
        self.assertIn("[pubblicato dall'ART](https://example.org/prova.pdf)", text)
        self.assertIn("`" + "0" * 64 + "`", text)
        self.assertIn("versione 2024-04-18", text)
        self.assertIn("| [II](indicatori.md#capo-ii) | Secondo | 0 |", text)
        self.assertIn("[Misura 5 – Penali](penali.md#misura-5)", text)

    def test_anchors(self):
        self.run_gen()
        text = self.page("indicatori.md")
        self.assertIn("## Capo I – Primo {#capo-i}", text)
        self.assertIn("### POT — Potenzialità {#pot}", text)
        self.assertIn("### H\\_CTR — Controlli {#h_ctr}", text)
        self.assertIn("### Puntualità flex {#puntualita-flex}", text)
        self.assertIn("Riferimento: Misura 10, punto 2 · «Misura dieci.»", text)
        self.assertIn("Dist\\_regolari e posti offerti\\*km\n{: #misura-10-punto-2 }", text)
        self.assertIn('<span id="misura-10-punto-2-formula-1"></span>\n\n\\[\n'
                      "\\mathit{Puntualità} = \\frac{a}{b}\n\\]", text)
        # punto che comincia con una formula: ancora del punto su un elemento vuoto
        self.assertIn('<span id="misura-12-punto-1"></span>\n\n'
                      '<span id="misura-12-punto-1-formula-1"></span>', text)
        self.assertIn("1\\. Primo punto\n{: #misura-5-punto-1 }", self.page("penali.md"))
        self.assertIn("## Misura 5 – Penali {#misura-5}", self.page("penali.md"))

    def test_literal_text(self):
        self.run_gen()
        text = self.page("indicatori.md")
        self.assertIn("14\\. La CMQ", text)
        self.assertIn("a) voce &lt; uno", text)
        self.assertIn("i. voce &gt; due", text)
        self.assertIn("\\- trattino \\{graffa\\} (tonda)", text)
        self.assertEqual(gen.testo("a  b\n c"), "a b c")
        self.assertEqual(gen.testo("x & y $ z"), "x &amp; y &#36; z")

    def test_chapter_without_indicators(self):
        self.run_gen()
        text = self.page("indicatori.md")
        self.assertIn("## Capo II – Secondo {#capo-ii}\n\nNessun indicatore in questo Capo.\n", text)

    def test_repeatable(self):
        self.run_gen()
        first = {p.name: p.read_bytes() for p in self.out.iterdir()}
        self.run_gen()
        self.assertEqual(first, {p.name: p.read_bytes() for p in self.out.iterdir()})

    def test_check(self):
        self.run_gen()
        self.assertEqual(self.run_gen("--check"), 0)
        target = self.out / "indicatori.md"
        target.write_text(target.read_text(encoding="utf-8") + "a mano\n", encoding="utf-8")
        self.assertEqual(self.run_gen("--check"), 1)
        self.run_gen()
        (self.out / "extra.md").write_text("x", encoding="utf-8")
        self.assertEqual(self.run_gen("--check"), 1)

    def test_replaces_folder(self):
        self.out.mkdir()
        (self.out / "vecchia.md").write_text("x", encoding="utf-8")
        self.run_gen()
        self.assertFalse((self.out / "vecchia.md").exists())

    def test_bad_bundles(self):
        for broken in ({"generator": "x"},
                       {**BUNDLE, "sections": []},
                       {**BUNDLE, "chapters": [BUNDLE["chapters"][0], BUNDLE["chapters"][0]]}):
            self.write_bundle(broken)
            self.assertEqual(self.run_gen(), 1)
            self.assertFalse(self.out.exists())


# ----------------------------------------------------------------------- parte 2


class Article(HTMLParser):
    """Paragrafi, blocchi arithmatex e id del contenuto della pagina costruita."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paragraphs: list[str] = []
        self.formulas: list[str] = []
        self.ids: set[str] = set()
        self._stack: list[str] = []
        self._buf: list[str] | None = None
        self._kind = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if self._buf is None and tag == "p":
            self._buf, self._kind, self._stack = [], "p", ["p"]
        elif self._buf is None and tag == "div" and "arithmatex" in (a.get("class") or "").split():
            self._buf, self._kind, self._stack = [], "f", ["div"]
        elif self._buf is not None and tag not in ("br", "img"):
            self._stack.append(tag)

    def handle_endtag(self, tag):
        if self._buf is None or not self._stack:
            return
        self._stack.pop()
        if not self._stack:
            text = "".join(self._buf)
            if self._kind == "p":
                self.paragraphs.append(re.sub(r"\s+", " ", text).strip())
            else:
                self.formulas.append(text.strip())
            self._buf = None

    def handle_data(self, data):
        if self._buf is not None:
            self._buf.append(data)


def expected(bundle: dict) -> dict[str, tuple[list[str], list[str], list[str]]]:
    """Pagina → (paragrafi, LaTeX delle formule, ancore) nell'ordine del bundle."""
    out = {"indicatori": ([], [], []), "penali": ([], [], [])}

    def blocks(page, anchor, bs):
        texts, formulas, anchors = out[page]
        anchors.append(anchor)
        for b in bs:
            if "formula" in b:
                formulas.append(b["formula"]["latex"].strip())
                anchors.append(b["formula"]["anchor"])
            else:
                texts.append(re.sub(r"\s+", " ", b["text"]).strip())

    def walk(s):
        if s.get("blocks"):
            blocks("penali", s["anchor"], s["blocks"])
        else:
            out["penali"][2].append(s["anchor"])
        for x in s.get("sections", []):
            walk(x)

    for c in bundle["chapters"]:
        out["indicatori"][2].append(c["anchor"])
        for i in c.get("indicators", []):
            out["indicatori"][2].append(gen.indicator_anchor(i))
            blocks("indicatori", i["text"]["anchor"], i["text"]["blocks"])
    for s in bundle["sections"]:
        walk(s)
    return out


def subsequence(needles: list[str], haystack: list[str]) -> str | None:
    """None se needles compare in haystack nello stesso ordine, se no il primo mancante."""
    it = iter(haystack)
    for n in needles:
        if not any(n == h for h in it):
            return n
    return None


def check_site(site: Path) -> int:
    problems = []
    pairs, found = gen.all_pairs()
    problems += found
    for bundle_path, out in pairs:
        bundle = gen.load_bundle(bundle_path)
        rel = out.relative_to(gen.DOCS)
        for page, (texts, formulas, anchors) in expected(bundle).items():
            html = site / rel / page / "index.html"
            if not html.exists():
                problems.append(f"{html}: manca")
                continue
            art = Article()
            art.feed(html.read_text(encoding="utf-8"))
            missing = subsequence(texts, art.paragraphs)
            if missing is not None:
                problems.append(f"{html}: paragrafo non reso alla lettera o fuori ordine: «{missing[:80]}»")
            if [f.removeprefix("\\[").removesuffix("\\]").strip() for f in art.formulas] != formulas:
                problems.append(f"{html}: formule diverse dal bundle "
                                f"({len(art.formulas)} rese, {len(formulas)} nel bundle)")
            for a in anchors:
                if a not in art.ids:
                    problems.append(f"{html}: manca l'ancora #{a}")
            print(f"{html}: {len(texts)} paragrafi, {len(formulas)} formule, {len(anchors)} ancore")
    for p in problems:
        print(f"ERRORE {p}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--site", type=Path, help="cartella del sito costruito (parte 2)")
    args, rest = parser.parse_known_args()
    if args.site:
        sys.exit(check_site(args.site))
    unittest.main(argv=[sys.argv[0], *rest])
