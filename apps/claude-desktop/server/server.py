#!/usr/bin/env python3
"""Storm Council MCP server for Claude Desktop (local stdio transport).

Same tool surface as the ChatGPT MCP server (`apps/chatgpt/server/server.py`);
only the transport differs. Claude Desktop launches local MCP servers as a
subprocess and speaks newline-delimited JSON-RPC over stdin/stdout, so this
module reuses `StormCouncilMcpService` / `handle_mcp_request` from the ChatGPT
server and adds a stdio loop instead of an HTTP handler.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
CHATGPT_SERVER_DIR = ROOT / "apps/chatgpt/server"
if str(CHATGPT_SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(CHATGPT_SERVER_DIR))

from server import (  # noqa: E402
    StormCouncilMcpService,
    default_storage_root as _chatgpt_default_storage_root,
    handle_mcp_request,
)


def default_storage_root(root: Path = ROOT) -> Path:
    return _chatgpt_default_storage_root(root, default_subdir="apps/claude-desktop/server/storage")


def serve_stdio(service: StormCouncilMcpService, stdin=sys.stdin, stdout=sys.stdout) -> None:
    """Read one JSON-RPC message per line from stdin, write one per line to stdout.

    Messages with no `id` are notifications per JSON-RPC 2.0 and must not
    receive a response; stdout must carry protocol messages only (never logs).
    """
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "invalid JSON"}}) + "\n")
            stdout.flush()
            continue
        is_notification = isinstance(payload, dict) and "id" not in payload
        response = handle_mcp_request(payload, service)
        if is_notification:
            continue
        stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
        stdout.flush()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run the Storm Council Claude Desktop MCP server (stdio).")
    parser.add_argument(
        "--storage-root",
        type=Path,
        default=default_storage_root(ROOT),
    )
    args = parser.parse_args(argv)
    service = StormCouncilMcpService(args.storage_root)
    serve_stdio(service)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
