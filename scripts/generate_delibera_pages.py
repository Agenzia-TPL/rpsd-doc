#!/usr/bin/env python3
"""Pagine sulla Delibera ART 53/2024 dal bundle di rpsd-tools (capability indicator-catalog).

Legge il bundle `site.yaml` scritto da `rpsd-tools doc-export generate` (schema
`contracts/doc-site.schema.json` di rpsd-tools), applica i template Jinja di
templates/delibera/ e sostituisce per intero la cartella docs/indicatori/delibera/.

Il testo della Delibera si pubblica alla lettera: il filtro `testo` protegge i caratteri
che il Markdown interpreterebbe (design D4). Le ancore degli indicatori, che il bundle
non ha, si ricavano dal codice o dal nome (design D3). L'output dipende solo dal bundle.

Uso:
  python scripts/generate_delibera_pages.py <bundle> <cartella> [--check]
  python scripts/generate_delibera_pages.py --all [--check]
      data/normativa/art-delibera-53-2024/site.yaml → docs/indicatori/delibera/

Con --check non scrive: confronta e esce con 1 se la cartella non corrisponde.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates" / "delibera"
DATA = ROOT / "data" / "normativa"
DOCS = ROOT / "docs"

MARKER = "GENERATED — DO NOT EDIT"
REQUIRED = ("generator", "source", "chapters", "sections")
PENALTY_SECTIONS = ("misura-5",)  # sezioni pubblicate per intero in penali.md
# fonte del bundle → cartella del sito
TARGETS = {"art-delibera-53-2024": DOCS / "indicatori" / "delibera"}


class BundleError(Exception):
    pass


# ----------------------------------------------------------------------- formattazione

# Caratteri con un significato nel Markdown, protetti con il backslash. Non ci sono
# "(" e ")": "\(" aprirebbe una formula di arithmatex. Il "." si protegge solo dopo un
# numero a inizio paragrafo, dove aprirebbe una lista numerata.
BACKSLASH = set("\\`*_{}[]#+-!|")
ENTITIES = {"&": "&amp;", "<": "&lt;", ">": "&gt;", "$": "&#36;"}
LIST_NUMBER = re.compile(r"^(\d+)\.")


def testo(text) -> str:
    """Testo semplice del bundle → Markdown che si rende con gli stessi caratteri."""
    text = re.sub(r"\s+", " ", str(text)).strip()
    out = []
    for ch in text:
        if ch in ENTITIES:
            out.append(ENTITIES[ch])
        elif ch in BACKSLASH:
            out.append("\\" + ch)
        else:
            out.append(ch)
    return LIST_NUMBER.sub(r"\1\\.", "".join(out))


def indicator_anchor(indicator: dict) -> str:
    """Codice in minuscolo; senza codice, il nome senza accenti con "-" fra le parole."""
    if indicator.get("code"):
        return str(indicator["code"]).lower()
    name = unicodedata.normalize("NFKD", indicator["name"])
    name = "".join(ch for ch in name if not unicodedata.combining(ch)).lower()
    return re.sub(r"[^a-z0-9]+", "-", name).strip("-")


def indicator_title(indicator: dict) -> str:
    if indicator.get("code"):
        return f"{indicator['code']} — {indicator['name']}"
    return indicator["name"]


# ----------------------------------------------------------------------- generazione


def load_bundle(path: Path) -> dict:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise BundleError(f"{path}: bundle non leggibile ({exc})") from exc
    if not isinstance(data, dict):
        raise BundleError(f"{path}: il bundle non è un oggetto YAML")
    missing = [k for k in REQUIRED if k not in data]
    if missing:
        raise BundleError(f"{path}: chiavi mancanti nel bundle: {', '.join(missing)}")
    # penali.md è la pagina delle penali: un'altra sezione integrale va decisa in rpsd-doc
    sections = [s.get("anchor") for s in data["sections"]]
    if sections != list(PENALTY_SECTIONS):
        raise BundleError(f"{path}: sezioni integrali {sections}, attese {list(PENALTY_SECTIONS)}")
    anchors: dict[str, str] = {}
    for chapter in data["chapters"]:
        for ind in chapter.get("indicators", []):
            a = indicator_anchor(ind)
            if a in anchors:
                raise BundleError(f"{path}: ancora «{a}» per «{anchors[a]}» e «{ind['name']}»")
            anchors[a] = ind["name"]
    return data


def environment() -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES)),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters.update(testo=testo, ancora=indicator_anchor, titolo=indicator_title)
    return env


def render(data: dict) -> dict[str, str]:
    """Nome file → contenuto, in ordine di nome."""
    env = environment()
    source = data["source"]
    comment = f"{MARKER} · doc-export {source['id']} · {source['version']}"
    ctx = dict(data=data, comment=comment)

    def page_of(name: str) -> str:
        text = env.get_template(name).render(**ctx)
        # al più una riga vuota fra i blocchi; nessuna in coda
        return re.sub(r"\n{3,}", "\n\n", text).rstrip() + "\n"

    files = {
        ".nav.yml": page_of("nav.yml.j2"),
        "index.md": page_of("index.md.j2"),
        "indicatori.md": page_of("indicatori.md.j2"),
        "penali.md": page_of("penali.md.j2"),
    }
    return dict(sorted(files.items()))


def compare(files: dict[str, str], out: Path) -> list[str]:
    problems = []
    existing = {p.name for p in out.iterdir() if p.is_file()} if out.is_dir() else set()
    for name, content in files.items():
        target = out / name
        if name not in existing:
            problems.append(f"{target}: manca")
        elif target.read_text(encoding="utf-8") != content:
            problems.append(f"{target}: diverso dal bundle")
    for name in sorted(existing - files.keys()):
        problems.append(f"{out / name}: in più, non prodotto dal bundle")
    if out.is_dir() and any(p.is_dir() for p in out.iterdir()):
        problems.append(f"{out}: contiene sottocartelle non prodotte dal bundle")
    return problems


def write(files: dict[str, str], out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for name, content in files.items():
        (out / name).write_text(content, encoding="utf-8", newline="\n")


def all_pairs() -> tuple[list[tuple[Path, Path]], list[str]]:
    pairs, problems = [], []
    for bundle in sorted(DATA.glob("*/site.yaml")):
        out = TARGETS.get(bundle.parent.name)
        if out is None:
            problems.append(f"{bundle}: fonte senza cartella del sito in TARGETS")
        else:
            pairs.append((bundle, out))
    # una cartella generata senza bundle è un errore
    covered = {out for _, out in pairs}
    for out in TARGETS.values():
        if out.exists() and out not in covered:
            problems.append(f"{out}: cartella generata senza bundle in {DATA}")
    return pairs, problems


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("bundle", nargs="?", type=Path)
    parser.add_argument("out", nargs="?", type=Path)
    parser.add_argument("--all", action="store_true", help="tutti i bundle di data/normativa/")
    parser.add_argument("--check", action="store_true", help="confronta senza scrivere")
    args = parser.parse_args(argv)

    if args.all == bool(args.bundle):
        parser.error("indicare <bundle> <cartella> oppure --all")
    if args.bundle and not args.out:
        parser.error("manca la cartella di destinazione")
    if args.all:
        pairs, problems = all_pairs()
    else:
        pairs, problems = [(args.bundle, args.out)], []

    for bundle, out in pairs:
        try:
            files = render(load_bundle(bundle))
        except BundleError as exc:
            problems.append(str(exc))
            continue
        if args.check:
            found = compare(files, out)
            problems += found
            if not found:
                print(f"OK {out}")
        else:
            write(files, out)
            print(f"scritto {out} ({len(files)} file)")

    for p in problems:
        print(f"ERRORE {p}", file=sys.stderr)
    if problems and args.check:
        print(
            "Le pagine sulla Delibera si rigenerano dal bundle: "
            "python scripts/generate_delibera_pages.py --all",
            file=sys.stderr,
        )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
