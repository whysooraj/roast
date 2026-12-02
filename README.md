<p align="center"><img src="assets/readme/hero.svg" alt="Polite review of cart.py finds nothing; roast finds four verified bugs with file and line" width="100%"></p>

An agent skill that makes your AI audit code like a strict senior engineer in your stack. It triages higher-order architectural slop first, traces the logic of every function, verifies each finding with a quoted line or failing input, prints a shareable scorecard, and emits a task list another agent can execute.

## Install (3 seconds)

```bash
npx github:whysooraj/roast
```

Auto-detects and installs `roast`, `roast-lite`, `roast-ultra`, and `roast-diff` into `~/.agents/skills`, `~/.claude/skills`, `~/.gemini/skills`, `~/.codex/skills`, and `~/.config/opencode/skills`.

Or via shell:

```bash
git clone https://github.com/whysooraj/roast && cd roast && ./install.sh
```

Installer flags:

- `./install.sh --dry-run` — preview target directories and file changes without writing
- `./install.sh --status` — check installed skill versions and symlinks
- `./install.sh --uninstall` — remove installed `roast*` skills

## First-run guide

1. Install `roast` using `npx github:whysooraj/roast` or `./install.sh`.
2. Open your AI coding agent in any repository.
3. Run `/roast` for a full audit, `/roast-lite` for the top 5 findings, or `/roast-diff` to audit only uncommitted/branch changes.
4. Review the scorecard and `ROAST_TASKS.md`, then fix or delegate the generated tasks.

## Example output

Running `/roast` on [`evals/fixtures/sql_backend/orders.py`](evals/fixtures/sql_backend/orders.py):

```text
+------------------------------------------+
| ROAST SCORE: 3.0 / 10   [BROKEN]         |
| Correctness 4 | Robustness 3 | Tests 0   |
| Efficiency  4 | Simplicity 7 | Sec   1   |
| Findings: 0 ARCH  1 SEC  1 PERF  1 RISK  |
+------------------------------------------+

orders.py:L2  [SEC] f-string SQL query allows injection via user_id -> parameterize with (?, (user_id,))
orders.py:L6  [PERF] N+1 query inside `for o in orders:` loop -> single JOIN or `WHERE order_id IN (...)`
orders.py:L11 [RISK] two UPDATEs without transaction/commit/rollback -> wrap in `with db:` so partial failure rolls back
```

`/roast-ultra` adds a failing repro for every `[BUG]`/`[LOGIC]` finding.

## Polite AI vs. Roast

| Prompt | Output on `cart.py` |
|---|---|
| Default AI ("review this") | *"Clean and readable! Consider adding docstrings."* (0 bugs found) |
| `/roast` | 4/4 bugs caught: `L1` mutable default, `L8` off-by-one `range(1, ...)`, `L14` negative `pct`, `L18` `ZeroDivisionError` |

## Modes & Target Levels

| Command | What it does |
|---|---|
| `/roast` | Full audit, ASCII scorecard, coverage ledger, `ROAST_TASKS.md` |
| `/roast-lite` | Top 5 findings + score only |
| `/roast-ultra` | Full audit + failing test/repro for every bug |
| `/roast-diff` | Token-frugal re-eval: audits only `git diff` + direct callers/tests |

Target gates (`--target 8|9|10`, default `8`): `>=9` **Hardened**, `>=8` **Ship-ready**, `6–7` **Fragile**, `<6` **Broken**.

## Evals

`evals/` contains 5 planted-bug fixtures (16 bugs total) and `evals/score.py`:

```bash
python3 evals/score.py evals/fixtures/py_cart report.txt
```

| Fixture | Stack | Planted Bugs | `roast` Recall |
|---|---|---|---|
| `py_cart` | Python | 4 (mutable default, off-by-one, negative %, div-by-zero) | 4/4 |
| `js_paginate` | JavaScript | 3 (slice off-by-one, `forEach(async)`, loose `==`) | 3/3 |
| `ts_react` | TypeScript / React | 3 (missing cleanup, stale closure, missing dep) | 3/3 |
| `sql_backend` | Python / SQL | 3 (SQLi, N+1 query, missing transaction) | 3/3 |
| `rust_conc` | Rust / Tokio | 3 (lock across `.await`, `.unwrap()` poison, mul overflow) | 3/3 |

## GitHub Action (PR diff)

The composite action prepares `/tmp/roast_pr.diff` from `git diff "${BASE_REF}...HEAD"` and exits non-zero if `git diff` fails. Downstream steps read `/tmp/roast_pr.diff` to run the audit.

```yaml
permissions:
  pull-requests: write

steps:
  - uses: actions/checkout@v4
    with:
      fetch-depth: 0
  - uses: whysooraj/roast@main
    with:
      base-ref: origin/main
  - name: Roast PR diff
    run: |
      cat /tmp/roast_pr.diff | claude -p "Follow skills/roast-diff/SKILL.md and audit this diff" > roast.md
      gh pr comment "${{ github.event.pull_request.number }}" --body-file roast.md
```

## Reporting false positives

Before opening an issue for a false positive or missed bug:

1. Redact all secrets, tokens, internal URLs, and proprietary business logic.
2. Replace domain-specific identifiers with minimal synthetic examples that still trigger the finding.
3. Include the `roast` mode used (`/roast`, `/roast-lite`, `/roast-ultra`, or `/roast-diff`) and the quoted finding line.

## License

MIT
