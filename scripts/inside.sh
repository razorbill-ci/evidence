#!/bin/bash
# Inside a fresh container: one run. $1 environment, $2 notebook's path in the repository, $3 "warm" for the run that fetches data
if [ "${3:-}" = warm ]; then export HOME=/work/home; root=/work; mkdir -p $HOME
else export HOME=/tmp/home; root=/tmp; cp -r /work/repo /tmp/repo; if [ -d /work/home ]; then cp -r /work/home /tmp/home; else mkdir /tmp/home; fi; fi
mkdir -p /tmp/jupyter/kernels/pilot
echo "{\"argv\": [\"/work/env-$1/bin/python\", \"-m\", \"ipykernel_launcher\", \"-f\", \"{connection_file}\"], \"display_name\": \"pilot\", \"language\": \"python\"}" > /tmp/jupyter/kernels/pilot/kernel.json
export JUPYTER_PATH=/tmp/jupyter PATH=/work/env-$1/bin:$PATH
timeout 900 /opt/runner/bin/python /opt/run_nb.py "$root/repo/$2" /tmp/out.json 600 >/tmp/log 2>&1
[ -f /tmp/out.json ] && cat /tmp/out.json || { python3 -c 'import json;print(json.dumps({"status":"no result","error":open("/tmp/log").read()[-1500:],"cells":[]}))'; }
