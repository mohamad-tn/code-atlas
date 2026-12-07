#!/usr/bin/env bash
set -euo pipefail

HOOK_PATH=".git/hooks/post-commit"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ ! -d ".git" ]; then
  echo "Error: Run this script from the root of a Git repository."
  exit 1
fi

cat << EOF > "$HOOK_PATH"
#!/usr/bin/env bash
if command -v python3 >/dev/null 2>&1; then
  python3 "$SCRIPT_DIR/scan_delta.py" --root "." --quiet || true
elif command -v node >/dev/null 2>&1; then
  node "$SCRIPT_DIR/scan_delta.mjs" --root "." --quiet || true
fi
EOF

chmod +x "$HOOK_PATH"
echo "Installed Code Atlas post-commit hook at $HOOK_PATH"
