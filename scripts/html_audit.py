#!/usr/bin/env python3
"""Static audit for a generated mental-model HTML report.

Usage:
    python scripts/html_audit.py report.html [--json]

The audit is deliberately dependency-free. It checks the delivery contract
from references/html-report.md, not visual quality or JavaScript behaviour.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import List, Optional, Tuple


RESOURCE_ATTRS = {
    "script": ("src",),
    "link": ("href",),
    "img": ("src", "srcset"),
    "iframe": ("src",),
    "video": ("src", "poster"),
    "audio": ("src",),
    "source": ("src", "srcset"),
    "track": ("src",),
    "embed": ("src",),
    "object": ("data",),
    "image": ("href", "xlink:href"),
}
EVIDENCE_FIELDS = ("speaker", "time", "idx", "quote", "grade")
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")
FILE_URL_RE = re.compile(r"file://", re.I)
WINDOWS_PATH_RE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:\\")
CSS_URL_RE = re.compile(r"url\(\s*([\"']?)([^\"')]+)\1\s*\)", re.I)


class AuditParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.tags: Counter[str] = Counter()
        self.metas: list[dict[str, str]] = []
        self.resource_refs: list[tuple[str, str, str]] = []
        self.inline_links: list[str] = []
        self.ev_buttons: list[tuple[dict[str, str], str]] = []
        self._button_stack: list[dict[str, str]] = []
        self._button_text: list[list[str]] = []
        self._in_title = False
        self.title_parts: list[str] = []
        self._in_script_or_style = 0

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        tag = tag.lower()
        amap = {k.lower(): (v or "") for k, v in attrs}
        self.tags[tag] += 1
        if amap.get("id"):
            self.ids.append(amap["id"])
        if tag == "meta":
            self.metas.append(amap)
        if tag == "title":
            self._in_title = True
        if tag in ("script", "style"):
            self._in_script_or_style += 1
        for attr in RESOURCE_ATTRS.get(tag, ()):
            if attr in amap and amap[attr].strip():
                self.resource_refs.append((tag, attr, amap[attr].strip()))
        href = amap.get("href", "")
        if tag == "a" and href.startswith("#") and len(href) > 1:
            self.inline_links.append(href[1:])
        if tag == "button":
            self._button_stack.append(amap)
            self._button_text.append([])

    def handle_startendtag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag.lower() in ("title", "script", "style"):
            self.handle_endtag(tag)
        if tag.lower() == "button" and self._button_stack:
            self.handle_endtag("button")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self._in_title = False
        if tag in ("script", "style") and self._in_script_or_style:
            self._in_script_or_style -= 1
        if tag == "button" and self._button_stack:
            attrs = self._button_stack.pop()
            text = " ".join(self._button_text.pop()).strip()
            classes = attrs.get("class", "").split()
            if "ev" in classes or "data-ev" in attrs:
                self.ev_buttons.append((attrs, text))

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        if self._button_text:
            self._button_text[-1].append(data)


def audit(path: Path) -> tuple[list[str], list[str], dict[str, object]]:
    errors: list[str] = []
    notes: list[str] = []
    if not path.is_file():
        return [f"file not found: {path}"], notes, {}
    try:
        raw = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        return [f"not valid UTF-8: {exc}"], notes, {}

    parser = AuditParser()
    try:
        parser.feed(raw)
        parser.close()
    except Exception as exc:  # HTMLParser is lenient; still guard malformed markup.
        errors.append(f"HTML parser error: {exc}")

    if not re.match(r"^\s*<!doctype\s+html\b", raw, re.I):
        errors.append("missing <!doctype html>")
    html_tag = re.search(r"<html\b[^>]*>", raw, re.I)
    if not html_tag or not re.search(r"\blang\s*=\s*[\"'][^\"']+[\"']", html_tag.group(0), re.I):
        errors.append("<html> must declare a non-empty lang attribute")

    meta_charset = any("charset" in m and m["charset"].strip().lower() == "utf-8" for m in parser.metas)
    viewport_ok = any(
        (m.get("name", "").lower() == "viewport" and "width=device-width" in m.get("content", "").replace(" ", "").lower())
        for m in parser.metas
    )
    if not meta_charset:
        errors.append('missing <meta charset="utf-8">')
    if not viewport_ok:
        errors.append("missing responsive viewport meta")
    if not "".join(parser.title_parts).strip():
        errors.append("missing non-empty <title>")
    if parser.tags["main"] < 1:
        errors.append("missing <main>")
    if parser.tags["h1"] != 1:
        errors.append(f"expected exactly one <h1>, got {parser.tags['h1']}")
    if parser.tags["style"] < 1:
        errors.append("missing inline <style> (report CSS must be self-contained)")
    if parser.tags["script"] < 1:
        errors.append("missing inline <script> (report interactions and evidence modal are expected)")
    styles = "\n".join(re.findall(r"<style\b[^>]*>(.*?)</style>", raw, re.I | re.S))
    if "@media" not in styles or "max-width" not in styles:
        errors.append("missing responsive @media (max-width: …) CSS")

    duplicates = sorted({x for x, n in Counter(parser.ids).items() if n > 1})
    if duplicates:
        errors.append("duplicate id(s): " + ", ".join(duplicates[:8]))
    if "article" not in parser.tags and "section" not in parser.tags:
        notes.append("no <section>/<article> structural blocks")

    # Offline/self-contained: no external or local-file resources.
    for tag, attr, value in parser.resource_refs:
        low = value.lower()
        if low.startswith(("http://", "https://", "//")):
            errors.append(f"external resource: <{tag} {attr}=\"{value[:100]}\">")
        elif low.startswith("file://"):
            errors.append(f"local file resource: <{tag} {attr}>")
        elif tag in ("link", "script") or (tag in ("img", "source") and not low.startswith("data:")):
            errors.append(f"non-inline resource: <{tag} {attr}=\"{value[:100]}\">")
    for m in CSS_URL_RE.finditer(styles):
        value = m.group(2).strip().lower()
        if not value.startswith(("data:", "#")):
            errors.append(f"non-inline CSS url(): {value[:100]}")
    if re.search(r"@import\b", styles, re.I):
        errors.append("CSS @import is not allowed in a self-contained report")
    if FILE_URL_RE.search(raw):
        errors.append("file:// URL found in deliverable")
    if WINDOWS_PATH_RE.search(raw):
        errors.append("Windows absolute path found in deliverable")
    leftover = sorted(set(PLACEHOLDER_RE.findall(raw)))
    if leftover:
        errors.append("unresolved placeholder(s): " + ", ".join(leftover[:8]))

    id_set = set(parser.ids)
    internal_targets = [t for t in parser.inline_links if t in id_set]
    missing_targets = sorted({t for t in parser.inline_links if t not in id_set})
    if len(set(internal_targets)) < 3:
        errors.append("expected at least 3 internal anchor links to section ids")
    if missing_targets:
        errors.append("internal anchor target(s) missing: " + ", ".join(missing_targets[:8]))

    evidence: dict[str, object] = {}
    ev_match = re.search(
        r'<script[^>]*\bid=["\']evidence-data["\'][^>]*\btype=["\']application/json["\'][^>]*>(.*?)</script>',
        raw, re.I | re.S,
    )
    if ev_match is None:
        ev_match = re.search(
            r'<script[^>]*\btype=["\']application/json["\'][^>]*\bid=["\']evidence-data["\'][^>]*>(.*?)</script>',
            raw, re.I | re.S,
        )
    if parser.ev_buttons:
        if ev_match is None:
            errors.append("evidence buttons exist but #evidence-data JSON script is missing")
        else:
            try:
                evidence = json.loads(ev_match.group(1))
                if not isinstance(evidence, dict):
                    raise ValueError("evidence-data must be a JSON object")
            except Exception as exc:
                errors.append(f"evidence-data is not valid JSON: {exc}")
                evidence = {}
        if parser.tags["dialog"] < 1:
            errors.append("evidence buttons exist but no <dialog> evidence modal is present")
        if not ("data-ev-prev" in raw and "data-ev-next" in raw):
            errors.append("evidence modal needs previous/next controls with data-ev-prev/data-ev-next")
        for attrs, text in parser.ev_buttons:
            eid = attrs.get("data-ev", "").strip()
            if not eid:
                errors.append("evidence button has no data-ev")
                continue
            if eid not in evidence:
                errors.append(f"evidence button points to missing record: {eid}")
            if not text and not attrs.get("aria-label"):
                errors.append(f"evidence button has no accessible name: {eid}")
        for eid, item in evidence.items():
            if not isinstance(item, dict):
                errors.append(f"evidence record {eid} is not an object")
                continue
            missing = [f for f in EVIDENCE_FIELDS if f not in item or str(item[f]).strip() == ""]
            if missing:
                errors.append(f"evidence record {eid} missing fields: {', '.join(missing)}")
        note_ids = sorted(set(evidence) - {a.get("data-ev", "").strip() for a, _ in parser.ev_buttons})
        if note_ids:
            notes.append(f"{len(note_ids)} embedded evidence record(s) have no button: {', '.join(note_ids[:5])}")

    counts = {
        "file": str(path),
        "bytes": path.stat().st_size,
        "title": "".join(parser.title_parts).strip(),
        "sections": parser.tags["section"],
        "inline_links": len(set(internal_targets)),
        "ev_buttons": len(parser.ev_buttons),
        "evidence_records": len(evidence),
        "unique_ids": len(id_set),
        "scripts": parser.tags["script"],
        "styles": parser.tags["style"],
        "dialogs": parser.tags["dialog"],
    }
    return errors, notes, counts


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Static audit for an interactive HTML report.")
    parser.add_argument("html", type=Path, help="path to the generated HTML report")
    parser.add_argument("--json", action="store_true", help="print machine-readable result")
    args = parser.parse_args(argv)
    errors, notes, counts = audit(args.html)
    if args.json:
        print(json.dumps({"passed": not errors, "errors": errors, "notes": notes, "counts": counts}, ensure_ascii=False, indent=2))
    else:
        for note in notes:
            print(f"NOTE  {note}")
        for error in errors:
            print(f"ERROR {error}")
        if not errors:
            print("HTML AUDIT PASSED")
            print(
                f"{counts.get('title')} | {counts.get('sections')} sections | "
                f"{counts.get('inline_links')} TOC targets | {counts.get('ev_buttons')} evidence buttons | "
                f"{counts.get('evidence_records')} evidence records | {counts.get('bytes'):,} bytes"
            )
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
