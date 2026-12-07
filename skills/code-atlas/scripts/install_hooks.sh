#!/usr/bin/env bash
# Install (or remove) a post-commit hook that refreshes .code-atlas/ after each commit.
# Safe: never overwrites an existing hook; appends one marked block, idempotent.
# Works with worktrees, submodules and core.hooksPath. Usage: install_hooks.sh [--uninstall]
set -euo pipefail

BEGIN="# >>> code-atlas >>>"
END="# <<< code-atlas <<<"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "code-atlas: run this inside a Git working tree." >&2
  exit 1
fi

HOOKS_DIR="$(git rev-parse --git-path hooks)"
mkdir -p "$HOOKS_DIR"
HOOK="$HOOKS_DIR/post-commit"

remove_block() {
  [ -f "$HOOK" ] || return 0
  local tmp
  tmp="$(mktemp)"
  awk -v b="$BEGIN" -v e="$END" '$0==b{skip=1;next} $0==e{skip=0;next} !skip' "$HOOK" > "$tmp"
  cat "$tmp" > "$HOOK"
  rm -f "$tmp"
}

if [ "${1:-}" = "--uninstall" ]; then
  remove_block
  echo "code-atlas: hook block removed from $HOOK"
  exit 0
fi

remove_block
if [ ! -s "$HOOK" ]; then
  printf '#!/usr/bin/env bash\n' > "$HOOK"
fi

PY_Q="$(printf '%q' "$SCRIPT_DIR/atlas.py")"
JS_Q="$(printf '%q' "$SCRIPT_DIR/atlas.mjs")"
{
  echo "$BEGIN"
  echo "# Refresh the code map in the background; never blocks or fails the commit."
  echo "if command -v python3 >/dev/null 2>&1 && [ -f $PY_Q ]; then"
  echo "  (python3 $PY_Q scan --root \"\$(git rev-parse --show-toplevel)\" --quiet >/dev/null 2>&1 &)"
  echo "elif command -v node >/dev/null 2>&1 && [ -f $JS_Q ]; then"
  echo "  (node $JS_Q scan --root \"\$(git rev-parse --show-toplevel)\" --quiet >/dev/null 2>&1 &)"
  echo "fi"
  echo "$END"
} >> "$HOOK"
chmod +x "$HOOK"
echo "code-atlas: post-commit hook installed at $HOOK (existing hook content kept)"
