---
name: roast-ultra
description: >
  Adversarial brutal audit: full roast plus a failing test or repro for every
  BUG. Use for /roast-ultra or "roast ultra".
---

Follow `roast` (`skills/roast/SKILL.md`) in **ultra mode**:
- Full audit, `/10` score breakdown, coverage ledger, and `ROAST_TASKS.md` task list.
- For every `[BUG]` or `[LOGIC]` finding, write a deterministic failing test or minimal repro that exercises the **real function, executable, or route under review** (never a detached toy expression).
- Capture expected vs actual output, exact command, and result; use isolated temp fixtures and never modify production code. For `SEC`, use a safe local PoC only. If execution is blocked by environment, provide the test and label it `NOT EXECUTED`.
