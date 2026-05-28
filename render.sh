#!/usr/bin/env bash
# Thin wrapper around render.py for users who prefer ./render.sh
#
# Usage:
#   ./render.sh prompts/praise-log-weekly.md
#   ./render.sh prompts/praise-log-weekly.md -o rendered/praise.md
#
# Requires Python 3 + PyYAML.

set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$DIR/render.py" "$@"
