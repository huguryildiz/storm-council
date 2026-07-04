import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SERVER_SPEC = importlib.util.spec_from_file_location(
    "storm_council_mcp_server_for_vercel", ROOT / "apps/chatgpt/server/server.py"
)
storm_server = importlib.util.module_from_spec(SERVER_SPEC)
SERVER_SPEC.loader.exec_module(storm_server)


def _load_vercel_module():
    spec = importlib.util.spec_from_file_location("storm_council_vercel_mcp", ROOT / "api/mcp.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_health_module():
    spec = importlib.util.spec_from_file_location("storm_council_vercel_health", ROOT / "api/health.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class VercelMcpEntrypointTest(unittest.TestCase):
    def test_vercel_entrypoint_exports_handler_with_service(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ, {"STORM_COUNCIL_RUN_ROOT": tmp}, clear=False
        ):
            module = _load_vercel_module()

        self.assertTrue(hasattr(module, "handler"))
        self.assertEqual(module.handler.__mro__[1].__name__, "StormMcpHandler")
        self.assertTrue(hasattr(module.handler, "do_POST"))
        self.assertEqual(module.handler.service.storage_root, Path(tmp).resolve())

    def test_vercel_handler_accepts_api_mcp_path(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ, {"STORM_COUNCIL_RUN_ROOT": tmp}, clear=False
        ):
            module = _load_vercel_module()

        self.assertIn("/api/mcp", module.handler.mcp_paths)
        response = storm_server.handle_mcp_request(
            {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
            module.handler.service,
        )
        self.assertIn("tools", response["result"])

    def test_vercel_default_storage_uses_tmp(self):
        with patch.dict(os.environ, {"VERCEL": "1"}, clear=True):
            root = storm_server.default_storage_root(ROOT)

        self.assertEqual(root, Path("/tmp/storm-council-runs"))

    def test_vercel_health_entrypoint_exports_handler(self):
        module = _load_health_module()

        self.assertTrue(hasattr(module, "handler"))
        self.assertTrue(hasattr(module.handler, "do_GET"))


if __name__ == "__main__":
    raise SystemExit(unittest.main())
