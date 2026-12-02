# ROAST — Product Improvement & Implementation Roadmap

**Repository:** https://github.com/whysooraj/roast  
**Default branch reviewed:** `main`  
**Review date:** 2026-12-03  
**Purpose:** Turn Roast from a promising set of code-audit agent skills into a reliable, measurable, easy-to-install engineering review product.

---

## 0. Important: scope and product direction

This document is for **the Roast repository itself**. It is not a task list for `chess-brilliant-counter` or any other repository.

Roast is currently an **agent-skill distribution project**. Its main product is a set of instructions installed into supported coding-agent skill directories. It is not currently a standalone static analyzer or a complete autonomous PR-review service.

Keep that distinction clear. Do not build an expensive dashboard or a custom AI-agent runtime before the audit method has measurable quality.

### Product promise

> Roast makes coding agents perform evidence-backed engineering audits: find real defects, explain why they matter, prove them where possible, score the code honestly, and produce repair tasks another agent can execute.

### Product principles

1. **Correctness before brutality.** Aggressive tone is branding. Evidence is the product.
2. **No invented findings.** Unverified suspicions must be separated from confirmed defects.
3. **No false confidence.** A passing unit-test suite is not proof that a project is bug-free.
4. **No fake execution claims.** Distinguish commands actually run from commands that could not be run.
5. **No hidden coverage gaps.** Unread files and untested paths must stay visible.
6. **No destructive review.** Audits must not change application code unless the user asks for fixes.
7. **Agent portability.** Keep the skill format simple and compatible with the supported agents.
8. **Measured improvement.** Every change to the audit instructions must be checked against a regression benchmark.

---

## 1. Current repository snapshot

The review inspected these current files on `main`:

- `README.md`
- `package.json`
- `bin/roast.js`
- `install.sh`
- `action.yml`
- `skills/roast/SKILL.md`
- `skills/roast-lite/SKILL.md`
- `skills/roast-ultra/SKILL.md`
- `skills/roast-diff/SKILL.md`
- `evals/score.py`
- Existing Python, JavaScript, TypeScript/React, SQL and Rust fixtures and their `BUGS.json` labels.

### What is already good

- One core skill defines the main audit method.
- `roast-lite`, `roast-ultra` and `roast-diff` are small wrappers instead of four unrelated prompts.
- The core asks for evidence, a coverage ledger and agent-executable tasks.
- Architecture triage is explicitly required before line-by-line review.
- The installer targets several agent skill directories.
- There are five planted-bug fixtures across five stack categories, with 16 labelled defects.
- `/roast-ultra` asks for repros for BUG and LOGIC findings.
- The fix-loop stop condition has explicit target levels.

### Verified product gaps

1. `evals/score.py` checks whether report line references land near planted bug lines. It reports recall and unmatched references, but it does not calculate precision, false-positive rate or finding correctness.
2. A report can receive credit for mentioning a planted line without proving the defect or proposing a valid fix.
3. The score rubric gives axis names but does not give enough objective anchors for each score from 0 to 10. The overall cap is not a complete risk-weighted formula across all six axes.
4. The core skill says to run build/tests/lint/typecheck, but the output needs a strict distinction between actually executed commands, unavailable tools and inferred status.
5. The instruction to skip line-level findings inside a structural ARCH task can hide a distinct security or externally observable defect unless an exception is stated.
6. `/roast-ultra` asks for BUG/LOGIC repros, but a detached toy expression can look like proof without exercising the real function. Repros need to be tied to the implementation under review.
7. The evaluation corpus is useful but small. It needs clean controls, near-miss cases, multi-bug interactions and held-out repositories.
8. `bin/roast.js` and `install.sh` copy skills, but there is no first-class dry-run, status, update, backup or uninstall workflow.
9. The installer copies all directories under `skills/` rather than validating a known skill manifest and required `SKILL.md` files.
10. `action.yml` writes a diff to `/tmp/roast_pr.diff`; it does not invoke an AI model, publish a review or expose a documented output contract. The README example supplies the separate Claude invocation.
11. `action.yml` interpolates the `base-ref` input into a shell script and uses `|| true`, which can hide a failed diff or missing base ref.
12. The README should state more clearly that the GitHub Action is a diff-preparation helper unless/until it runs the model and posts the review itself.
13. The project needs a consistent structured report format so Markdown, JSON, SARIF and PR annotations cannot drift apart.
14. The README and installer need a tested onboarding path for fresh machines and each supported agent, not just a list of intended directories.

These are product-level observations, not a claim that every possible file or external runtime has been exhaustively tested.

---

# 2. The 20 implementation tasks

Tasks are sorted by dependency and impact. Do not start all 20 in parallel. Complete the foundation and evaluation work first.

## Phase A — Make audits trustworthy

### T01 — Define a strict audit evidence contract

**Priority:** P0  
**Area:** `skills/roast/SKILL.md`

**Problem**  
The skill says every claim needs evidence, but it does not define a sufficiently strict evidence format. It can still produce plausible-sounding claims that are not tied to executable code or a concrete path.

**Implementation**

1. Require every confirmed finding to include:
   - Exact repository-relative path.
   - Line range or symbol/function name.
   - Relevant code quote or a precise reference to the source inspected.
   - Concrete triggering input/state.
   - Observable incorrect behaviour.
   - Why existing guards/tests do not prevent it.
   - Smallest correct fix direction.
2. Add an evidence status:
   - `CONFIRMED`: directly proven by code path, executable test, or deterministic repro.
   - `LIKELY`: strong code evidence but runtime proof is unavailable.
   - `UNVERIFIED`: plausible concern; not a confirmed finding.
3. Only `CONFIRMED` and clearly labelled `LIKELY` items may appear in the main findings section. Put `UNVERIFIED` items in a separate section and do not count them as confirmed defects.
4. Require the agent to say when line numbers are approximate or unavailable.
5. Prohibit claims such as "all tests pass" unless the test command was actually run and its exit status observed.

**Done when**

- The core skill has a compact mandatory evidence template.
- Every example finding follows it.
- Evals reject findings that only name a suspicious line but do not explain an observable failure.

### T02 — Add severity separate from finding category

**Priority:** P0  
**Area:** `skills/roast/SKILL.md`, report schema

**Problem**  
Categories such as BUG, LOGIC, SEC, RISK and PERF describe the type of issue. They do not express impact. A minor edge-case bug and a critical data-loss bug should not look equally urgent.

**Implementation**

Keep the existing finding categories. Add a separate severity:

- `P0 CRITICAL`: remote compromise, broad data exposure, catastrophic corruption, or unrecoverable data loss.
- `P1 HIGH`: exploitable security flaw, major wrong business outcome, serious data corruption or widespread outage.
- `P2 MEDIUM`: incorrect behaviour affecting a bounded set of users or inputs, significant resource waste, or fragile failure path.
- `P3 LOW`: limited impact, minor edge case, or maintainability risk with a concrete future failure mode.

Rules:

1. Severity must be justified by reachability, impact and prerequisites.
2. Do not label theoretical misuse as P0/P1 without a credible reachable path.
3. Sort by severity first, then confidence, then scope.
4. Report both category and severity, e.g. `[SEC][P1][CONFIRMED]`.
5. Keep style-only observations out of defect counts. Put them under optional cleanup suggestions.

**Done when**

- Each finding has exactly one severity and one category.
- The report explains why high-severity findings are reachable.
- The evaluation set includes low- and high-impact examples.

### T03 — Repair architecture triage so root causes do not hide security bugs

**Priority:** P0  
**Area:** `skills/roast/SKILL.md`

**Problem**  
The current instruction says to skip line-level bugs inside a module replaced by an ARCH/SLOP root task. This avoids duplicate findings, but it could suppress an independent security vulnerability or a distinct externally visible defect.

**Implementation**

1. Keep root-cause grouping for duplicate symptoms.
2. Do not suppress independent security, data-loss or externally observable findings merely because they occur in a module marked for replacement.
3. Group multiple consequences under one root finding only when they share the same root cause and the fix genuinely removes all of them.
4. State which lower-level symptoms are covered by the architecture task.
5. Keep separate findings when they require separate mitigations or have different exploit paths.

**Done when**

- A planted ARCH issue with a separate SQL injection or authorization flaw still reports the security issue.
- Duplicate symptoms are grouped without losing their impact or test evidence.

### T04 — Calibrate the six-axis scorecard

**Priority:** P0  
**Area:** `skills/roast/SKILL.md`, `evals/`

**Problem**  
The axes are useful, but a model can assign 6/10 or 8/10 without a shared anchor. The overall score is capped using correctness and security but does not adequately account for very weak tests, robustness or architecture.

**Implementation**

Define anchors for every axis:

- `0–2`: absent, broken or critically unsafe.
- `3–4`: major gaps; happy path only or important risks unhandled.
- `5–6`: functional baseline; material gaps remain.
- `7–8`: strong implementation with bounded, documented gaps.
- `9`: hardened with evidence, broad edge coverage and reliable operations.
- `10`: exceptional; requires unusually strong independent evidence. Never award by default.

Score these six axes: correctness, robustness, tests, efficiency, simplicity and security.

Then define an explicit risk-weighted overall score. Suggested starting rule:

1. Compute the weighted axis score: correctness 25%, security 20%, robustness 20%, tests 15%, simplicity 10%, efficiency 10%.
2. Apply severity caps:
   - Any confirmed P0: overall maximum 3.
   - Any confirmed P1 SEC or data-loss issue: overall maximum 5.
   - Any confirmed P1 BUG/LOGIC: overall maximum 6.
   - Missing test evidence for a critical path: overall maximum 7.
3. Round to one decimal place.
4. Explain the largest score cap in one sentence.

Treat the formula as a versioned rubric. Change weights only when benchmark data justifies it.

**Done when**

- The rubric and formula live in one source of truth.
- Two reviewers applying the rubric to the same benchmark produce similar scores.
- README examples match the current rubric.

### T05 — Make execution evidence explicit and safe

**Priority:** P0  
**Area:** `skills/roast/SKILL.md`

**Problem**  
The skill says to run build, tests, lint and typecheck, but it needs bounded execution rules and a clear way to report unavailable commands.

**Implementation**

1. Inspect project instructions before running commands: README, CONTRIBUTING, AGENTS.md, package scripts, Makefile, tox/nox, CI workflows and language manifests where present.
2. Prefer existing project commands over invented commands.
3. Use a timeout for potentially long commands. Start with focused tests, then broader checks if practical.
4. Do not run destructive migration, deployment, cleanup or network-write commands as part of an audit.
5. Never install dependencies, alter lockfiles or modify application files without user permission.
6. Report command, working directory, exit code and concise result.
7. Use explicit statuses: `PASS`, `FAIL`, `NOT RUN`, `UNAVAILABLE`, `TIMED OUT`.
8. If a command could not be run, do not infer its result from the source code.

**Done when**

- Every report has an execution ledger.
- The report never says tests passed when no command ran.
- A fixture with a deliberately failing test is reported as FAIL, not as an inferred finding only.

### T06 — Make `/roast-ultra` repros prove the real code path

**Priority:** P0  
**Area:** `skills/roast-ultra/SKILL.md`, `skills/roast/SKILL.md`

**Problem**  
A toy expression that repeats the suspected condition is not proof that the repository implementation is defective.

**Implementation**

For each BUG/LOGIC finding:

1. Prefer a failing unit/integration test that imports or calls the real function.
2. If that is not practical, write a minimal repro that invokes the actual executable, API route or public function.
3. Capture expected vs actual behaviour.
4. Show the exact command and result.
5. Keep repros deterministic and bounded.
6. Use a temporary directory or isolated fixture for file/database/network tests.
7. Do not modify production code to make the repro work.
8. For SEC, use a safe local proof of concept. Do not attack third-party services or live systems.
9. If the environment prevents execution, provide the test code and label it `NOT EXECUTED`; do not call it a failing test.

**Done when**

- Every BUG/LOGIC item has a repro status and command.
- A detached expression cannot satisfy the proof requirement.
- The benchmark includes one case where a fake repro would be rejected.

### T07 — Define audit scope and coverage ledger precisely

**Priority:** P1  
**Area:** `skills/roast/SKILL.md`

**Problem**  
The skill says to read every remaining file and list coverage, but it needs a clear rule for large repositories, generated files, vendored code and function-level coverage.

**Implementation**

1. Discover the repository tree before reviewing code.
2. Identify entrypoints, manifests, configs, CI, source, tests, migrations, scripts, deployment files and generated/vendor directories.
3. Define the review scope and exclusions before scoring.
4. Exclude binaries and generated/vendor files from line-by-line review unless they affect packaging, security or runtime behaviour.
5. Read application source, tests and configuration relevant to the requested scope.
6. Track files as `READ`, `PARTIAL`, `NOT READ`, `EXCLUDED` with a reason.
7. For large files, record the functions/classes or line ranges actually inspected.
8. Never use an unread file as evidence that a path is safe.
9. Include a scope coverage summary in the final report.

**Done when**

- Coverage ledger includes status and reason, not just a flat list.
- A large-repository fixture shows excluded/generated files clearly.
- The score does not imply complete coverage when important files were not read.

---

## Phase B — Prove Roast works

### T08 — Upgrade the evaluation scorer from recall-only to quality metrics

**Priority:** P0  
**Area:** `evals/score.py`

**Problem**  
The current scorer matches file/line references to planted bug locations. It measures recall, but cannot tell whether a finding is true, useful or a false positive.

**Implementation**

1. Introduce a report format with structured findings: `id`, `path`, `line_start`, `line_end`, `category`, `severity`, `confidence`, `claim`, `evidence`, `repro_status` and `fix`.
2. Parse structured JSON as the canonical eval input. Markdown should be a rendering of that report, not the only machine-readable output.
3. Match findings to labels using exact repository-relative paths first, then configurable line tolerance.
4. Do not use suffix-only paths that can accidentally match a different file with the same name.
5. Calculate:
   - Recall of planted defects.
   - Precision of reported findings.
   - F1 score.
   - False positives per fixture.
   - Missed defects.
   - Category and severity accuracy where labelled.
6. Preserve unmatched references as explicit false-positive candidates for review.
7. Make duplicate findings count once only when they represent the same labelled defect; report duplicate spam separately.
8. Exit non-zero when regression thresholds fail.
9. Validate malformed JSON and missing input files with useful error messages.

**Done when**

- Scorer reports precision, recall, F1, false positives and misses.
- A report that lists every bug plus 20 invented findings gets a poor precision score.
- A report that names the right line but gives unrelated evidence does not receive full credit.

### T09 — Add clean-code and near-miss controls

**Priority:** P0  
**Area:** `evals/fixtures/`, `evals/score.py`

**Problem**  
A benchmark made only of planted defects rewards finding something in every fixture. Real repositories often contain clean code and suspicious-looking code that is correct.

**Implementation**

Create fixture categories:

- `buggy`: known defects that should be found.
- `clean`: intentionally correct examples that should not produce findings.
- `near_miss`: code that looks suspicious but is safe because of an invariant, validation or surrounding call path.
- `ambiguous`: legitimate concerns that should be labelled unverified rather than confirmed.

Add at least:

1. Three clean controls for the existing stacks.
2. Two near-miss controls per stack.
3. Cases where the fix is already present in a caller or wrapper.
4. Cases with multiple issues on one line/function.
5. A regression case where an issue was fixed and must not be reported again.

**Done when**

- Clean controls produce zero confirmed findings, or every remaining finding is reviewed and justified.
- Near-miss controls test whether Roast understands surrounding context.
- The scorer gates false-positive counts.

### T10 — Expand the benchmark beyond 16 planted bugs

**Priority:** P1  
**Area:** `evals/fixtures/`, `evals/`

**Problem**  
Five fixtures are a useful smoke test, not enough evidence for a tool claiming stack-aware audits.

**Implementation**

1. Expand current Python, JavaScript, TypeScript/React, SQL and Rust fixtures with edge conditions and interacting bugs.
2. Add high-value stacks only with executable examples and maintainers able to validate them. Suggested order: Go, Java, C/C++, then PHP or C# based on expected audience.
3. Add cross-cutting scenarios: authz, SSRF, path traversal, race conditions, retry/idempotency, transaction boundaries, resource leaks, stale cache, serialization and input validation.
4. Include both small functions and multi-file defects that require following callers/configuration.
5. Keep a held-out fixture set that is not used to tune the skill text.
6. Store rationale, expected impact, root cause, valid fix direction and reproduction instructions with each label.

**Done when**

- Every fixture has a maintainer-reviewed label and a reproducible failure or explicit reasoning.
- The report includes per-stack metrics.
- Held-out results are published separately from the tuning set.

### T11 — Establish baseline and repeatable model evaluations

**Priority:** P1  
**Area:** `evals/`, `README.md`

**Problem**  
The README demonstrates that Roast catches planted bugs, but the project lacks a complete, repeatable comparison against a neutral code-review prompt and prior Roast releases.

**Implementation**

1. Define one neutral baseline prompt with the same repository, context and token/time budget.
2. Run baseline and Roast on identical fixtures.
3. Use the same model/version, settings and environment for a comparison run; record when that is impossible.
4. Store model name/version, agent version, skill commit SHA, prompt version, fixture SHA, tool availability and run date.
5. Compare precision, recall, F1, false positives, repro success and task usefulness.
6. Never claim a general model baseline from one anecdotal run.
7. Run evals before changing the core skill and after every material change.

**Done when**

- Each benchmark report is reproducible from recorded metadata.
- README claims link to actual benchmark artefacts.
- No unmeasured baseline is presented as a result.

### T12 — Add a versioned report schema and output formats

**Priority:** P1  
**Area:** `skills/roast/`, `evals/`, docs

**Problem**  
The current scorecard, prose findings and task list are generated directly as free-form text. That makes quality measurement, integrations and report comparison difficult.

**Implementation**

Define a versioned JSON report schema containing:

- `schema_version`
- `repository`, `branch`, `base_ref`, `commit_sha`
- `scope` and `coverage`
- `commands_run`
- `score.axes`, `score.overall`, `score.caps`, `score.rationale`
- `findings[]` with stable IDs, path/lines, category, severity, confidence, evidence, impact, repro and fix
- `unverified[]`
- `tasks[]` with priority, dependencies and acceptance criteria
- `limitations`

Render:

1. Human Markdown report.
2. JSON for integrations and evals.
3. SARIF for code-scanning annotations where the finding maps cleanly to a source location.

Do not fabricate fields. Missing evidence stays null or has a not-run status.

**Done when**

- JSON validates against a checked-in schema.
- Markdown and JSON represent the same findings and score.
- SARIF output passes a validator and does not invent locations.

---

## Phase C — Make the daily workflow better

### T13 — Improve `roast-diff` context and stop conditions

**Priority:** P1  
**Area:** `skills/roast-diff/SKILL.md`, `skills/roast/SKILL.md`

**Problem**  
Diff-only review saves tokens, but bugs often appear in callers, configuration, schemas, tests or deleted code outside the edited hunk.

**Implementation**

1. Read the diff and identify changed symbols, imports, public interfaces and affected data/config contracts.
2. Follow direct callers and callees far enough to understand changed behaviour.
3. Read tests that exercise changed behaviour and existing tests that should have caught the defect.
4. Inspect relevant config, migrations, permission rules and deployment settings.
5. For deleted code, inspect callers and replacement paths.
6. Do not expand to an unrelated full repository audit unless a dependency exposes a larger risk.
7. Compare every old finding touched by the diff against the new code. Mark `FIXED`, `STILL PRESENT`, `PARTIALLY FIXED` or `REGRESSION`.
8. Stop only when the target gate is met and no unaddressed P0/P1 findings remain in scope. State what was not re-audited.

**Done when**

- A diff changing a function signature triggers caller checks.
- A diff changing an auth/config contract triggers the relevant config/security checks.
- A diff review can correctly identify incomplete fixes and regressions.

### T14 — Turn the GitHub Action into a safe, honest integration

**Priority:** P0  
**Area:** `action.yml`, README, GitHub workflow examples

**Problem**  
The current composite action collects a diff into `/tmp/roast_pr.diff`. The README then invokes Claude in a separate step. The action itself does not run an AI audit or post a PR review. It also interpolates `base-ref` into shell and suppresses diff failures with `|| true`.

**Implementation — first make the preparation action correct**

1. Pass user inputs through environment variables, not direct shell interpolation.
2. Validate the base ref and confirm the ref exists.
3. Fetch sufficient history/base ref or clearly require checkout configuration.
4. Remove `|| true`; fail with a useful error when diff generation fails.
5. Write to a unique workspace path, not a fixed global `/tmp` name.
6. Expose documented outputs such as `diff-file`, `changed-files`, `base-sha` and `head-sha`.
7. Expose the exact installed skill file path from the action checkout so the caller does not assume `skills/roast-diff/SKILL.md` exists in the user's repository.
8. Add size handling for very large diffs. Do not silently truncate security-sensitive changes.
9. Document required checkout depth and the minimum token permissions.

**Implementation — then add actual review execution as a separate, explicit mode**

1. Add an opt-in model-run step or companion action.
2. Require the user to supply the provider credential as a secret.
3. Support a clear provider/command contract. Do not silently assume that `claude` or another executable exists on the runner.
4. Save Markdown and JSON reports as workflow artefacts.
5. Post PR comments only when explicitly enabled.
6. Use least-privilege permissions. Read-only audit mode should not request write permission.
7. Pin third-party actions by a reviewed immutable reference in examples intended for production.

**Done when**

- A workflow with a valid diff produces the documented outputs.
- Missing base refs and git failures fail visibly.
- Untrusted input cannot alter the shell command.
- Documentation clearly distinguishes diff preparation from AI review and PR commenting.

### T15 — Upgrade the installer: check, update, dry-run and uninstall

**Priority:** P1  
**Area:** `bin/roast.js`, `install.sh`

**Problem**  
Both installers copy every directory under `skills/`. They lack a reliable lifecycle for checking installations, updating, uninstalling and dealing with stale files.

**Implementation**

1. Create one source-of-truth manifest listing supported skills and required files.
2. Validate each listed skill has a valid `SKILL.md` and frontmatter name matching the directory.
3. Add commands/options:
   - `install` (default)
   - `--target <dir>`
   - `--dry-run`
   - `--check`
   - `--uninstall`
   - `--force` for an explicit overwrite
   - `--version` / `--help`
4. Write an install manifest into the destination with installed skill names and source version/commit.
5. Make updates idempotent. Remove stale files only when the install manifest proves Roast owns them.
6. Never delete an entire user skill directory.
7. Back up files that would be overwritten, or show a conflict and require `--force`.
8. Report exactly which agent directories were detected, skipped and updated.
9. Keep Bash and Node behaviour equivalent, or make one implementation canonical and have the other delegate to it where practical.
10. Handle symlinks, missing directories, spaces in paths and interrupted copies safely.

**Done when**

- Running install twice produces no duplicate or corrupted content.
- `--dry-run` changes nothing.
- `--check` identifies outdated or missing skills.
- `--uninstall` removes only files owned by Roast.
- Tests cover all lifecycle commands.

### T16 — Add installer/package compatibility tests

**Priority:** P1  
**Area:** `package.json`, `bin/roast.js`, `install.sh`, tests

**Problem**  
The package has a small manifest and Node installer, but no declared runtime contract or automated evidence that both install paths work on a clean machine.

**Implementation**

1. Declare the minimum supported Node version based on APIs actually used.
2. Add a test command and a CI matrix for supported Node versions and operating systems.
3. Test a clean home directory with each supported agent path.
4. Test a pre-existing destination containing an unrelated skill; it must remain untouched.
5. Test rerunning install, updating versions, missing parent directories and paths with spaces.
6. Test interrupted install recovery or ensure copies are atomic enough to avoid half-written skill folders.
7. Add package metadata (`engines`, `files`, useful keywords and version policy) where appropriate.
8. Test the documented `npx github:whysooraj/roast` command on a clean environment.
9. Add a release check that package version, changelog and git tag agree.

**Done when**

- The documented install command succeeds in CI.
- Installer tests run without writing to the maintainer's real home directory.
- Unsupported Node versions fail with a clear message.

### T17 — Make the README a complete first-run guide

**Priority:** P1  
**Area:** `README.md`, `assets/readme/`

**Problem**  
The README communicates the idea well, but it needs a dependable first-use path, clearer action boundaries and measured proof of quality.

**Implementation**

1. Keep the hero and concise value proposition.
2. Add a tested install sequence, expected output and exact command to invoke each mode in supported agents.
3. Add update and uninstall instructions.
4. Explain what Roast does and does not do: it instructs an AI coding agent; findings depend on the agent's repository/tool access and available model.
5. Clarify the difference between `roast`, `roast-lite`, `roast-ultra` and `roast-diff` with realistic examples.
6. Clarify that the current GitHub Action prepares a PR diff unless the actual model-run integration has been implemented.
7. Publish benchmark method, date, model/agent details and precision/recall results once available.
8. Add a privacy statement: whether source code leaves the machine depends on the user's coding agent/provider; the Roast installer itself should not upload repository source.
9. Add troubleshooting for unsupported agent paths, missing skill discovery, shallow git history and unavailable tools.
10. Add screenshots or terminal examples only when generated from the current release.

**Done when**

- A new user can install, invoke each mode, update and uninstall without guessing.
- Every public performance claim maps to benchmark evidence.
- No documentation implies the action runs a model when it only prepares a diff.

---

## Phase D — Turn quality into a repeatable release process

### T18 — Add a regression CI pipeline for skills, fixtures and installers

**Priority:** P0  
**Area:** `.github/workflows/`, `evals/`, installer tests

**Problem**  
A small change to the core prompt can improve one fixture and silently cause false positives or missed findings elsewhere. The project needs a gate before merging.

**Implementation**

1. Run schema validation and lint checks for all skill files.
2. Validate every skill frontmatter block and required metadata.
3. Run scorer unit tests.
4. Run the deterministic fixture/report eval suite.
5. Run installer tests in isolated temporary home directories.
6. Validate README command/path examples where feasible.
7. Add thresholds for recall, precision and false positives. Start with achievable thresholds, then tighten using evidence.
8. Keep a held-out evaluation suite out of prompt-tuning CI, and run it for releases or major prompt changes.
9. Publish evaluation artefacts for inspection.
10. Fail CI when a new report schema breaks an existing consumer.

**Done when**

- A pull request changing `SKILL.md` runs the regression suite.
- A known missed bug or clean-code false positive causes a visible CI failure.
- Eval artefacts show which fixtures regressed.

### T19 — Add a privacy-safe feedback and false-positive review loop

**Priority:** P2  
**Area:** docs, eval label workflow, optional issue template

**Problem**  
Audit quality improves when users can report false positives, missed bugs and unusable tasks. Do not collect source code or telemetry by default.

**Implementation**

1. Add an issue template for `false positive`, `missed bug`, `bad fix recommendation`, `coverage gap` and `installer failure`.
2. Ask users to provide a minimal sanitized snippet or synthetic reproduction, not a full private repository dump.
3. Store accepted cases as benchmark fixtures only with explicit permission and review.
4. Record why a finding was wrong and how the skill/eval should change.
5. Add an opt-in report export users can attach manually.
6. Do not add silent analytics or automatic source-code upload.
7. Tag regressions by skill version and agent/model where users provide that information.

**Done when**

- A false-positive report can be converted into a clean or near-miss regression fixture.
- No repository code is transmitted by Roast's installer or eval tooling.
- The privacy policy matches actual behaviour.

### T20 — Add security and supply-chain hardening for distribution

**Priority:** P1  
**Area:** package, action, installer, release workflow

**Problem**  
Roast installs files into coding-agent instruction directories and is distributed through GitHub/npm-style tooling. Users need to know exactly what is installed and trust the release path.

**Implementation**

1. Document all files installed and all directories touched.
2. Ensure installer scripts do not execute downloaded project code beyond the known installer.
3. Avoid shell interpolation of workflow inputs; quote and validate paths/refs.
4. Use least-privilege GitHub token permissions.
5. Pin dependencies/actions used in release workflows where practical.
6. Add a tagged release process with changelog and checksums for packaged artefacts if archives are produced.
7. Keep release tags immutable by policy; publish fixes as new versions.
8. Add tests for path traversal and malicious target paths in installer inputs.
9. Do not overwrite unrelated user skills or configuration files.
10. Add a security reporting contact and supported-version policy.

**Done when**

- An installer security test proves unrelated files are not modified or removed.
- The GitHub Action works with documented minimum permissions.
- A release can be traced to a commit and validated artefact.

---

# 3. Target architecture after implementation

Keep the project small. Avoid unnecessary services.

```text
roast/
├── README.md
├── package.json
├── action.yml
├── bin/
│   └── roast.js
├── install.sh
├── skills/
│   ├── roast/SKILL.md
│   ├── roast-lite/SKILL.md
│   ├── roast-ultra/SKILL.md
│   └── roast-diff/SKILL.md
├── evals/
│   ├── schema/
│   │   └── report.schema.json
│   ├── fixtures/
│   │   ├── buggy/
│   │   ├── clean/
│   │   ├── near_miss/
│   │   └── held_out/
│   ├── score.py
│   └── run_eval.py
├── tests/
│   ├── test_installer.js
│   ├── test_score.py
│   └── test_report_schema.py
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── release.yml
└── CHANGELOG.md
```

This is a target shape, not a command to create empty directories blindly. Keep files where they already work; migrate only when it improves clarity or testability.

### Data flow

```text
User invokes /roast
       |
       v
Agent reads core skill + project instructions
       |
       v
Repository scope + stack detection
       |
       v
Architecture triage and dependency tracing
       |
       v
Tests/build/lint where safe and available
       |
       v
Evidence-backed findings + coverage ledger
       |
       v
Versioned JSON report
       |--------------------|
       v                    v
Markdown scorecard       ROAST_TASKS.md
       |
       v
Optional SARIF / PR comment / eval scorer
```

The core audit method remains a skill. The eval suite and integrations verify and distribute it; they should not become a separate source of truth for the audit logic.

---

# 4. Recommended implementation order

Do not let an agent edit all files at once. Use this sequence.

| Order | Tasks | Output |
|---:|---|---|
| 1 | T01–T07 | Trustworthy audit instructions and execution rules |
| 2 | T08–T12 | Measurable evals and canonical report schema |
| 3 | T13–T14 | Better diff review and GitHub integration |
| 4 | T15–T16 | Safe installer lifecycle and package tests |
| 5 | T17 | Accurate onboarding and documentation |
| 6 | T18 | CI quality gate |
| 7 | T19–T20 | Feedback loop and distribution hardening |

### Commit discipline

- One task or one tightly related group per commit.
- Do not mix skill prompt changes with installer rewrites.
- Run the relevant evals before and after changing the core skill.
- Preserve current working behaviour unless the task explicitly replaces it.
- Update README claims in the same commit as the feature they describe.
- Never loosen a benchmark threshold just to make a failing change pass. Explain the trade-off and add evidence.

Suggested commit prefixes:

- `fix(skill): ...`
- `feat(evals): ...`
- `feat(installer): ...`
- `feat(action): ...`
- `docs: ...`
- `test: ...`

---

# 5. Definition of a successful Roast release

A release is not successful because the scorecard looks stricter or the README looks better. It is successful when all of these are true:

## Audit quality

- [ ] Confirmed findings include source evidence and an observable failure mode.
- [ ] Unverified concerns are never presented as confirmed defects.
- [ ] The score uses the documented rubric and severity caps.
- [ ] Coverage gaps are visible.
- [ ] Commands are reported as PASS/FAIL/NOT RUN/UNAVAILABLE/TIMED OUT.
- [ ] `/roast-ultra` repros exercise real code paths or are clearly marked not executed.
- [ ] Architecture grouping does not hide independent security/data-loss defects.

## Evaluation quality

- [ ] Scorer reports precision, recall, F1, false positives and misses.
- [ ] Clean and near-miss controls are included.
- [ ] At least five stack families are covered, with additional stacks added only when maintainers can validate them.
- [ ] Held-out results are kept separate from tuning results.
- [ ] Model/agent/skill/fixture versions are recorded.
- [ ] Skill changes do not regress existing benchmark results without explicit review.

## Distribution quality

- [ ] Install, check, update, dry-run and uninstall work.
- [ ] Unrelated user skills are never deleted or overwritten silently.
- [ ] Node and Bash installer behaviours are consistent.
- [ ] GitHub Action failures are visible and its output contract is documented.
- [ ] The README describes exactly what runs locally, what runs in an agent and what runs in GitHub Actions.
- [ ] Release artefacts map to a tagged commit.

## Product gate

**Target:** minimum 8/10 on the documented product scorecard, with no unresolved P0 or P1 correctness/security findings in Roast itself.

Do not chase `10/10`. A trustworthy 8.5 with published limitations beats a self-awarded 10 with weak evals.

---

# 6. Instructions to the coding agent

Paste this instruction with the file:

> Work only in `whysooraj/roast`. Read `ROAST_PRODUCT_ROADMAP.md` completely before editing. First inspect the current branch and confirm which tasks are already implemented. Do not duplicate completed work. Implement Phase A first, then the evaluation foundation in Phase B. Keep the project as an agent-skill product; do not build a dashboard or custom model runtime unless a later requirement proves it is needed. Work task by task, create focused commits, run tests/evals after each meaningful change, and update the README only when behaviour is real and verified. Never fabricate benchmark results. Never claim a task is complete without its acceptance criteria passing. At the end, run a fresh `/roast-ultra` on the Roast repository itself and report the exact commit, commands, results, unread files and remaining tasks.

**Important:** This roadmap is an implementation plan, not permission to skip review. If a requirement conflicts with current repository behaviour, inspect the code and adapt the smallest safe change while preserving the goal.
