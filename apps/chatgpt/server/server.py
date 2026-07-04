#!/usr/bin/env python3
"""Minimal Storm Council MCP-over-HTTP server for ChatGPT App MVP.

This is intentionally UI-free and stdlib-only. The ChatGPT-side model remains
the LLM/orchestrator; this server only exposes tools that create local run
bundles, save artifacts, and run the deterministic verifier/renderer.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse


ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import storm_council  # noqa: E402


PROTOCOL_VERSION = "2025-06-18"
SAFE_ARTIFACT_RE = re.compile(
    r"^(?:"
    r"0[1-6]_[A-Za-z0-9_.-]+"
    r"|03_sources\.bib"
    r"|03_source_registry\.csv"
    r"|03_support_packets\.jsonl"
    r"|03_evidence_verdicts\.jsonl"
    r"|04_council_deliberation\.(?:md|jsonl)"
    r"|05_argument_map\.mmd"
    r"|decision_tripwires\.json"
    r"|decision_criticality\.json"
    r"|report_data\.json"
    r"|run_manifest\.json"
    r")$"
)


def default_storage_root(root: Path = ROOT, default_subdir: str = "apps/chatgpt/server/storage") -> Path:
    configured = os.environ.get("STORM_COUNCIL_RUN_ROOT")
    if configured:
        return Path(configured)
    if os.environ.get("VERCEL"):
        return Path("/tmp/storm-council-runs")
    return root / default_subdir


def _content_text(text: str) -> list[dict]:
    return [{"type": "text", "text": text}]


def _tool_result(structured: dict, message: str, meta: dict | None = None) -> dict:
    return {
        "structuredContent": structured,
        "content": _content_text(message),
        "_meta": meta or {},
    }


def _jsonrpc_result(request_id, result) -> dict:
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def _jsonrpc_error(request_id, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def _require_string(args: dict, key: str) -> str:
    value = args.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"`{key}` must be a non-empty string")
    return value.strip()


def _safe_run_id(raw: str) -> str:
    if not isinstance(raw, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,80}", raw):
        raise ValueError("`run_id` must be a safe slug returned by create_storm_council_run")
    return raw


def _safe_artifact_name(raw: str) -> str:
    if not isinstance(raw, str) or "/" in raw or "\\" in raw or ".." in raw:
        raise ValueError("artifact name must be a safe Storm Council artifact filename")
    if not SAFE_ARTIFACT_RE.fullmatch(raw):
        raise ValueError("artifact name is not in the supported Storm Council artifact set")
    return raw


class StormCouncilMcpService:
    def __init__(self, storage_root: Path):
        self.storage_root = storage_root.resolve()
        self.storage_root.mkdir(parents=True, exist_ok=True)

    def run_dir(self, run_id: str) -> Path:
        safe_id = _safe_run_id(run_id)
        path = (self.storage_root / safe_id).resolve()
        try:
            path.relative_to(self.storage_root)
        except ValueError as exc:
            raise ValueError("run_id resolves outside storage root") from exc
        return path

    def list_tools(self) -> dict:
        return {"tools": TOOL_DESCRIPTORS}

    def initialize(self) -> dict:
        return {
            "protocolVersion": PROTOCOL_VERSION,
            "serverInfo": {"name": "storm-council", "version": "0.1.0"},
            "capabilities": {"tools": {"listChanged": False}},
            "instructions": (
                "Use Storm Council for contested decision-support questions. "
                "The model writes stage content; this server stores artifacts and runs deterministic verification."
            ),
        }

    def create_run(self, question: str, run_id: str | None = None) -> dict:
        safe_id = _safe_run_id(run_id) if run_id else storm_council.slugify(question)
        run_path = self.run_dir(safe_id)
        if run_path.exists() and any(run_path.iterdir()):
            suffix = 2
            base = safe_id[:70].strip("-") or "storm-council-run"
            while True:
                candidate = f"{base}-{suffix}"
                candidate_path = self.run_dir(candidate)
                if not candidate_path.exists() or not any(candidate_path.iterdir()):
                    safe_id, run_path = candidate, candidate_path
                    break
                suffix += 1
        storm_council.create_manual_scaffold(run_path, question, force=False, render=False)
        artifacts = sorted(p.name for p in run_path.iterdir() if p.is_file())
        return {
            "run_id": safe_id,
            "question": question,
            "artifact_count": len(artifacts),
            "artifacts": artifacts,
            "status": "created",
        }

    def save_artifact(self, run_id: str, name: str, content: str) -> dict:
        run_path = self.run_dir(run_id)
        if not run_path.is_dir():
            raise ValueError("run_id not found")
        artifact = _safe_artifact_name(name)
        if not isinstance(content, str):
            raise ValueError("`content` must be a string")
        target = (run_path / artifact).resolve()
        target.relative_to(run_path)
        target.write_text(content, encoding="utf-8")
        return {
            "run_id": run_id,
            "artifact": artifact,
            "bytes": len(content.encode("utf-8")),
            "status": "saved",
        }

    def verify_run(self, run_id: str) -> dict:
        run_path = self.run_dir(run_id)
        if not run_path.is_dir():
            raise ValueError("run_id not found")
        gate = storm_council.verify_bundle(run_path)
        return {"run_id": run_id, "quality_gate": gate, "status": "verified"}

    def render_report(self, run_id: str) -> dict:
        run_path = self.run_dir(run_id)
        if not run_path.is_dir():
            raise ValueError("run_id not found")
        storm_council.render_bundle(run_path)
        report = run_path / "storm_council_report.html"
        return {
            "run_id": run_id,
            "report_ready": report.is_file(),
            "report_path": "storm_council_report.html",
            "bytes": report.stat().st_size if report.is_file() else 0,
        }

    def get_report(self, run_id: str, include_html: bool = True) -> dict:
        run_path = self.run_dir(run_id)
        if not run_path.is_dir():
            raise ValueError("run_id not found")
        report_path = run_path / "storm_council_report.html"
        report_data_path = run_path / "report_data.json"
        report_data = {}
        if report_data_path.is_file():
            report_data = json.loads(report_data_path.read_text(encoding="utf-8"))
        artifacts = sorted(p.name for p in run_path.iterdir() if p.is_file())
        result = {
            "run_id": run_id,
            "title": report_data.get("title"),
            "status": report_data.get("status", {}),
            "review": report_data.get("review", {}),
            "artifacts": artifacts,
            "report_ready": report_path.is_file(),
            "report_url": f"/runs/{run_id}/storm_council_report.html" if report_path.is_file() else None,
        }
        if include_html and report_path.is_file():
            result["report_html"] = report_path.read_text(encoding="utf-8")
        return result

    def call_tool(self, name: str, arguments: dict) -> dict:
        if not isinstance(arguments, dict):
            raise ValueError("tool arguments must be an object")
        if name == "create_storm_council_run":
            question = _require_string(arguments, "question")
            created = self.create_run(question, arguments.get("run_id"))
            return _tool_result(created, f"Created Storm Council run `{created['run_id']}`.")
        if name == "save_stage_artifact":
            run_id = _safe_run_id(_require_string(arguments, "run_id"))
            artifact = self.save_artifact(
                run_id,
                _require_string(arguments, "name"),
                arguments.get("content", ""),
            )
            return _tool_result(artifact, f"Saved `{artifact['artifact']}`.")
        if name == "verify_storm_council_run":
            run_id = _safe_run_id(_require_string(arguments, "run_id"))
            verified = self.verify_run(run_id)
            verdict = verified["quality_gate"].get("status")
            return _tool_result(verified, f"Quality gate computed: {verdict}.")
        if name == "render_storm_council_report":
            run_id = _safe_run_id(_require_string(arguments, "run_id"))
            rendered = self.render_report(run_id)
            return _tool_result(rendered, "Rendered Storm Council HTML report.")
        if name == "get_storm_council_report":
            run_id = _safe_run_id(_require_string(arguments, "run_id"))
            include_html = bool(arguments.get("include_html", True))
            report = self.get_report(run_id, include_html=include_html)
            return _tool_result(report, "Fetched Storm Council report metadata.")
        raise KeyError(f"unknown tool `{name}`")


TOOL_DESCRIPTORS = [
    {
        "name": "create_storm_council_run",
        "title": "Create Storm Council Run",
        "description": "Create a local Storm Council artifact bundle for a decision question. Does not perform retrieval or LLM generation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "question": {"type": "string", "description": "Decision question to analyze."},
                "run_id": {"type": "string", "description": "Optional safe slug. Usually omit."},
            },
            "required": ["question"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": False},
    },
    {
        "name": "save_stage_artifact",
        "title": "Save Stage Artifact",
        "description": "Save one Storm Council stage artifact into an existing run bundle.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "run_id": {"type": "string"},
                "name": {"type": "string", "description": "Safe artifact filename, for example 05_synthesis.md."},
                "content": {"type": "string"},
            },
            "required": ["run_id", "name", "content"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": False},
    },
    {
        "name": "verify_storm_council_run",
        "title": "Verify Storm Council Run",
        "description": "Run deterministic Storm Council quality-gate verification for an artifact bundle.",
        "inputSchema": {
            "type": "object",
            "properties": {"run_id": {"type": "string"}},
            "required": ["run_id"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": False},
    },
    {
        "name": "render_storm_council_report",
        "title": "Render Storm Council Report",
        "description": "Render report_data.json and nearby artifacts into storm_council_report.html.",
        "inputSchema": {
            "type": "object",
            "properties": {"run_id": {"type": "string"}},
            "required": ["run_id"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": False},
    },
    {
        "name": "get_storm_council_report",
        "title": "Get Storm Council Report",
        "description": "Fetch report metadata and, optionally, the rendered HTML for a Storm Council run.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "run_id": {"type": "string"},
                "include_html": {"type": "boolean", "default": True},
            },
            "required": ["run_id"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True},
    },
]


def handle_mcp_request(payload: dict, service: StormCouncilMcpService) -> dict:
    request_id = payload.get("id")
    method = payload.get("method")
    try:
        if method == "initialize":
            return _jsonrpc_result(request_id, service.initialize())
        if method == "tools/list":
            return _jsonrpc_result(request_id, service.list_tools())
        if method == "tools/call":
            params = payload.get("params") or {}
            if not isinstance(params, dict):
                raise ValueError("params must be an object")
            name = _require_string(params, "name")
            arguments = params.get("arguments") or {}
            return _jsonrpc_result(request_id, service.call_tool(name, arguments))
        if method == "notifications/initialized":
            return _jsonrpc_result(request_id, {})
        return _jsonrpc_error(request_id, -32601, f"method not found: {method}")
    except ValueError as exc:
        return _jsonrpc_error(request_id, -32602, str(exc))
    except KeyError as exc:
        return _jsonrpc_error(request_id, -32601, str(exc))
    except Exception as exc:  # pragma: no cover - defensive HTTP boundary.
        return _jsonrpc_error(request_id, -32000, f"server error: {exc}")


class StormMcpHandler(BaseHTTPRequestHandler):
    service: StormCouncilMcpService
    mcp_paths = frozenset({"/mcp", "/api/mcp"})
    health_paths = frozenset({"/health", "/api/health"})

    def _send_json(self, status: int, payload: dict) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_html(self, status: int, html: str) -> None:
        raw = html.encode("utf-8")
        self.send_response(status)
        self.send_header("content-type", "text/html; charset=utf-8")
        self.send_header("content-length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path in self.health_paths:
            self._send_json(200, {"ok": True, "service": "storm-council-mcp"})
            return
        match = re.fullmatch(r"/runs/([a-z0-9][a-z0-9-]{0,80})/storm_council_report\.html", parsed.path)
        if match:
            run_id = unquote(match.group(1))
            try:
                report = self.service.get_report(run_id, include_html=True)
            except ValueError as exc:
                self._send_json(404, {"error": str(exc)})
                return
            html = report.get("report_html")
            if not html:
                self._send_json(404, {"error": "report not rendered"})
                return
            self._send_html(200, html)
            return
        self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path not in self.mcp_paths:
            self._send_json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("content-length", "0"))
            body = self.rfile.read(length)
            payload = json.loads(body.decode("utf-8"))
        except (ValueError, json.JSONDecodeError):
            self._send_json(400, _jsonrpc_error(None, -32700, "invalid JSON"))
            return
        self._send_json(200, handle_mcp_request(payload, self.service))

    def log_message(self, fmt: str, *args) -> None:
        if os.environ.get("STORM_COUNCIL_MCP_DEBUG"):
            super().log_message(fmt, *args)


def build_server(host: str, port: int, storage_root: Path) -> ThreadingHTTPServer:
    service = StormCouncilMcpService(storage_root)

    class Handler(StormMcpHandler):
        pass

    Handler.service = service
    return ThreadingHTTPServer((host, port), Handler)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run the Storm Council ChatGPT MCP server.")
    parser.add_argument("--host", default=os.environ.get("HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8765")))
    parser.add_argument(
        "--storage-root",
        type=Path,
        default=default_storage_root(ROOT),
    )
    args = parser.parse_args(argv)
    server = build_server(args.host, args.port, args.storage_root)
    print(f"Storm Council MCP server listening on http://{args.host}:{args.port}/mcp")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        return 130
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
