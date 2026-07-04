# ChatGPT MCP MVP

Storm Council's ChatGPT path is a hosted MCP server, not a local plugin install.
The model in ChatGPT remains the LLM/orchestrator; this server only stores
artifacts and runs deterministic verification/rendering.

## Local Run

```bash
python3 apps/chatgpt/server/server.py --host 127.0.0.1 --port 8765
```

Local endpoint:

```text
http://127.0.0.1:8765/mcp
```

For ChatGPT Developer Mode, expose that local endpoint through a secure tunnel
or deploy it behind HTTPS, then use the public `/mcp` URL when creating the
connector.

## Vercel Beta Deploy

Storm Council also includes a Vercel Python Function entrypoint:

```text
api/mcp.py
```

Deploy from the repository root:

```bash
vercel
vercel --prod
```

The deployed MCP endpoint is:

```text
https://<project>.vercel.app/api/mcp
```

Health check:

```text
https://<project>.vercel.app/api/health
```

Live instance (Vercel beta trial):

```text
https://storm-council.vercel.app/api/mcp
https://storm-council.vercel.app/api/health
```

The Vercel beta path uses `STORM_COUNCIL_RUN_ROOT` when set. Without that env
var, Vercel runs store temporary artifacts under `/tmp/storm-council-runs`.
That is acceptable for smoke tests and Developer Mode trials, but it is not
durable user storage. A public ChatGPT App needs persistent per-user storage
such as Blob/Postgres plus auth/user isolation.

## Tools

- `create_storm_council_run` - creates a scaffold bundle for a decision question.
- `save_stage_artifact` - saves one allowed Storm Council artifact.
- `verify_storm_council_run` - runs `scripts/verify.py` through the shared Python API.
- `render_storm_council_report` - writes `storm_council_report.html`.
- `get_storm_council_report` - returns report metadata and optionally HTML.

This MVP intentionally has no widget UI and no server-side LLM calls.
