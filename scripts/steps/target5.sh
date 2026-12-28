#!/bin/bash
# Inside the container, with network. $1 repository, $2 commit, $3 folders, $4 day of the packages, $5 packages, $6 packages pinned for both
set -u
mkdir -p /work/repo && cd /work/repo && git init -q . && git remote add origin "https://github.com/$1" && git sparse-checkout set --no-cone $3 || exit 1
git fetch -q --depth 1 --filter=blob:none origin "$2" && git checkout -q FETCH_HEAD || { echo "FAILED fetch"; exit 1; }
du -sh --exclude=.git .
for v in old:1.3.2 new:1.4.2; do
  env=/work/env-${v%%:*}; uv venv -q --clear --python 3.9 "$env"; limit=(--exclude-newer "$4T00:00:00Z")
  for p in scikit-learn $6; do limit+=(--exclude-newer-package "${p%%=*}=2024-12-31T00:00:00Z"); done
  uv pip install -q --python "$env" "${limit[@]}" $5 $6 "scikit-learn==${v#*:}" numpy ipykernel 2>&1 | tail -15; [ "${PIPESTATUS[0]}" = 0 ] || echo "FAILED install $v"
  uv pip freeze -q --python "$env" | sort > /work/${v%%:*}.txt
done
diff /work/old.txt /work/new.txt; grep -E "^(numpy|pandas|scipy|joblib)=" /work/old.txt | tr '\n' ' '
