# Compatibility

## Python

The scripts use only the Python standard library — `python3 scripts/verify.py`,
`python3 scripts/render_report.py`, `python3 scripts/metadata_adapters.py`, and
`python3 scripts/benchmark.py` all run without third-party packages.

On Apple Silicon, prefer a native arm64 Python. Verify with:

```text
python3 -c "import platform; print(platform.machine())"   # must print arm64
```

`/opt/homebrew/bin/python3.12` is native arm64; the Anaconda `x86_64` `python3`
runs under Rosetta and is silently slow. `pytest` is only needed for the
`python3 -m pytest tests/` path and may not be present in every interpreter.

## Tests

Both are valid documented checks depending on environment:

```bash
python3 -m unittest discover -s tests
python3 -m pytest tests/
```

`unittest` requires no extra package. `pytest` requires pytest to be installed.

## MCP Servers

`.mcp.json` configures:

- `semantic-scholar` via `uvx semantic-scholar-fastmcp`;
- `paper-search` via `uvx paper-search-mcp`;
- `fetch` via `uvx mcp-server-fetch`.

These servers are optional and environment-dependent. `semantic-scholar-fastmcp`
and `mcp-server-fetch` launch cleanly through `uvx`; `paper-search-mcp` has been
observed to fail with `Package 'paper-search-mcp' does not provide any
executables`, so validate it in your own environment before relying on it.

Treat MCP retrieval as optional throughout. Runs must record the retrieval tools
actually used rather than assume every configured MCP was available.

This section covers retrieval MCP servers only. Storm Council also ships its
*own* MCP servers (exposing the workflow itself to ChatGPT and Claude Desktop) —
see [`docs/chatgpt-mcp-mvp.md`](chatgpt-mcp-mvp.md) and
[`docs/claude-desktop-mcp-mvp.md`](claude-desktop-mcp-mvp.md).
