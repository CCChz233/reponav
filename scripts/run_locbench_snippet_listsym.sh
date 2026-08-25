#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHONPATH="$ROOT/src:${PYTHONPATH:-}" python -m reponav.run_locbench --setting snippet_listsym "$@"

