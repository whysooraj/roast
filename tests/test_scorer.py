import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import jsonschema

REPO_ROOT = Path(__file__).resolve().parent.parent
SCORER = REPO_ROOT / "evals" / "score.py"


class TestScorer(unittest.TestCase):
    def run_scorer(self, fixture_dir: Path, report_text: str, extra_args=None):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as tf:
            tf.write(report_text)
            report_path = Path(tf.name)
        try:
            cmd = [sys.executable, str(SCORER), str(fixture_dir), str(report_path)]
            if extra_args:
                cmd.extend(extra_args)
            return subprocess.run(cmd, capture_output=True, text=True)
        finally:
            report_path.unlink(missing_ok=True)

    def make_fixture(self, tmpdir: Path, bugs: list) -> Path:
        fx = tmpdir / "fixture"
        fx.mkdir()
        (fx / "BUGS.json").write_text(json.dumps(bugs))
        return fx

    def test_buggy_fixture_matching(self):
        with tempfile.TemporaryDirectory() as td:
            fx = self.make_fixture(
                Path(td),
                [
                    {"id": "B1", "file": "app.py", "line": 10, "tol": 2},
                    {"id": "B2", "file": "util.py", "line": 25, "tol": 1},
                ],
            )
            res = self.run_scorer(fx, "Found bug at ./app.py:L11 and util.py:L25")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("recall 2/2 (1.00)", res.stdout)
            self.assertIn("precision 1.00", res.stdout)
            self.assertIn("fdp 0.00", res.stdout)
            self.assertIn("f1 1.00", res.stdout)
            self.assertIn("unmatched_refs 0", res.stdout)

    def test_duplicate_ref_one_to_one_matching(self):
        with tempfile.TemporaryDirectory() as td:
            fx = self.make_fixture(
                Path(td),
                [{"id": "B1", "file": "app.py", "line": 10, "tol": 2}],
            )
            # Two refs matching the same single bug -> tp=1, fp=1, fdp=0.50
            res = self.run_scorer(
                fx,
                "app.py:L10 and duplicate app.py:L11",
                extra_args=["--max-fdp", "0.5"],
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("recall 1/1 (1.00)", res.stdout)
            self.assertIn("precision 0.50", res.stdout)
            self.assertIn("fdp 0.50", res.stdout)
            self.assertIn("unmatched_refs 1", res.stdout)

    def test_clean_control_fixture(self):
        with tempfile.TemporaryDirectory() as td:
            fx = self.make_fixture(Path(td), [])
            res = self.run_scorer(fx, "No issues found.")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("recall 0/0 (1.00)", res.stdout)
            self.assertIn("fdp 0.00", res.stdout)

    def test_max_fdp_failure(self):
        with tempfile.TemporaryDirectory() as td:
            fx = self.make_fixture(
                Path(td),
                [{"id": "B1", "file": "app.py", "line": 10, "tol": 2}],
            )
            res = self.run_scorer(
                fx,
                "app.py:L10 and app.py:L11",
                extra_args=["--max-fdp", "0.25"],
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("fdp 0.50", res.stdout)

    def test_overlapping_bug_line_tolerance(self):
        with tempfile.TemporaryDirectory() as td:
            fx = self.make_fixture(
                Path(td),
                [
                    {"id": "B1", "file": "app.py", "line": 10, "tol": 3},
                    {"id": "B2", "file": "app.py", "line": 12, "tol": 3},
                ],
            )
            res = self.run_scorer(fx, "app.py:L11")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("recall 1/2 (0.50)", res.stdout)
            self.assertIn("missed ['B2']", res.stdout)

    def test_bipartite_matching_counterexample(self):
        with tempfile.TemporaryDirectory() as td:
            fx = self.make_fixture(
                Path(td),
                [
                    {"id": "B1", "file": "app.py", "line": 10, "tol": 1},
                    {"id": "B2", "file": "app.py", "line": 12, "tol": 1},
                ],
            )
            # Greedy would match L11->B1 and fail L10->B2; Kuhn's finds L11->B2, L10->B1
            res = self.run_scorer(fx, "app.py:L11 and app.py:L10")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("recall 2/2 (1.00)", res.stdout)
            self.assertIn("precision 1.00", res.stdout)
            self.assertIn("fdp 0.00", res.stdout)

    def test_schema_validation(self):
        schema = json.loads((REPO_ROOT / "schemas" / "roast-report.schema.json").read_text())
        sample = {
            "version": "1.0",
            "overall_score": 7.5,
            "verdict": "FRAGILE",
            "axes": {
                "correctness": 7.0,
                "robustness": 7.5,
                "tests": 6.0,
                "efficiency": 8.0,
                "simplicity": 8.5,
                "security": 8.0,
            },
            "findings": [
                {
                    "severity": "MEDIUM",
                    "category": "SLOP",
                    "evidence_status": "CONFIRMED",
                    "file": "app.py",
                    "line": 10,
                    "message": "Dead helper function.",
                    "trigger": "Static inspection",
                    "observable_failure": "Unused code.",
                    "fix": "Remove unused helper.",
                }
            ],
            "coverage_ledger": {
                "files_audited": ["app.py"],
                "files_skipped": [],
            },
        }
        jsonschema.validate(instance=sample, schema=schema)

        invalid = json.loads(json.dumps(sample))
        invalid["findings"][0]["category"] = "STYLE"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=invalid, schema=schema)

    def test_all_eval_fixtures_perfect_report(self):
        fixtures = [
            "js_paginate",
            "py_cart",
            "rust_conc",
            "sql_backend",
            "ts_react",
            "py_clean_control",
        ]
        for name in fixtures:
            fx = REPO_ROOT / "evals" / "fixtures" / name
            bugs = json.loads((fx / "BUGS.json").read_text())
            report = "\n".join(f'{b["file"]}:L{b["line"]}' for b in bugs)
            res = self.run_scorer(fx, report)
            self.assertEqual(res.returncode, 0, f"{name} failed: {res.stdout} {res.stderr}")

    def test_suffix_only_mismatch_does_not_match(self):
        with tempfile.TemporaryDirectory() as td:
            fx = self.make_fixture(
                Path(td),
                [{"id": "B1", "file": "app.py", "line": 10, "tol": 2}],
            )
            res = self.run_scorer(fx, "other_app.py:L10")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("recall 0/1 (0.00)", res.stdout)

    def test_escaping_and_absolute_paths_do_not_match(self):
        with tempfile.TemporaryDirectory() as td:
            fx = self.make_fixture(
                Path(td),
                [{"id": "B1", "file": "app.py", "line": 10, "tol": 2}],
            )
            res = self.run_scorer(fx, "../app.py:L10 and /app.py:L10")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("recall 0/1 (0.00)", res.stdout)

    def test_max_fdp_bounds(self):
        with tempfile.TemporaryDirectory() as td:
            fx = self.make_fixture(Path(td), [])
            res = self.run_scorer(fx, "No issues.", extra_args=["--max-fdp", "1.5"])
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("--max-fdp must be between 0.0 and 1.0", res.stderr)


if __name__ == "__main__":
    unittest.main()
