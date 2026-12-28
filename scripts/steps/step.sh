#!/bin/bash
# Inside the container, with network. One environment. $1 name, $2 last day of the packages ("newest" for none), $3 packages; "." is the repository's own
set -u
cd /work/repo || exit 1
env=/work/env-$1
uv venv -q --clear --python 3.9 "$env"
limit=(); [ "$2" = newest ] || limit=(--exclude-newer "$2T00:00:00Z")
uv pip install -q --python "$env" "${limit[@]}" $3 numpy ipykernel 2>&1 | tail -25
[ "${PIPESTATUS[0]}" = 0 ] || { echo "FAILED install"; exit 1; }
uv pip freeze -q --python "$env" | sort > "/work/$1.txt"; cat "/work/$1.txt"
