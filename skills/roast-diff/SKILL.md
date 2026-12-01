---
name: roast-diff
description: >
  Token-frugal re-eval for fix loops: audits only git diff / changed files plus
  direct callers and tests. Use for /roast-diff or "roast diff".
---

Follow `roast` (`skills/roast/SKILL.md`) in **diff mode**:
- Audit only `git diff` / changed files + direct callers and tests.
- Check against target level (`>=8` Ship-ready or `>=9` Hardened). Stop loop when met.
