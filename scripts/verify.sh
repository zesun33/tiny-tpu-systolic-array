#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
case "${1:---models}" in
  --models) exec python3 -B "$root/tests/model.py" ;;
  --bench)
    runner="${TUTORIALS_DIR:-$root/../hw-ml-tutorials}/scripts/lab.sh"
    if [[ ! -x "$runner" ]]; then
      echo "Set TUTORIALS_DIR to the hw-ml-tutorials checkout for the shared bench" >&2
      exit 2
    fi
    export ARRAY_DIR="$root"
    "$runner" array --bench ;;
  *) echo "Use --models or --bench" >&2; exit 2 ;;
esac
