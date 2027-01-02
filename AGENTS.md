# oce-math-mcp: instructions for AI agents

Three readers, three documents:

| You want to | Read |
|---|---|
| use the tools to answer a user | [`docs/AGENT_GUIDE.md`](docs/AGENT_GUIDE.md) |
| install the server for a user | [`llms-install.md`](llms-install.md) |
| change the code of this repo | the rest of this file |

## What it is

A mathematics MCP server for any language model that can call tools (local models such as Qwen,
hosted models such as Claude). Goal: an extreme level in mathematics for the model that uses it,
with deterministic and verifiable tools. The server also produces the true answers of training
datasets (for example `mix_v4`).

## Map of the repo

| Path | What is there |
|---|---|
| `src/oce_math_mcp/tools/` | the calculations; `eng_*.py` register each operation with `@op(name, keys)` |
| `src/oce_math_mcp/drawers.py`, `levels.py` | how the operations are grouped for a client |
| `src/oce_math_mcp/auto.py` | the search and the automatic mode |
| `src/oce_math_mcp/data/` | tables, guided projects, the phrase of each operation (`about.json`) |
| `src/oce_math_mcp/catalogue.json`, `drawers.json`, `tools.json` | written by `--sync-spec`: never by hand |
| `docs/spec/` | the contract |
| `docs/operations/`, `docs/PROJECTS.md`, `docs/HANDBOOK.md` | written by the scripts of `tools/docs/`: never by hand |
| `tests/examples_v*.json` | one example that runs for each operation |
| `install.sh`, `install.ps1`, `Dockerfile` | the installation |

## Commands

```
uv sync --compile-bytecode
uv run oce-math-mcp --sync-spec
uv run python tools/docs/counts.py
uv run python tools/docs/operations_pages.py
uv run ruff check .
uv run ruff format --check .
uv run basedpyright
uv run pytest -q
```

## Read before working

1. `docs/DECISIONS.md`: decisions already taken are not argued again.
2. `docs/spec/`: the JSON-Schema contract (`SPEC_OCE_MATH_MCP_V3.md`, `oce_math_mcp_tools.json`).
3. `CLAUDE.local.md`, if present: private local notes (paths, knowledge base). It is not in git.

## Rules

- **Schema contract**: tool names and JSON schemas are shared with the training pipeline. A change
  goes into `docs/spec/oce_math_mcp_tools.json` and the spec, then `oce-math-mcp --sync-spec`
  copies it to the package and to the optional mirrors (`OCE_MATH_DATASET_DIR`, `OCE_MATH_RAG_DOC`).
- **Drawers** (D122): a model sees 101 drawers of at most 12 operations, defined in
  `src/oce_math_mcp/drawers.py`; `--sync-spec` generates their schemas. A new operation goes into the
  drawer of its subject.
- **Levels** (D123): the drawers are grouped into 55 numbered levels in `src/oce_math_mcp/levels.py`.
  A new subject gets a new drawer and a new level at the end; released numbers never change.
- **Automatic mode** (D175): `auto.py` lists three tools and the model searches the rest. A new operation needs a plain phrase in
  `data/about.json` (what it computes, in the words of a user) and an example in `tests/examples_v*.json`. The search reads
  English only, like everything in the repo: the model translates the words of its user. A new subject joins an existing level when it can: no level for every request.
- **Purpose**: the model that uses the server does no arithmetic. A calculation done by hand to answer the maintainer is a gap:
  it becomes an operation, and its steps become a guided project.
- **Pages written by a script** (D220): after a change of the operations run `tools/docs/operations_pages.py`; after a change of
  `docs/handbook_topics.json` run `tools/docs/handbook_page.py`. A test compares the pages with the code.
- **Projects** (D154): guided projects are data in `src/oce_math_mcp/data/projects.json`; after a change run
  `tools/docs/projects_page.py`, which writes `docs/PROJECTS.md`. Never edit that page by hand.
- **Security**: never `eval`, `exec`, `compile`, `sympify`, `parse_expr`, `__import__` on input
  text. Allow-list AST parser. Timeout in a separate process (a thread cannot be stopped).
- **TDD**: first the failing test, then the code. Every bug found becomes a test.
- **Measured numbers**: times, counts and percentages come from a script or a test, never from a
  guess. What is not measured is written as "not tested, assumption".
- **Version and changelog** updated at every change (`VERSION` and `CHANGELOG.md`).
- **Release**: follow `docs/RELEASING.md`; the GitHub About box and topics come from
  `docs/github_about.json` and are published with `tools/release/publish_github.py`.
- **Quality**: `ruff check`, `ruff format --check`, `basedpyright`, `pytest` all green before
  saying "done", with the output as proof.
- **No GitHub Actions**: tests run on a local machine.
- **No multi-agent workflows**: at most one focused agent.
- **Document** every decision in `docs/DECISIONS.md`.
- **Public repo**: English only; no personal data, passwords, tokens, private network addresses or
  local paths. `tests/test_publishable.py` checks the files git would publish.
