#!/usr/bin/env python3
import re, sys
from pathlib import Path

src = Path(sys.argv[1])
prefix = sys.argv[2] if len(sys.argv) > 2 else src.stem
max_level = int(sys.argv[3]) if len(sys.argv) > 3 else 2

# If the prefix contains a path (e.g. out/iec), make sure that folder exists
Path(prefix).parent.mkdir(parents=True, exist_ok=True)

heading = re.compile(rf"(#{{1,{max_level}}}) \S")

sections, title, buf, in_fence = [], None, [], False
for line in src.read_text(encoding="utf-8").splitlines(keepends=True):
    if line.lstrip().startswith(("```", "~~~")):
        in_fence = not in_fence
    if not in_fence and heading.match(line):
        if title is not None or buf:
            sections.append((title, buf))
        title, buf = line.lstrip("#").strip(), [line]
    else:
        buf.append(line)
sections.append((title, buf))

for i, (title, lines) in enumerate(sections, 1):
    slug = re.sub(r"[^\w]+", "-", (title or "preamble").lower()).strip("-")[:60]
    Path(f"{prefix}-{i:02d}-{slug}.md").write_text("".join(lines), encoding="utf-8")

