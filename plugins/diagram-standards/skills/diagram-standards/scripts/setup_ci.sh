#!/usr/bin/env bash
# usage: setup_ci.sh [repo-root] [--force]
set -euo pipefail
root="${1:-.}"
force="${2:-}"
if [ -n "$force" ] && [ "$force" != "--force" ]; then
  echo "Usage: setup_ci.sh [repo-root] [--force]" >&2
  exit 2
fi
here="$(cd "$(dirname "$0")/.." && pwd)"
target="$root/.github/workflows/export-diagrams.yml"
if [ -f "$target" ] && ! cmp -s "$here/ci/export-diagrams.yml" "$target" && [ "$force" != "--force" ]; then
  echo "Existing export workflow differs. Review it before rerunning with --force." >&2
  exit 2
fi
mkdir -p "$root/.github/workflows" "$root/.diagram-standards" "$root/diagrams/src" "$root/images/diagrams"
cp "$here/ci/export-diagrams.yml" "$target"
cp "$here/scripts/validate_diagram.py" "$here/scripts/render_diagrams.py" "$root/.diagram-standards/"
echo "$target"
