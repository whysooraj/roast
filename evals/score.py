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
print(f"recall {len(hit)}/{len(bugs)}  missed {[b['id'] for b in bugs if b not in hit]}  unmatched_refs {len(extra)}")
sys.exit(0 if len(hit) == len(bugs) else 1)
