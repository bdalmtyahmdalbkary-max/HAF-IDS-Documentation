"""Isolate which chapter crashes the LibreOffice PDF conversion."""
import os
import subprocess
import sys

import build_docx as B

OUT = "/tmp/iso"
os.makedirs(OUT, exist_ok=True)
SOFFICE = "/opt/libreoffice26.8/program/soffice"


def convert(docx):
    env = dict(os.environ)
    env["HOME"] = "/root"
    pdf = os.path.join(OUT, os.path.splitext(os.path.basename(docx))[0] + ".pdf")
    if os.path.exists(pdf):
        os.remove(pdf)
    r = subprocess.run([SOFFICE, "-env:UserInstallation=file:///tmp/lo_profile4",
                        "--headless", "--norestore", "--convert-to", "pdf",
                        "--outdir", OUT, docx],
                       capture_output=True, text=True, timeout=200, env=env)
    ok = os.path.exists(pdf) and os.path.getsize(pdf) > 0
    return ok, r.stdout.strip().splitlines()[-1:] if r.stdout else ""


def build_subset(indices, name):
    B.CHAPTERS = [B.__dict__["CHAPTERS_ALL"][i] for i in indices] if hasattr(B, "CHAPTERS_ALL") else []
    return None


# monkey-patch: keep the full list, then swap
ALL = list(B.CHAPTERS)
B.CHAPTERS_ALL = ALL

names = ["CH1", "CH2", "CH3", "CH4", "CH5", "CH6", "REFS", "APPX_A", "APPX_B", "APPX_C", "APPX_D", "APPX_E"]

only = sys.argv[1:] if len(sys.argv) > 1 else None
for i, n in enumerate(names):
    if only and n not in only:
        continue
    B.CHAPTERS = [ALL[i]]
    toc, tables, figures = B.collect()
    b = B.Builder({})
    b.build(toc, tables, figures)
    path = os.path.join(OUT, "only_%s.docx" % n)
    b.save(path)
    ok, tail = convert(path)
    print(n, "OK" if ok else "FAIL", tail)
