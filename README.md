<p align="center"><img src="assets/readme/hero.svg" alt="Polite review of cart.py finds nothing; roast finds four verified bugs with file and line" width="100%"></p>

An agent skill that makes your AI audit code like a strict senior engineer in your stack. It traces the logic of every function, verifies each finding with a quoted line or a failing input, scores the project, then hands back a task list another agent can execute.

## Install

```bash
git clone https://github.com/whysooraj/roast && cd roast && ./install.sh
```

Copies `skills/roast` to `~/.agents/skills`. Pass a directory to install elsewhere, for example `./install.sh ~/.claude/skills`. Any agent that reads `SKILL.md` skills can use it.

## Use

Ask your agent: `roast this repo`, `roast lite`, or `roast ultra`.

| Mode | Output |
|---|---|
| `roast lite` | Top 5 findings and a score |
| `roast` | Full audit, per-axis score, agent task list |
| `roast ultra` | Full audit plus a failing test or repro for every bug |

## What you get

- Findings, one line each, sorted by severity: `file:L42 [BUG|LOGIC|SEC|RISK|PERF|SLOP|TEST] problem -> fix`
- A coverage ledger of the files and functions actually read. Unread code is never reported as clean.
- Scores out of 10 for correctness, robustness, simplicity, efficiency, tests, security. Skeptical by default.
- Agent tasks, each with problem, evidence, exact fix, a done-when check, and dependencies.

Findings that cannot be proven go in an `unverified` list instead of the report.

## Evals

`evals/` holds small fixtures with planted bugs and a scorer.

```bash
python3 evals/score.py evals/fixtures/py_cart report.txt
```

It checks that a report cites each planted bug's `file:L<line>` within tolerance and prints recall. The fixtures are Python (4 bugs) and JavaScript (3 bugs). No benchmark results are published yet.

## License

MIT
