import importlib.util
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "storm_council_cli", ROOT / "scripts" / "storm_council.py"
)
storm_council_cli = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(storm_council_cli)


class StormCouncilCliTest(unittest.TestCase):
    def test_direct_question_creates_manual_scaffold(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle"

            stdout = io.StringIO()
            rc = storm_council_cli.main([
                "Should we replace classical routing with RL?",
                "--output",
                str(out),
                "--no-render",
            ], stdout=stdout)

            self.assertEqual(rc, 0)
            self.assertTrue((out / "01_decision_frame.md").exists())
            self.assertTrue((out / "02_perspective_scan.json").exists())
            self.assertTrue((out / "report_data.json").exists())
            self.assertIn("open this bundle", (out / "NEXT_STEPS.md").read_text(encoding="utf-8"))
            report = json.loads((out / "report_data.json").read_text(encoding="utf-8"))
            self.assertEqual(report["status"]["level"], "illustrative")
            self.assertEqual(report["run_manifest"]["dispatch_mode"], "manual_scaffold")
            self.assertIn(str(out), stdout.getvalue())

    def test_openai_provider_requires_api_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            stderr = io.StringIO()
            with mock.patch.dict(os.environ, {}, clear=True):
                rc = storm_council_cli.main([
                    "run",
                    "Should we do the thing?",
                    "--provider",
                    "openai",
                    "--output",
                    str(Path(tmp) / "bundle"),
                ], stderr=stderr)

            self.assertEqual(rc, 2)
            self.assertIn("OPENAI_API_KEY", stderr.getvalue())

    def test_model_bundle_writer_creates_artifacts_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle"
            bundle = {
                "title": "Storm Council test",
                "bottom_line": "Use a reversible pilot, not a hard replacement.",
                "decision_frame": "# 01 · Decision Frame\n\nQuestion: test?",
                "synthesis": "# 05 · Synthesis\n\nPilot first.",
                "decision_brief": "# 05 · Decision Brief\n\nPilot first.",
                "adversarial_review": "# 06 · Adversarial Review\n\nNo external retrieval ran.",
                "claims": [
                    {
                        "claim_id": "C-001",
                        "perspective": "skeptic",
                        "claim_text": "The recommendation is conditional on future evidence.",
                        "claim_type": "assumption",
                        "evidence_status": "unsupported",
                        "source_ids": [],
                    }
                ],
                "sources": [],
                "evidence": [],
                "contradictions": [],
                "next_actions": [{"text": "Collect direct source material before relying on C-001."}],
            }

            storm_council_cli.write_generated_bundle(
                out,
                "Should we do the thing?",
                bundle,
                provider="openai",
                model="test-model",
                render=True,
            )

            self.assertTrue((out / "03_claims.jsonl").exists())
            self.assertTrue((out / "03_source_registry.csv").exists())
            self.assertTrue((out / "storm_council_report.html").exists())
            report = json.loads((out / "report_data.json").read_text(encoding="utf-8"))
            self.assertEqual(report["counts"]["claims"], 1)
            self.assertEqual(report["run_manifest"]["models_per_lens"]["orchestrator"], "test-model")


if __name__ == "__main__":
    raise SystemExit(unittest.main())
