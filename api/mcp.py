"""Vercel Python Function entrypoint for the Storm Council ChatGPT MCP server."""

from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SERVER_DIR = ROOT / "apps/chatgpt/server"
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

from server import StormCouncilMcpService, StormMcpHandler, default_storage_root  # noqa: E402


class handler(StormMcpHandler):
    pass


handler.service = StormCouncilMcpService(default_storage_root(ROOT))
