"""Convert the HAF-IDS DOCX to PDF via LibreOffice and build a marker -> page map.

Usage:
    python convert.py            # convert + build page_map.json + report
    python convert.py --check    # convert + report only (no map file change)
"""
import json
import os
import re
import subprocess
import sys

import fitz

DOCX = "/workspace/assets/documents/HAF-IDS_Complete_Academic_Documentation.docx"
PDF = "/workspace/assets/documents/HAF-IDS_Complete_Academic_Documentation.pdf"
OUTDIR = "/workspace/assets/documents"
MAP_PATH = "/workspace/hafids/page_map.json"
SOFFICE = "/opt/libreoffice26.8/program/soffice"

MARK_RE = re.compile(r"HAF(?:MK|TB|TG)\d{4}")


def convert():
    env = dict(os.environ)
    env["HOME"] = "/root"
    cmd = [SOFFICE, "--headless", "--norestore", "--convert-to", "pdf",
           "--outdir", OUTDIR, DOCX]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300, env=env)
    if not os.path.exists(PDF):
        raise SystemExit("PDF not produced:\n" + r.stdout + "\n" + r.stderr)
    return r.stdout.strip()


def find_markers():
    doc = fitz.open(PDF)
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text("text")
        marks = MARK_RE.findall(text)
        pages.append(marks)
    return pages


def main():
    print(convert())
    pages = find_markers()
    print("pages:", len(pages))

    # locate first marker of the body (first TOC entry = chapter 1 heading)
    body_start = None
    for i, marks in enumerate(pages):
        if any(m.startswith("HAFMK") for m in marks):
            body_start = i
            break
    if body_start is None:
        raise SystemExit("no HAFMK marker found in PDF")

    page_map = {}
    for i, marks in enumerate(pages):
        for m in marks:
            # first occurrence wins
            if m not in page_map and i >= body_start:
                page_map[m] = str(i - body_start + 1)

    print("body_start_pdf_index:", body_start,
          "printed body pages:", len(pages) - body_start)
    print("markers in map:", len(page_map))

    # detect duplicate markers (e.g. marker text appearing twice due to header?)
    from collections import Counter
    c = Counter(m for marks in pages for m in marks)
    dups = {k: v for k, v in c.items() if v > 1}
    if dups:
        print("duplicate markers:", list(dups.items())[:10])

    if "--check" not in sys.argv:
        with open(MAP_PATH, "w", encoding="utf-8") as f:
            json.dump(page_map, f, ensure_ascii=False, indent=0)
        print("saved", MAP_PATH)
        print("sample:", dict(list(page_map.items())[:6]))
    else:
        # compare with existing map
        if os.path.exists(MAP_PATH):
            old = json.load(open(MAP_PATH, encoding="utf-8"))
            diff = {k: (old.get(k), v) for k, v in page_map.items() if old.get(k) != v}
            print("diff vs page_map.json:", len(diff), list(diff.items())[:10])
        else:
            print("no existing page_map.json")


if __name__ == "__main__":
    main()
