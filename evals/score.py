#!/usr/bin/env python3
"""Score a roast report against planted bugs.

A bug is found if the report has a `file:L<n>` within tol lines. Extra
file:L refs not matching any planted bug count as unmatched (review by hand).
"""
import argparse, json, os, re, sys
from pathlib import Path

parser = argparse.ArgumentParser(description="Score a roast report against planted bugs.")
parser.add_argument("fixture_dir", type=Path, help="Fixture directory containing BUGS.json")
parser.add_argument("report", type=Path, help="Path to roast report text file")
parser.add_argument("--max-fdp", type=float, default=0.25, help="Maximum allowed false-discovery proportion (default: 0.25)")
args = parser.parse_args()
if not 0.0 <= args.max_fdp <= 1.0:
    parser.error("--max-fdp must be between 0.0 and 1.0")


def norm_path(p: str) -> str | None:
    np = os.path.normpath(p)
    if os.path.isabs(np) or np == ".." or np.startswith(".." + os.sep):
        return None
    return np


fx, rep = args.fixture_dir, args.report.read_text()
bugs = json.loads((fx / "BUGS.json").read_text())
refs = [(norm_path(m[0]), int(m[1])) for m in re.findall(r"([\w./-]+):L(\d+)", rep)]
adj = [
    [bi for bi, b in enumerate(bugs) if f is not None and f == norm_path(b["file"]) and abs(n - b["line"]) <= b["tol"]]
    for f, n in refs
]
bug_to_ref = [-1] * len(bugs)


def kuhn(ri: int, seen: list[bool]) -> bool:
    for bi in adj[ri]:
        if seen[bi]:
            continue
        seen[bi] = True
        if bug_to_ref[bi] == -1 or kuhn(bug_to_ref[bi], seen):
            bug_to_ref[bi] = ri
            return True
    return False


matched_refs = sum(1 for ri in range(len(refs)) if kuhn(ri, [False] * len(bugs)))
matched_bugs = {bi for bi, ri in enumerate(bug_to_ref) if ri != -1}

tp = len(matched_bugs)
fp = len(refs) - matched_refs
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
