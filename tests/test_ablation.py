"""Tests for scripts/ablation.py — the ablation-benchmark aggregator."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import ablation  # noqa: E402


def _write_jsonl(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")


def _make_pilot(base: Path):
    q = base / "runs" / "Q-001"
    _write_jsonl(q / "bare" / "claims.jsonl", [
        {"claim_id": "A1-01", "claim_text": "x", "citations": [{"ref": "Real (2020)"}]},
        {"claim_id": "A1-02", "claim_text": "y", "citations": [{"ref": "Fake (2021)"}]},
        {"claim_id": "A1-03", "claim_text": "z", "citations": []},
    ])
    _write_jsonl(q / "storm_council" / "claims.jsonl", [
        {"claim_id": "C1-01", "claim_text": "x", "citations": [{"ref": "Real (2020)"}]},
    ])
    _write_jsonl(q / "audit" / "audit.jsonl", [
        {"arm": "bare", "claim_id": "A1-01", "citation_ref": "Real (2020)",
         "source_resolves": True, "access": "full_text", "entailment": "entails",
         "scope": "yes", "human_reviewed": False},
        {"arm": "bare", "claim_id": "A1-02", "citation_ref": "Fake (2021)",
         "source_resolves": False, "access": "unresolved",
         "entailment": "not_applicable", "scope": "not_applicable",
         "human_reviewed": False},
        {"arm": "storm_council", "claim_id": "C1-01", "citation_ref": "Real (2020)",
         "source_resolves": True, "access": "abstract_only",
         "entailment": "overclaimed-oops", "scope": "overclaimed",
         "human_reviewed": True},
    ])


class AggregateTest(unittest.TestCase):
    def test_metrics_math(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            _make_pilot(base)
            m = ablation.aggregate(base)
            bare = m["bare"]
            self.assertEqual(bare["claims_total"], 3)
            self.assertEqual(bare["cited_claims"], 2)
            self.assertAlmostEqual(bare["uncited_claim_share"], 1 / 3, places=3)
            self.assertEqual(bare["pairs_audited"], 2)
            self.assertEqual(bare["fabrication_rate"], 0.5)
            self.assertEqual(bare["entailment_rate"], 1.0)  # 1 of 1 resolved
            self.assertEqual(bare["full_text_share"], 1.0)
            sc = m["storm_council"]
            self.assertEqual(sc["overclaim_rate"], 1.0)
            self.assertEqual(sc["human_reviewed_share"], 1.0)
            # arm with no data: counts zero, ratios None
            self.assertEqual(m["search_lite"]["claims_total"], 0)
            self.assertIsNone(m["search_lite"]["fabrication_rate"])

    def test_empty_base_dir_is_all_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            m = ablation.aggregate(Path(tmp))
            for arm in ablation.ARMS:
                self.assertEqual(m[arm]["claims_total"], 0)

    def test_render_report_marks_pilot(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            _make_pilot(base)
            report = ablation.render_report(ablation.aggregate(base))
            self.assertIn("PILOT / LLM-assisted", report)
            self.assertIn("| Fabrication rate", report)
            self.assertIn("50%", report)  # bare fabrication

    def test_cli_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            _make_pilot(base)
            rc = ablation.main([str(base), "--write"])
            self.assertEqual(rc, 0)
            self.assertTrue((base / "ablation_report.md").exists())
            metrics = json.loads((base / "ablation_metrics.json").read_text())
            self.assertEqual(metrics["bare"]["fabrication_rate"], 0.5)


if __name__ == "__main__":
    unittest.main()
