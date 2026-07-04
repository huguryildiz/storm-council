# Claude Desktop MCP MVP

Claude Desktop (unlike Claude Code) has no native skill/subagent mechanism, so
it needs the same kind of MCP bridge that ChatGPT uses. This wraps
`apps/chatgpt/server/server.py`: it imports and reuses the same
`StormCouncilMcpService`/`handle_mcp_request`, so the tool surface and
storage-artifact logic can't silently drift apart — only the transport
differs. Claude Desktop launches local MCP servers
as a subprocess and speaks newline-delimited JSON-RPC over stdin/stdout,
instead of MCP-over-HTTP.

The model in Claude Desktop remains the LLM/orchestrator; this server only
stores artifacts and runs deterministic verification/rendering — same as the
ChatGPT path.

## Local run

```bash
python3 apps/claude-desktop/server/server.py
```

It reads JSON-RPC requests from stdin and writes responses to stdout, one per
line. There is nothing to browse to directly — it's meant to be launched by
Claude Desktop, not opened in a terminal by a human.

## Claude Desktop config

Add an entry to `claude_desktop_config.json`
(macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "storm-council": {
      "command": "python3",
      "args": ["/absolute/path/to/storm-council/apps/claude-desktop/server/server.py"]
    }
  }
}
```

Restart Claude Desktop, then start a new chat and ask Claude to use Storm
Council. Claude drives the tool calls; you (or Claude, reading
`skills/storm-council/SKILL.md`) still author the actual stage content — this
server never calls an LLM itself.

## Storage

Artifacts are stored under `apps/claude-desktop/server/storage/<run_id>/` by
default. Set `STORM_COUNCIL_RUN_ROOT` to point elsewhere (same env var the
ChatGPT server honors).

## Tools

Same five tools as the ChatGPT MCP server:

- `create_storm_council_run` - creates a scaffold bundle for a decision question.
- `save_stage_artifact` - saves one allowed Storm Council artifact.
- `verify_storm_council_run` - runs `scripts/verify.py` through the shared Python API.
- `render_storm_council_report` - writes `storm_council_report.html`.
- `get_storm_council_report` - returns report metadata and optionally HTML.

This MVP intentionally has no widget UI and no server-side LLM calls. There is
no Vercel/remote deploy path for this transport — stdio local servers only
make sense as a subprocess Claude Desktop launches on your machine.
