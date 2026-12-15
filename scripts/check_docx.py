#!/usr/bin/env python3
"""Check figures, tables and optional layout requirements in a Pandoc Word export."""

import argparse
import json
from collections import Counter
from pathlib import Path
import posixpath
import re
import subprocess
import sys
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def markdown_counts(markdown, pandoc):
    result = subprocess.run(
        [pandoc, "--from=markdown", "--to=json", str(markdown.resolve())],
        stdout=subprocess.PIPE,
        check=True,
    )
    counts = Counter()
    pending = [json.loads(result.stdout)["blocks"]]
    while pending:
        node = pending.pop()
        if isinstance(node, dict):
            tag = node.get("t")
            if tag in {"Image", "Table"}:
                counts[tag] += 1
            pending.extend(node.values())
        elif isinstance(node, list):
            pending.extend(node)
    return counts


def embedded_images(archive, part, root, entries):
    blips = root.findall(".//a:blip", NS)
    if not blips:
        return 0
    folder, filename = posixpath.split(part)
    rels_path = posixpath.join(folder, "_rels", f"{filename}.rels")
    rels = ET.fromstring(archive.read(rels_path))
    targets = {
        rel.get("Id"): posixpath.normpath(
            rel.get("Target", "").lstrip("/") if rel.get("Target", "").startswith("/")
            else posixpath.join(folder, rel.get("Target", ""))
        )
        for rel in rels
        if rel.get("TargetMode") != "External"
    }
    return sum(
        targets.get(blip.get(f"{{{NS['r']}}}embed")) in entries for blip in blips
    )


def has_toc(root):
    instruction = f"{{{NS['w']}}}instr"
    for paragraph in root.findall(".//w:p", NS):
        parts = [node.text or "" for node in paragraph.findall(".//w:instrText", NS)]
        parts += [node.get(instruction, "") for node in paragraph.findall(".//w:fldSimple", NS)]
        if re.search(r"\bTOC(?:\s|$)", "".join(parts), flags=re.IGNORECASE):
            return True
    return False


def portrait_issues(document):
    sections = document.findall("./w:body//w:p/w:pPr/w:sectPr", NS)
    sections += document.findall("./w:body/w:sectPr", NS)
    if not sections:
        return ["no section properties found"]

    word_ns = f"{{{NS['w']}}}"
    issues = []
    for number, section in enumerate(sections, start=1):
        size = section.find("w:pgSz", NS)
        attrs = size.attrib if size is not None else {}
        orientation = attrs.get(f"{word_ns}orient", "portrait")
        if orientation == "landscape":
            issues.append(f"section {number} is marked landscape")
            continue

        try:
            width = int(attrs.get(f"{word_ns}w", "0"))
            height = int(attrs.get(f"{word_ns}h", "0"))
        except ValueError:
            width = height = 0
        if orientation != "portrait" or min(width, height) <= 0:
            issues.append(f"section {number} has unverified paper orientation or dimensions")
        elif width >= height:
            issues.append(f"section {number} has non-portrait dimensions ({width} × {height})")
    return issues


def word_counts(docx):
    counts = Counter()
    with ZipFile(docx) as archive:
        entries = set(archive.namelist())
        document = "word/document.xml"
        body = ET.fromstring(archive.read(document))
        for part in (document, "word/footnotes.xml", "word/endnotes.xml"):
            if part not in entries:
                continue
            root = body if part == document else ET.fromstring(archive.read(part))
            counts["Image"] += embedded_images(archive, part, root, entries)
            counts["Table"] += len(root.findall(".//w:tbl", NS))
    return counts, has_toc(body), portrait_issues(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("markdown", type=Path)
    parser.add_argument("docx", type=Path)
    parser.add_argument("--pandoc", default="pandoc", help="Pandoc executable name or path")
    parser.add_argument("--require-toc", action="store_true", help="require a Word TOC field")
    parser.add_argument(
        "--require-portrait", action="store_true", help="require portrait pages in every Word section"
    )
    args = parser.parse_args()

    try:
        expected = markdown_counts(args.markdown, args.pandoc)
        actual, toc, orientation_issues = word_counts(args.docx)
    except (OSError, BadZipFile, KeyError, ValueError, ET.ParseError, subprocess.CalledProcessError) as exc:
        print(f"Could not inspect both files: {exc}", file=sys.stderr)
        return 2

    print(f"Embedded images: {actual['Image']} in Word, {expected['Image']} in Markdown")
    print(f"Native tables:   {actual['Table']} in Word, {expected['Table']} in Markdown")
    print(f"Word TOC field:  {'present' if toc else 'absent'}")
    if args.require_portrait:
        print("Paper orientation: " + ("; ".join(orientation_issues) or "portrait in all sections"))
    counts_match = all(expected[kind] == actual[kind] for kind in ('Image', 'Table'))
    return int(
        not counts_match
        or (args.require_toc and not toc)
        or (args.require_portrait and bool(orientation_issues))
    )


if __name__ == "__main__":
    sys.exit(main())
