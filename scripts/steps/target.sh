#!/bin/bash
# Inside the container, with network. $1 repository, $2 commit, $3 folders to fetch, $4 day of the packages, $5 packages, then pairs: name and extra pins
set -u
mkdir -p /work/repo && cd /work/repo && git init -q . && git remote add origin "https://github.com/$1" || exit 1
git sparse-checkout set --no-cone $3
git fetch -q --depth 1 --filter=blob:none origin "$2" && git checkout -q FETCH_HEAD || { echo "FAILED fetch"; exit 1; }
du -sh --exclude=.git . ; day=$4; packages=$5; shift 5
while [ $# -gt 1 ]; do
  env=/work/env-$1; uv venv -q --clear --python 3.9 "$env"
  limit=(--exclude-newer "${day}T00:00:00Z"); case "$2" in newest) limit=(); pins=scipy;; year:*) limit=(--exclude-newer "${2#year:}T00:00:00Z"); pins=scipy;; *) pins=$2;; esac
  # The new SciPy is younger than that day, so only SciPy may be newer
  [ "$pins" != scipy ] && limit+=(--exclude-newer-package "scipy=2022-12-31T00:00:00Z")
  uv pip install -q --python "$env" "${limit[@]}" $packages $pins numpy ipykernel 2>&1 | tail -15; [ "${PIPESTATUS[0]}" = 0 ] || echo "FAILED install $1"
  uv pip freeze -q --python "$env" | sort > /work/$1.txt; shift 2
done
