---
name: roast-diff
description: >
  Token-frugal re-eval for fix loops: audits only git diff / changed files plus
  direct callers and tests. Use for /roast-diff or "roast diff".
---

Follow `roast` (`skills/roast/SKILL.md`) in **diff mode**:
- **Scope**: `git diff` / changed files (symbols, imports, contracts, deleted-code callers) + direct callers/callees + relevant tests, config, migrations, and permissions. Do not expand to an unrelated full-repo audit unless a dependency exposes a larger risk.
- **Re-eval**: Compare every prior finding touched by the diff (`FIXED`, `STILL PRESENT`, `PARTIALLY FIXED`, `REGRESSION`).
- **Stop condition**: Stop only when target level (`>=8` Ship-ready or `>=9` Hardened) is met and 0 `CRITICAL`/`HIGH` findings remain in scope. State what was not re-audited.
