#!/usr/bin/env bash
# Optional, opt-in post-commit hook that refreshes .code-atlas/ after each commit.
# Nothing is installed unless you pass --yes. Without it the script only prints
# exactly what it would add. Existing hook content is always preserved; one marked
# block is added (idempotent) and --uninstall removes only that block.
# Works with worktrees, submodules and core.hooksPath.
# Usage: install_hooks.sh [--yes | --uninstall | --help]
set -euo pipefail

BEGIN="# >>> code-atlas >>>"
END="# <<< code-atlas <<<"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  cat <<'EOF'
Usage: install_hooks.sh [--yes | --uninstall | --help]

  (no flag)    Preview only: print the hook path and the exact block, change nothing.
  --yes        Consent: add the marked block to the repository's post-commit hook.
  --uninstall  Remove only the code-atlas block; other hook content is kept.

The block runs a local, offline scan in the background after each commit. It never
blocks or fails a commit and makes no network calls.
EOF
}

MODE="preview"
case "${1:-}" in
  "") ;;
  --yes|-y) MODE="install" ;;
  --uninstall) MODE="uninstall" ;;
  -h|--help) usage; exit 0 ;;
  *) usage >&2; exit 2 ;;
esac

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "code-atlas: run this inside a Git working tree." >&2
  exit 1
fi

HOOKS_DIR="$(git rev-parse --git-path hooks)"
HOOK="$HOOKS_DIR/post-commit"

remove_block() {
  [ -f "$HOOK" ] || return 0
  local tmp
  tmp="$(mktemp)"
  awk -v b="$BEGIN" -v e="$END" '$0==b{skip=1;next} $0==e{skip=0;next} !skip' "$HOOK" > "$tmp"
  cat "$tmp" > "$HOOK"
  rm -f "$tmp"
}

block() {
  local py_q js_q
  py_q="$(printf '%q' "$SCRIPT_DIR/atlas.py")"
  js_q="$(printf '%q' "$SCRIPT_DIR/atlas.mjs")"
  echo "$BEGIN"
  echo "# Refresh the code map in the background; never blocks or fails the commit."
  echo "if command -v python3 >/dev/null 2>&1 && [ -f $py_q ]; then"
  echo "  (python3 $py_q scan --root \"\$(git rev-parse --show-toplevel)\" --quiet >/dev/null 2>&1 &)"
  echo "elif command -v node >/dev/null 2>&1 && [ -f $js_q ]; then"
  echo "  (node $js_q scan --root \"\$(git rev-parse --show-toplevel)\" --quiet >/dev/null 2>&1 &)"
  echo "fi"
  echo "$END"
}

case "$MODE" in
  uninstall)
    remove_block
    echo "code-atlas: hook block removed from $HOOK (other hook content kept)"
    ;;
  preview)
    echo "code-atlas: preview only, nothing was changed."
    echo "code-atlas: with --yes this block would be added to $HOOK:"
    echo
    block
    echo
    echo "code-atlas: re-run with --yes to install; remove later with --uninstall."
    ;;
  install)
    mkdir -p "$HOOKS_DIR"
    remove_block
    if [ ! -s "$HOOK" ]; then
      printf '#!/usr/bin/env bash\n' > "$HOOK"
    fi
    block >> "$HOOK"
    chmod +x "$HOOK"
    echo "code-atlas: added this block to $HOOK (existing hook content kept):"
    echo
    block
    echo
    echo "code-atlas: remove it with: bash $(printf '%q' "$SCRIPT_DIR/install_hooks.sh") --uninstall"
    ;;
esac
