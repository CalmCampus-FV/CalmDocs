#!/usr/bin/env python3
"""Checks the wording of built PDFs and HTML pages against the rules in AGENTS.md. No network.

Usage: scripts/check-wording.py [--pdf-dir DIR] FILE...   (.pdf or .html; default: everything in public/)

Every FILE must lie inside this repository, or be a .pdf inside DIR (where build-docs.sh wrote it).

A banned word fails the check, unless it lies inside a phrase of scripts/wording-allowlist.txt that
occurs in the same document. Some other words are only reported, to be read by a person.
"""
import argparse
import html
import re
import subprocess
import sys
import unicodedata
from bisect import bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWLIST = ROOT / "scripts" / "wording-allowlist.txt"

BANNED = [
    r"\bpilots?\b|piloot|pilote",
    r"detect|détect",
    r"diagnos",
    r"\bspots?\b",
    r"predict",
    r"prevent|préven|voorkom",
    r"\bearly\b",
    r"partner|partenaire",
    r"customer|klant",
    r"[\u2013\u2014]",
]
REPORTED = [r"daily check-in", r"\blocation", r"seek help", r"help-seeking", r"\bresults\b"]

INLINE_TAG = re.compile(r"</?(?:a|abbr|b|em|i|small|span|strong|sub|sup)\b[^>]*>", re.I)
TEXT_ATTRIBUTE = re.compile(r"""\b(?:content|alt|title|aria-label)\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)


def checked_path(arg, pdf_dir):
    """The resolved path of a file to check: a .pdf or .html inside the repository, or a .pdf inside pdf_dir."""
    path = Path(arg).resolve()
    if path.suffix not in (".pdf", ".html"):
        sys.exit(f"error: {arg} is not a .pdf or .html file")
    inside_repo = path.is_relative_to(ROOT)
    inside_pdf_dir = pdf_dir is not None and path.suffix == ".pdf" and path.is_relative_to(pdf_dir)
    if not (inside_repo or inside_pdf_dir):
        where = f"{ROOT}" + (f" or, for a .pdf, {pdf_dir}" if pdf_dir else "")
        sys.exit(f"error: {arg} is outside {where}")
    if not path.is_file():
        sys.exit(f"error: {arg} is not a file")
    return path


def pages_of(path):
    """The text of a file as a list of (label, text)."""
    if path.suffix == ".pdf":
        run = lambda *cmd: subprocess.run(cmd, check=True, capture_output=True, encoding="utf-8").stdout
        pages = run("pdftotext", "-raw", "-enc", "UTF-8", str(path), "-").split("\f")
        info = run("pdfinfo", "-enc", "UTF-8", str(path))
        # One greedy capture, then drop the leading blanks: no overlapping quantifiers to backtrack over.
        meta = [m.lstrip(" \t") for m in re.findall(r"^(?:Title|Subject|Keywords|Author):(.*)$", info, re.M)]
        labelled = [(f"page {n}", text) for n, text in enumerate(pages, 1) if text.strip()]
        if not labelled:
            sys.exit(f"error: no text in {path}")
        return labelled + [("metadata", ". ".join(meta))]
    source = path.read_text(encoding="utf-8")
    attributes = [a or b for a, b in TEXT_ATTRIBUTE.findall(source)]
    body = re.sub(r"<[^>]*>", " ", INLINE_TAG.sub("", re.sub(r"<!--.*?-->", " ", source, flags=re.S)))
    return [("text", html.unescape(body)), ("attributes", html.unescape(". ".join(attributes)))]


def normalise(text):
    """One space between words, and plain letters instead of ligatures."""
    return " ".join(unicodedata.normalize("NFKC", text).split())


def phrase_pattern(phrase):
    """The exact phrase. A line may also break after a hyphen, which leaves a space there."""
    return re.compile(re.escape(normalise(phrase)).replace(r"\-", r"\- ?"))


def sentence(text, start, end):
    left = max((m.end() for m in re.finditer(r"[.!?•] ", text[:start])), default=0)
    right = re.search(r"[.!?](?= |$)", text[end:])
    left = max(left, start - 160)
    right = min(end + right.end() if right else len(text), end + 160)
    return text[left:right].strip()


def main():
    parser = argparse.ArgumentParser(description="Checks the wording of built PDFs and HTML pages.")
    parser.add_argument("--pdf-dir", help="the folder build-docs.sh wrote the PDFs to, which may be outside the repository")
    parser.add_argument("files", nargs="*", metavar="FILE", help=".pdf or .html (default: everything in public/)")
    args = parser.parse_args()
    pdf_dir = None
    if args.pdf_dir is not None:
        pdf_dir = Path(args.pdf_dir).resolve()
        if not pdf_dir.is_dir():
            sys.exit(f"error: --pdf-dir {args.pdf_dir} is not a folder")
    shown = [Path(a) for a in args.files] or sorted(
        p for p in (ROOT / "public").rglob("*") if p.suffix in (".pdf", ".html")
    )
    files = [(path, checked_path(path, pdf_dir)) for path in shown]
    lines = ALLOWLIST.read_text(encoding="utf-8").splitlines()
    phrases = [line.split(" #")[0].strip() for line in lines if line.strip() and not line.startswith("#")]
    allowlist = {p: phrase_pattern(p) for p in phrases}
    used, failures = set(), 0

    for path, resolved in files:
        text, starts, labels = "", [], []
        for label, page in pages_of(resolved):
            starts.append(len(text))
            labels.append(label)
            text += normalise(page) + " "
        allowed = []
        for phrase, pattern in allowlist.items():
            for m in pattern.finditer(text):
                allowed.append((m.start(), m.end(), phrase))
                used.add(phrase)

        def show(kind, m, note=""):
            where = labels[bisect_right(starts, m.start()) - 1]
            print(f'{kind:8}{path.name if path.suffix == ".pdf" else path}, {where}: "{m.group()}"{note}')
            print(f"        {sentence(text, m.start(), m.end())}")

        for pattern in BANNED:
            for m in re.finditer(pattern, text, re.I):
                phrase = next((p for s, e, p in allowed if s <= m.start() and m.end() <= e), None)
                if phrase:
                    show("allowed", m)
                else:
                    show("FAIL", m)
                    failures += 1
        for pattern in REPORTED:
            for m in re.finditer(pattern, text, re.I):
                show("report", m)

    for phrase in allowlist:
        if phrase not in used:
            print(f"warning: allowlist phrase not found in any checked file: {phrase}")
    print(f"wording check: {len(files)} files, {failures} not allowed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
