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
hit = [b for b in bugs if any(f.endswith(b["file"]) and abs(n - b["line"]) <= b["tol"] for f, n in refs)]
extra = [r for r in refs if not any(r[0].endswith(b["file"]) and abs(r[1] - b["line"]) <= b["tol"] for b in bugs)]

tp, fp = len(hit), len(extra)
total_refs = len(refs)
recall = tp / len(bugs) if bugs else 1.0
precision = tp / total_refs if total_refs else (1.0 if not bugs else 0.0)
fdp = fp / total_refs if total_refs else 0.0
f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
missed = [b["id"] for b in bugs if b not in hit]

print(
    f"recall {tp}/{len(bugs)} ({recall:.2f})  precision {precision:.2f}  "
    f"fdp {fdp:.2f}  f1 {f1:.2f}  missed {missed}  unmatched_refs {fp}"
)
ok = (tp == len(bugs)) and (fdp <= args.max_fdp if bugs else fp == 0)
sys.exit(0 if ok else 1)
