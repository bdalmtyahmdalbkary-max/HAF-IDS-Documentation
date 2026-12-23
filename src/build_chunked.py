# -*- coding: utf-8 -*-
"""Chunked build: LibreOffice aborts on PDF export of the full 60+ page DOCX, so
the PDF is assembled from chunks (each converted separately) and merged.

The DOCX delivered to the user is still one single file (Word/LO open it fine;
only the PDF export path is affected).

Usage:
    python build_chunked.py            # iterate until page numbers are stable
"""
import json
import os
import re
import subprocess

import fitz

import build_docx as B

OUTDIR = "/workspace/assets/documents"
DOCX_PATH = B.DOCX_PATH
PDF_PATH = os.path.join(OUTDIR, "HAF-IDS_Complete_Academic_Documentation.pdf")
WORK = "/tmp/chunks"
SOFFICE = "/tmp/lo/opt/libreoffice26.8/program/soffice"
MAP_PATH = "/workspace/hafids/page_map.json"

MARK_RE = re.compile(r"HAF(?:MK|TB|TG)\d{4}")

# groups of CHAPTERS indices, each converted as one chunk
GROUPS = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10, 11]]
NAMES = ["ch1_3", "ch4_6", "refs_ab", "appx_cde"]


def convert(docx, tag):
    os.makedirs(WORK, exist_ok=True)
    env = dict(os.environ)
    env["HOME"] = "/root"
    out = os.path.join(WORK, os.path.splitext(os.path.basename(docx))[0] + ".pdf")
    if os.path.exists(out):
        os.remove(out)
    subprocess.run([SOFFICE, "-env:UserInstallation=file:///tmp/loc_%s" % tag,
                    "--headless", "--norestore", "--convert-to", "pdf",
                    "--outdir", WORK, docx],
                   capture_output=True, text=True, timeout=280, env=env)
    if not (os.path.exists(out) and os.path.getsize(out) > 0):
        raise SystemExit("conversion failed for %s" % tag)
    return out


def state_after(all_chapters, n):
    """(counters, chapter_no, fig_in_ch) at the start of chapter index n."""
    k = t = f = 0
    ch = 0
    for blocks in all_chapters[:n]:
        for blk in blocks:
            kind = blk[0]
            if kind in ("h1", "h2"):
                k += 1
                if kind == "h1":
                    ch += 1
            elif kind == "table":
                t += 1
            elif kind == "figure":
                f += 1
    return {"toc": k, "table": t, "figure": f}, ch, 0


def build_chunks(all_chapters, toc, tables, figures, page_map, body_starts):
    """Write chunk DOCX files; body_starts = first printed page of each chapter chunk."""
    chunks = []

    B.CHAPTERS = []
    b = B.Builder(page_map)
    b.build(toc, tables, figures, include_front=True,
            state=({"toc": 0, "table": 0, "figure": 0}, 0, 0))
    p = os.path.join(WORK, "front.docx")
    b.save(p)
    chunks.append(p)

    for gi, grp in enumerate(GROUPS):
        B.CHAPTERS = [all_chapters[i] for i in grp]
        st, ch, fig = state_after(all_chapters, grp[0])
        start = body_starts[gi] if body_starts else 1
        b = B.Builder(page_map)
        b.build(toc, tables, figures, include_front=False, start_page=start,
                state=(st, ch, fig))
        p = os.path.join(WORK, NAMES[gi] + ".docx")
        b.save(p)
        chunks.append(p)

    B.CHAPTERS = all_chapters
    return chunks


def merge_pdfs(pdfs, out):
    merged = fitz.open()
    for p in pdfs:
        d = fitz.open(p)
        merged.insert_pdf(d)
        d.close()
    os.makedirs(OUTDIR, exist_ok=True)
    merged.save(out)
    n = len(merged)
    merged.close()
    return n


def scan_map(pdf):
    doc = fitz.open(pdf)
    pages = [MARK_RE.findall(page.get_text("text")) for page in doc]
    doc.close()
    body_start = next(i for i, m in enumerate(pages) if any(x.startswith("HAFMK") for x in m))
    page_map = {}
    for i, marks in enumerate(pages):
        if i < body_start:
            continue
        for m in marks:
            page_map.setdefault(m, str(i - body_start + 1))
    return page_map, body_start, len(pages)


def main():
    all_chapters = list(B.CHAPTERS)
    toc, tables, figures = B.collect()

    page_map = {}
    if os.path.exists(MAP_PATH):
        page_map = json.load(open(MAP_PATH, encoding="utf-8"))

    for it in range(4):
        # body chunk start pages depend on chunk sizes; first pass assumes 1,
        # then refine using actual page counts
        body_starts = None
        for refine in range(3):
            chunks = build_chunks(all_chapters, toc, tables, figures, page_map, body_starts)
            pdfs = [convert(c, "c%d" % i) for i, c in enumerate(chunks)]
            counts = [len(fitz.open(p)) for p in pdfs]
            starts = []
            acc = 0
            for c in counts[1:]:
                starts.append(acc + 1)
                acc += c
            if body_starts is None or starts != body_starts:
                body_starts = starts
            else:
                break
        merged_pages = merge_pdfs(pdfs, PDF_PATH)
        new_map, body_start, total = scan_map(PDF_PATH)

        # write the single-file DOCX with the current map
        B.CHAPTERS = all_chapters
        full = B.Builder(page_map)
        full.build(toc, tables, figures, include_front=True,
                   state=({"toc": 0, "table": 0, "figure": 0}, 0, 0))
        full.save(DOCX_PATH)

        changed = sum(1 for k in set(page_map) | set(new_map) if page_map.get(k) != new_map.get(k))
        print("iter", it, "pages", total, "body_start", body_start,
              "markers", len(new_map), "changed", changed, "chunk starts", body_starts, flush=True)
        page_map = new_map
        with open(MAP_PATH, "w", encoding="utf-8") as f:
            json.dump(page_map, f, ensure_ascii=False, indent=0)
        if changed == 0 and it > 0:
            break

    print("done | pages:", total, "| toc:", len(toc), "tables:", len(tables),
          "figures:", len(figures), "| markers:", len(page_map))


if __name__ == "__main__":
    main()
