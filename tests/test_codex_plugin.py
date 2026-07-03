import json
import shutil
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class CodexPluginPackagingTest(unittest.TestCase):
    def test_codex_plugin_manifest_is_valid(self):
        validator = (
            Path.home()
            / ".codex/skills/.system/plugin-creator/scripts/validate_plugin.py"
        )
        python = shutil.which("python3")
        self.assertIsNotNone(python)
        result = subprocess.run(
            [python, str(validator), str(ROOT)],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

        self.assertEqual(
            result.returncode,
            0,
            result.stdout + result.stderr,
        )

    def test_repo_marketplace_points_at_repo_root_plugin(self):
        marketplace_path = ROOT / ".agents/plugins/marketplace.json"
        marketplace = json.loads(marketplace_path.read_text(encoding="utf-8"))
        entries = {
            entry["name"]: entry
            for entry in marketplace.get("plugins", [])
        }

        self.assertEqual(marketplace["name"], "storm-council-local")
        self.assertIn("storm-council", entries)
        storm = entries["storm-council"]
        self.assertEqual(storm["source"], {"source": "local", "path": "./"})
        self.assertEqual(storm["policy"]["installation"], "AVAILABLE")
        self.assertEqual(storm["policy"]["authentication"], "ON_INSTALL")

    def test_skill_run_commands_are_host_agnostic(self):
        skill = (ROOT / "skills/storm-council/SKILL.md").read_text(encoding="utf-8")

        self.assertNotIn("CLAUDE_PLUGIN_ROOT", skill)
        self.assertIn("python3 scripts/verify.py <output_dir> --write", skill)
        self.assertIn(
            "python3 scripts/render_report.py <output_dir>/report_data.json",
            skill,
        )


if __name__ == "__main__":
    raise SystemExit(unittest.main())
