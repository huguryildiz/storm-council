import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "storm_council_claude_desktop_mcp_server", ROOT / "apps/claude-desktop/server/server.py"
)
claude_desktop_server = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(claude_desktop_server)


class ClaudeDesktopMcpServerTest(unittest.TestCase):
    def test_default_storage_root_uses_claude_desktop_subdir(self):
        root = claude_desktop_server.default_storage_root(ROOT)

        self.assertEqual(root, ROOT / "apps/claude-desktop/server/storage")

    def test_list_tools_matches_chatgpt_server(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = claude_desktop_server.StormCouncilMcpService(Path(tmp))
            response = claude_desktop_server.handle_mcp_request(
                {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
                service,
            )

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

    def test_serve_stdio_round_trip_create_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = claude_desktop_server.StormCouncilMcpService(Path(tmp))
            request = {
                "jsonrpc": "2.0",
                "id": "create",
                "method": "tools/call",
                "params": {
                    "name": "create_storm_council_run",
                    "arguments": {"question": "Should we replace X with Y?"},
                },
            }
            stdin = io.StringIO(json.dumps(request) + "\n")
            stdout = io.StringIO()

            claude_desktop_server.serve_stdio(service, stdin=stdin, stdout=stdout)

        lines = [line for line in stdout.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1)
        response = json.loads(lines[0])
        self.assertEqual(response["id"], "create")
        self.assertEqual(response["result"]["structuredContent"]["status"], "created")

    def test_serve_stdio_skips_notifications(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = claude_desktop_server.StormCouncilMcpService(Path(tmp))
            notification = {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}}
            stdin = io.StringIO(json.dumps(notification) + "\n")
            stdout = io.StringIO()

            claude_desktop_server.serve_stdio(service, stdin=stdin, stdout=stdout)

        self.assertEqual(stdout.getvalue(), "")

    def test_serve_stdio_reports_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = claude_desktop_server.StormCouncilMcpService(Path(tmp))
            stdin = io.StringIO("not json\n")
            stdout = io.StringIO()

            claude_desktop_server.serve_stdio(service, stdin=stdin, stdout=stdout)

        response = json.loads(stdout.getvalue().strip())
        self.assertEqual(response["error"]["code"], -32700)


if __name__ == "__main__":
    raise SystemExit(unittest.main())
