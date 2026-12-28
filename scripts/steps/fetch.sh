#!/bin/bash
# Inside the container, with network. $1 repository, $2 commit
mkdir -p /work/repo && cd /work/repo && git init -q . && git remote add origin "https://github.com/$1" && git fetch -q --depth 1 origin "$2" && git checkout -q FETCH_HEAD || { echo "FAILED fetch"; exit 1; }
