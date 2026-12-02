#!/usr/bin/env python3
"""Score a roast report against planted bugs.

A bug is found if the report has a `file:L<n>` within tol lines. Extra
file:L refs not matching any planted bug count as unmatched (review by hand).
"""
import argparse, json, re, sys
from pathlib import Path

parser = argparse.ArgumentParser(description="Score a roast report against planted bugs.")
parser.add_argument("fixture_dir", type=Path, help="Fixture directory containing BUGS.json")
parser.add_argument("report", type=Path, help="Path to roast report text file")
parser.add_argument("--max-fdp", type=float, default=0.25, help="Maximum allowed false-discovery proportion (default: 0.25)")
args = parser.parse_args()

fx, rep = args.fixture_dir, args.report.read_text()
bugs = json.loads((fx / "BUGS.json").read_text())
refs = [(m[0], int(m[1])) for m in re.findall(r"([\w./-]+):L(\d+)", rep)]
matched_bugs = set()
matched_refs = set()
for ri, (f, n) in enumerate(refs):
    for bi, b in enumerate(bugs):
        if bi in matched_bugs:
            continue
        if f.endswith(b["file"]) and abs(n - b["line"]) <= b["tol"]:
            matched_bugs.add(bi)
            matched_refs.add(ri)
            break

tp = len(matched_bugs)
fp = len(refs) - len(matched_refs)
fn = len(bugs) - tp
total_refs = len(refs)
recall = tp / len(bugs) if bugs else 1.0
precision = tp / total_refs if total_refs else (1.0 if not bugs else 0.0)
fdp = fp / total_refs if total_refs else 0.0
f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
missed = [b["id"] for bi, b in enumerate(bugs) if bi not in matched_bugs]

print(
    f"recall {tp}/{len(bugs)} ({recall:.2f})  precision {precision:.2f}  "
    f"fdp {fdp:.2f}  f1 {f1:.2f}  missed {missed}  unmatched_refs {fp}"
)
ok = (tp == len(bugs)) and (fdp <= args.max_fdp if bugs else fp == 0)
sys.exit(0 if ok else 1)
