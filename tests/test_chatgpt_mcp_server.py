import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "storm_council_mcp_server", ROOT / "apps/chatgpt/server/server.py"
)
storm_server = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(storm_server)


class ChatGptMcpServerTest(unittest.TestCase):
    def test_list_tools_exposes_storm_council_actions(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = storm_server.StormCouncilMcpService(Path(tmp))
            response = storm_server.handle_mcp_request(
                {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
                service,
            )

        self.assertEqual(response["jsonrpc"], "2.0")
        tool_names = {tool["name"] for tool in response["result"]["tools"]}
        self.assertEqual(
            tool_names,
            {
                "create_storm_council_run",
                "save_stage_artifact",
                "verify_storm_council_run",
                "render_storm_council_report",
                "get_storm_council_report",
            },
        )

    def test_create_save_verify_render_and_get_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = storm_server.StormCouncilMcpService(Path(tmp))

            created = storm_server.handle_mcp_request(
                {
                    "jsonrpc": "2.0",
                    "id": "create",
                    "method": "tools/call",
                    "params": {
                        "name": "create_storm_council_run",
                        "arguments": {"question": "Should we replace X with Y?"},
                    },
                },
                service,
            )
            run_id = created["result"]["structuredContent"]["run_id"]

            saved = storm_server.handle_mcp_request(
                {
                    "jsonrpc": "2.0",
                    "id": "save",
                    "method": "tools/call",
                    "params": {
                        "name": "save_stage_artifact",
                        "arguments": {
                            "run_id": run_id,
                            "name": "05_synthesis.md",
                            "content": "# 05 - Source-Mapped Synthesis\n\nKeep the decision reversible.",
                        },
                    },
                },
                service,
            )
            self.assertEqual(saved["result"]["structuredContent"]["artifact"], "05_synthesis.md")

            verified = storm_server.handle_mcp_request(
                {
                    "jsonrpc": "2.0",
                    "id": "verify",
                    "method": "tools/call",
                    "params": {
                        "name": "verify_storm_council_run",
                        "arguments": {"run_id": run_id},
                    },
                },
                service,
            )
            self.assertIn("status", verified["result"]["structuredContent"]["quality_gate"])

            rendered = storm_server.handle_mcp_request(
                {
                    "jsonrpc": "2.0",
                    "id": "render",
                    "method": "tools/call",
                    "params": {
                        "name": "render_storm_council_report",
                        "arguments": {"run_id": run_id},
                    },
                },
                service,
            )
            self.assertTrue(rendered["result"]["structuredContent"]["report_ready"])

            report = storm_server.handle_mcp_request(
                {
                    "jsonrpc": "2.0",
                    "id": "report",
                    "method": "tools/call",
                    "params": {
                        "name": "get_storm_council_report",
                        "arguments": {"run_id": run_id},
                    },
                },
                service,
            )
            data = report["result"]["structuredContent"]
            self.assertEqual(data["run_id"], run_id)
            self.assertIn("storm_council_report.html", data["artifacts"])
            self.assertIn("<!doctype html>", data["report_html"])

    def test_save_stage_artifact_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = storm_server.StormCouncilMcpService(Path(tmp))
            run = service.create_run("Should we do this?")

            response = storm_server.handle_mcp_request(
                {
                    "jsonrpc": "2.0",
                    "id": "bad-save",
                    "method": "tools/call",
                    "params": {
                        "name": "save_stage_artifact",
                        "arguments": {
                            "run_id": run["run_id"],
                            "name": "../escape.md",
                            "content": "no",
                        },
                    },
                },
                service,
            )

        self.assertEqual(response["error"]["code"], -32602)
        self.assertIn("artifact name", response["error"]["message"])


if __name__ == "__main__":
    raise SystemExit(unittest.main())
