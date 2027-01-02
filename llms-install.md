# Installing oce-math-mcp: guide for AI agents

This file is for an AI agent (Claude Code, Cline, Cursor and similar) that installs this MCP server for a
user. Follow the steps in order. Every step has a check: do not go to the next step until the check passes.
The human guide with the same steps is the Installation section of `README.md`.

## The short way

If the user does not need Lean 4 or a copy of the code to change, one script does steps 2 to 5: it installs the command, checks it
and prints the entry for the MCP client with the right path. Ask first, then:

```
git clone https://github.com/oce-projects/oce-math-mcp.git
sh oce-math-mcp/install.sh
```

On Windows: `powershell -ExecutionPolicy Bypass -File oce-math-mcp\install.ps1`. For Claude Code add `--claude-code` (`-ClaudeCode`):
it also registers the server. Check: the script prints `the check passed`; any other end is a failure to report to the user.
The clone can be deleted afterwards. To update run the script again, to remove the server use `--uninstall` (`-Uninstall`).

Without a clone, a client can also start the server with `uvx` (Quick start of `README.md`) or from a container (`Dockerfile`).

The long way, with a check after each step, follows.

## Before you start: ask the user

Ask these questions once, before any change:

1. Where to put the repo. Use a local folder: on a network drive the installation took 352 s instead of 20 s.
2. Whether you may install `uv` if it is missing (step 1). It installs into the user's profile.
3. Whether they want Lean 4 for `lean_check` (step 6). It downloads about 10 GB and is optional.
4. Which MCP client to register the server in (step 5).
5. What they will use it for. All 101 tools make a long list: for a local model use the automatic mode, which lists only 3 (step 5).

## Step 1: tools

Check:

```
git --version
uv --version
```

Both must print a version. If `uv` is missing and the user agreed, install it with the official installer.

Windows (PowerShell):

```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

macOS and Linux:

```
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then open a new shell (the installer changes `PATH`) and run `uv --version` again. Python is not a
separate requirement: if Python 3.12 or newer is missing, `uv` downloads it in step 3.

## Step 2: clone

```
git clone https://github.com/oce-projects/oce-math-mcp.git
```

Check: the folder `oce-math-mcp` contains `pyproject.toml` and `uv.lock`. Remember its absolute path: the
next steps call it `<REPO>`.

## Step 3: install the Python environment

```
uv sync --compile-bytecode --directory <REPO>
```

Check: the command ends without an error. On a network drive, set `UV_PROJECT_ENVIRONMENT` to a local
folder first (README, step 2).

## Step 4: self-check

```
uv run --directory <REPO> oce-math-mcp --self-check
```

Check: the exit code is 0 and the JSON report has `"ok": true` and `"tools": 101` (the drawers; 10 with
`OCE_MATH_TOOLSET=classic`). The command starts the
server over stdio exactly as an MCP client does, so a pass here means the server works.

If `"ok"` is false, read `checks[].detail` and `error` in the report, and do not register the server.
The field `lean` is information only and never makes the check fail.

## Step 5: register the server

Use the absolute `<REPO>` path.

Claude Code:

```
claude mcp add --scope user oce-math -- uv run --directory <REPO> oce-math-mcp
```

Check: `claude mcp list` shows `oce-math`.

Clients that read an `mcpServers` JSON file (Claude Desktop, Cline, Cursor and others): add this entry
to the existing file and keep the other servers. On Windows write `<REPO>` with forward slashes
(`C:/...`) or with every backslash written twice: JSON reads a single backslash as an escape.

```json
{
  "mcpServers": {
    "oce-math": {
      "command": "uv",
      "args": ["run", "--directory", "<REPO>", "oce-math-mcp"]
    }
  }
}
```

Claude Desktop reads `%APPDATA%\Claude\claude_desktop_config.json` on Windows and
`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS. Tell the user to restart the
client.

OpenAI Codex reads `~/.codex/config.toml` (`%USERPROFILE%\.codex\config.toml` on Windows):

```toml
[mcp_servers.oce-math]
command = "uv"
args = ["run", "--directory", "<REPO>", "oce-math-mcp"]
```

Gemini CLI reads the same `mcpServers` entry as above from `~/.gemini/settings.json`
(`%USERPROFILE%\.gemini\settings.json` on Windows). The Codex and Gemini CLI entries follow the
documentation of those clients; the project has not tested them.

For a local model, or to keep the prompt short, give the server the variable `OCE_MATH_TOOLSET=auto`: it lists three tools
(`find_calculation`, `calculate`, `math_eval`) and the model searches the other operations by itself. In an `mcpServers` file:

```json
"env": {"OCE_MATH_TOOLSET": "auto"}
```

With Claude Code add `--env OCE_MATH_TOOLSET=auto` before `--scope`. Check: step 4 with the same variable reports 3 as the number of tools.

To list only some levels, give the server the variable `OCE_MATH_LEVELS`. In an `mcpServers` file add it to the entry:

```json
"env": {"OCE_MATH_LEVELS": "1,9-10"}
```

With Claude Code add `--env OCE_MATH_LEVELS=1,9-10` before `--scope`. The table of the levels is in `README.md`, section
"Levels". Level 1 has arithmetic, checking and the guided projects, and a project also uses operations of levels
that are not listed.

If the client cannot start the server while step 4 passes, the client does not see `uv` on its `PATH`:
put the full path of `uv` in `command` (`where.exe uv` on Windows, `which uv` on macOS and Linux).

## Step 6 (optional): Lean 4 and Mathlib

Only if the user agreed. It downloads elan, the Lean toolchain and Mathlib (about 10 GB):

```
uv run --directory <REPO> oce-math-mcp --install-lean
```

Check: step 4 again reports `"lean": "installed"`.

The first `lean_check` after a start takes about 20 s, because the Lean REPL loads Mathlib once; the next
ones take less than 0.1 s. If the first one answers `TIMEOUT` on a slow disk, run it again.

## After the installation

Read [`docs/AGENT_GUIDE.md`](docs/AGENT_GUIDE.md): it says how to use the tools. Restart the client, then try one call: `math_eval` with
`{"expr": "2**100 + 1/3"}` must give `3802951800684688204490109616129/3`.

Tell the user what they can ask. For a whole design the tool `projects` has 197 guided projects
(`docs/PROJECTS.md`): `project_list`, then `project_guide`, then `project_run` with the values given by the user.
Never fill a missing input with the example: ask for it.

## Do not

- Do not start the HTTP transport with `--host 0.0.0.0`: it has no authentication.
- Do not use `--no-pool` for normal use: without the computing processes the 10 s timeout cannot stop a
  computation.
- Do not edit files inside the repo to make a check pass. Report the failing check to the user instead.
