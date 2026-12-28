#!/bin/bash
# Inside the container, with network. $1 repository, $2 commit, $3 date of the commit, $4 packages ("." is the repository's own)
set -u
mkdir -p /work/repo && cd /work/repo || exit 1
git init -q . && git remote add origin "https://github.com/$1" && git fetch -q --depth 1 origin "$2" && git checkout -q FETCH_HEAD || { echo "FAILED fetch"; exit 1; }
day=$(date -u -d "$3 + 1 day" +%Y-%m-%dT%H:%M:%SZ)
install() { # environment, then what uv gets
  local env=/work/env-$1; shift
  [ -d "$env" ] || uv venv -q --python 3.9 "$env"
  uv pip install -q --python "$env" "$@" 2>&1 | tail -20
  [ "${PIPESTATUS[0]}" = 0 ]
}
for name in old numpy2 numpy1; do # $4 is a list of packages on purpose
  install $name --exclude-newer "$day" $4 numpy ipykernel || { echo "FAILED install $name"; exit 1; }
done
install numpy2 numpy==2.0.2 || echo "FAILED numpy2"
install numpy1 numpy==1.26.4 || echo "FAILED numpy1"
install all $4 numpy ipykernel || echo "FAILED all"
for name in old numpy2 numpy1 all; do
  uv pip freeze -q --python "/work/env-$name" | sort > "/work/$name.txt"
  echo "$name: $(grep -i -E '^(numpy|pandas|scipy|scikit-learn|matplotlib)=' "/work/$name.txt" | tr '\n' ' ') differs from old in $(comm -13 /work/old.txt "/work/$name.txt" | wc -l)"
done
