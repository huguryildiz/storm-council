# Quickstart

## Install

From the Claude Code plugin marketplace:

```text
/plugin marketplace add huguryildiz/storm-council
/plugin install storm-council@huguryildiz
```

From a local clone:

```bash
git clone https://github.com/huguryildiz/storm-council
cd storm-council
bash setup.sh
```

Start a local CLI scaffold:

```bash
./storm-council "Should a deep-RL controller replace rule-based routing in an underwater sensor network?"
```

This creates `out/<question-slug>/` with the Storm Council artifact bundle
started, plus `NEXT_STEPS.md`. It is a CLI entrypoint, not a plugin by itself.
Claude Code and Codex plugins can use the same underlying workflow.

To let the CLI ask the OpenAI API to draft an illustrative no-retrieval bundle,
use your own API key:

```bash
OPENAI_API_KEY=... ./storm-council run "Should we replace X with Y?" --provider openai
```

The provider mode does not retrieve sources or make verification true by itself;
it writes artifacts, runs the deterministic gate, and renders the report.

Then in Claude Code:

```text
/plugin marketplace add /absolute/path/to/storm-council
/plugin install storm-council@huguryildiz
```

## Run

Ask Claude Code to use the skill:

```text
Use Storm Council in council mode to evaluate whether a deep-RL controller should replace rule-based routing in an underwater sensor network.
```

The skill writes artifacts to the output folder chosen by the run. The committed
examples use `examples/network_flow_rl/` and `examples/ai_jobs_policy/`.

## Using with Codex

Storm Council also ships Codex plugin metadata. In Codex, open the plugin
browser from this repository, choose the **Storm Council Local** marketplace,
install `storm-council`, then start a new thread and ask Codex to use Storm
Council. You can still run it manually by pointing Codex at
`skills/storm-council/SKILL.md`. See
[`docs/using-with-codex.md`](using-with-codex.md).

## ChatGPT MCP MVP

The ChatGPT path is a hosted MCP server. Locally:

```bash
python3 apps/chatgpt/server/server.py --host 127.0.0.1 --port 8765
```

Expose `/mcp` through HTTPS before connecting it from ChatGPT Developer Mode. See
[`docs/chatgpt-mcp-mvp.md`](chatgpt-mcp-mvp.md).

For a Vercel beta deploy, use the included `api/mcp.py` function:

```bash
vercel
```

Then connect ChatGPT Developer Mode to:

```text
https://<project>.vercel.app/api/mcp
```

## Verify and Render

```bash
python3 scripts/verify.py examples/network_flow_rl --write
python3 scripts/render_report.py examples/network_flow_rl/report_data.json -o examples/network_flow_rl/storm_council_report.html --layer report
```

(The committed example ships the `--layer report` reading path; omit `--layer` for
the single-file `all` version that also folds in the appendix.)

Expected report path:

```text
examples/network_flow_rl/storm_council_report.html
```

## Optional Checks

```bash
python3 scripts/metadata_adapters.py examples/network_flow_rl
python3 scripts/verify.py examples/network_flow_rl --seal
python3 scripts/verify.py examples/network_flow_rl --check-seal
python3 scripts/verify.py examples/network_flow_rl --recheck --offline --write
```

Use temp copies for destructive or exploratory checks if you do not want to
rewrite committed example artifacts.

## Environment

- The verification and rendering scripts use the Python standard library.
- `pytest` is optional and only needed for `python3 -m pytest tests/`.
- `uv` is needed only for optional MCP servers configured in `.mcp.json`.
- `SEMANTIC_SCHOLAR_API_KEY` or `S2_API_KEY` enables keyed Semantic Scholar
  lookups. Storm Council research prompts try Semantic Scholar first when a key
  is configured, then fall back to `WebSearch` / `WebFetch` when no key is
  available; do not commit secrets.

On Apple Silicon, use a native arm64 Python — verify with
`python3 -c "import platform; print(platform.machine())"` (must print `arm64`).
Prefer `/opt/homebrew/bin/python3.12`; avoid the Anaconda `x86_64` `python3`.
