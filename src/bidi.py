# -*- coding: utf-8 -*-
"""Inline bidi isolation: wrap LTR runs (numbers, formulas, Latin terms) with LRM marks."""
import re

LRM = "\u200e"

# characters allowed inside an LTR run
_RUN_CHARS = r"A-Za-z0-9_\u03bb\u03c4\u0394\[\]\(\)\{\}=+\-\u2212\u00d7\u00b7/\u2265\u2264<>|^,.:;%"
_RUN = re.compile(r"[%s][%s ]*" % (_RUN_CHARS, _RUN_CHARS))

_TRIM = ".,:;"


def iso(text):
    """Insert LRM around maximal LTR runs so they keep their internal order in RTL text."""
    if not text:
        return text

    def repl(m):
        s = m.group(0)
        core = s.strip(" ")
        if not core:
            return s
        left = s[:len(s) - len(s.lstrip(" "))]
        right = s[len(s.rstrip(" ")):]
        # do not swallow sentence punctuation at the edges of the run
        end = len(core)
        while end > 0 and core[end - 1] in _TRIM:
            end -= 1
        head = 0
        while head < end and core[head] in _TRIM:
            head += 1
        if head >= end:
            return s
        body = core[head:end]
        tail = core[end:]
        # a run of a single letter/digit needs no isolation
        if len(body) < 2 and not body.isdigit():
            return s
        return left + LRM + body + LRM + tail + right

    return _RUN.sub(repl, text)
