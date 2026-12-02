#!/usr/bin/env python3
"""Score a roast report against planted bugs.

usage: score.py <fixture_dir> <report.txt>
A bug is found if the report has a `file:L<n>` within tol lines. Extra
file:L refs not matching any planted bug count as unmatched (review by hand).
"""
import json, re, sys
from pathlib import Path

fx, rep = Path(sys.argv[1]), Path(sys.argv[2]).read_text()
bugs = json.loads((fx / "BUGS.json").read_text())
refs = [(m[0], int(m[1])) for m in re.findall(r"([\w./-]+):L(\d+)", rep)]
hit = [b for b in bugs if any(f.endswith(b["file"]) and abs(n - b["line"]) <= b["tol"] for f, n in refs)]
extra = [r for r in refs if not any(r[0].endswith(b["file"]) and abs(r[1] - b["line"]) <= b["tol"] for b in bugs)]

tp, fp = len(hit), len(extra)
total_refs = len(refs)
recall = tp / len(bugs) if bugs else 1.0
precision = tp / total_refs if total_refs else (1.0 if not bugs else 0.0)
fpr = fp / total_refs if total_refs else 0.0
f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
missed = [b["id"] for b in bugs if b not in hit]

print(
    f"recall {tp}/{len(bugs)} ({recall:.2f})  precision {precision:.2f}  "
    f"fpr {fpr:.2f}  f1 {f1:.2f}  missed {missed}  unmatched_refs {fp}"
)
ok = (tp == len(bugs)) and (bool(bugs) or fp == 0)
sys.exit(0 if ok else 1)
