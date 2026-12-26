#!/usr/bin/env python3
"""Usage: fix_levels_toc.py standard.pdf docling.md fixed.md"""
import re, sys
from pathlib import Path
import fitz  # PyMuPDF

pdf, md_in, md_out = sys.argv[1:4]

def norm(s):
    # ignore case, spacing and punctuation so "7.4Title" == "7.4 Title"
    return re.sub(r"[\W_]+", "", s.lower())

toc = [(lvl, norm(title), title) for lvl, title, _page in fitz.open(pdf).get_toc()]
if not toc:
    sys.exit("This PDF has no bookmarks; use the numbering-based script instead.")

LOOKAHEAD = 40          # how far ahead in the TOC to look for a match
pos, matched, unmatched = 0, 0, []
out, in_fence = [], False

for line in Path(md_in).read_text(encoding="utf-8").splitlines():
    if line.lstrip().startswith(("```", "~~~")):
        in_fence = not in_fence
    m = re.match(r"#{1,6}\s+(.*\S)\s*$", line)
    if m and not in_fence:
        text = m.group(1)
        key = norm(text)
        if key:
            for j in range(pos, min(pos + LOOKAHEAD, len(toc))):
                if toc[j][1] == key:
                    line = "#" * min(toc[j][0], 6) + " " + text
                    pos = j + 1
                    matched += 1
                    break
            else:
                unmatched.append(text)
    out.append(line)

Path(md_out).write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"{matched} headings matched to bookmarks, {len(unmatched)} left unchanged")
for t in unmatched[:30]:
    print("  unmatched:", t)
print(f"{len(toc) - pos} TOC entries after the last match were never used")
