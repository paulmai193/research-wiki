#!/usr/bin/env bash
# Attach the research wiki kit to any research project.
#
# Usage:
#   bash /path/to/kit/install.sh /path/to/your/project
#
# Creates /path/to/your/project/research-wiki/ with the CLI, templates,
# schema, immutable raw/ sources, and the LLM-owned wiki/ tree.
set -euo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:-$PWD}"

mkdir -p "$TARGET"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is required" >&2
  exit 1
fi

python3 "$KIT_DIR/bin/wiki" init "$TARGET"

echo
echo "Attached research wiki to: $TARGET"
echo
echo "Next steps:"
echo "  1. Put source documents into $TARGET/research-wiki/raw/"
echo "  2. Tell your LLM agent to read $TARGET/research-wiki/.schema/RESEARCH_WIKI.md"
echo "  3. Add the adapter to your agent instructions:"
echo "     $TARGET/research-wiki/.schema/adapters/CLAUDE.md  (Claude Code)"
echo "     $TARGET/research-wiki/.schema/adapters/AGENTS.md  (Codex / others)"
echo "  4. Use the installed CLI: python3 $TARGET/research-wiki/bin/wiki --root $TARGET stats"
