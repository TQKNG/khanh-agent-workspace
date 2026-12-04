#!/usr/bin/env bash
# usage: export_png.sh <in.drawio> <out.png>
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
python3 "$here/render_diagrams.py" "$@"
