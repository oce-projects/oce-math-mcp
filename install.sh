#!/bin/sh
# Installs oce-math-mcp as a command of the user, checks it and prints the configuration for an MCP client.
# Needs git and uv. It changes nothing else, unless you ask for it with an option.
#   sh install.sh [--ref v0.68.0] [--claude-code] [--all-tools] [--uninstall]
set -eu

SOURCE="git+https://github.com/oce-projects/oce-math-mcp"
REF=""
CLAUDE=no
TOOLSET=auto
REMOVE=no

while [ $# -gt 0 ]; do
  case "$1" in
    --ref) [ $# -ge 2 ] || { echo "--ref needs a tag, for example v0.68.0" >&2; exit 2; }; REF="@$2"; shift ;;
    --source) [ $# -ge 2 ] || { echo "--source needs a folder or an address" >&2; exit 2; }; SOURCE="$2"; shift ;;
    --claude-code) CLAUDE=yes ;;
    --all-tools) TOOLSET=drawers ;;
    --uninstall) REMOVE=yes ;;
    -h|--help)
      echo "usage: sh install.sh [--ref TAG] [--source FOLDER] [--claude-code] [--all-tools] [--uninstall]"
      echo "  --ref TAG       a release, for example v0.68.0 (default: the latest code of main)"
      echo "  --source FOLDER install from a local copy of the repo"
      echo "  --claude-code   also register the server in Claude Code, for every project"
      echo "  --all-tools     list every tool instead of the three of the automatic mode"
      echo "  --uninstall     remove the command (and the entry of Claude Code with --claude-code)"
      exit 0 ;;
    *) echo "unknown option: $1 (see --help)" >&2; exit 2 ;;
  esac
  shift
done

command -v uv >/dev/null 2>&1 || {
  echo "uv is missing. Install it, open a new terminal and run this again:" >&2
  echo "  https://docs.astral.sh/uv/getting-started/installation/" >&2
  exit 1
}

if [ "$REMOVE" = yes ]; then
  if [ "$CLAUDE" = yes ]; then claude mcp remove oce-math --scope user || true; fi
  uv tool uninstall oce-math-mcp
  exit 0
fi

command -v git >/dev/null 2>&1 || { echo "git is missing: https://git-scm.com/downloads" >&2; exit 1; }

echo "1/3 installing"
uv tool install --force --python ">=3.12" "$SOURCE$REF"
BIN="$(uv tool dir --bin)/oce-math-mcp"

echo "2/3 checking"
if ! REPORT=$("$BIN" --self-check 2>/dev/null); then
  echo "$REPORT"
  echo "the check failed: nothing was registered" >&2
  exit 1
fi
echo "    $("$BIN" --version): the check passed"

echo "3/3 client"
if [ "$CLAUDE" = yes ]; then
  claude mcp add --scope user oce-math --env "OCE_MATH_TOOLSET=$TOOLSET" -- "$BIN"
else
  echo "add this to the configuration of your MCP client, then restart it:"
  cat <<JSON
{
  "mcpServers": {
    "oce-math": {
      "command": "$BIN",
      "env": {"OCE_MATH_TOOLSET": "$TOOLSET"}
    }
  }
}
JSON
fi
