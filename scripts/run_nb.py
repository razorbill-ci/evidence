"""Runs inside the container: execute one notebook and save the text of its outputs. Nothing is compared here."""
import json, os, sys
import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError, CellTimeoutError, DeadKernelError

src, out, timeout = sys.argv[1], sys.argv[2], int(sys.argv[3])
nb = nbformat.read(src, as_version=4)
for cell in nb.cells:
    if cell.cell_type == "code":
        cell.outputs, cell.execution_count = [], None
name = (nb.metadata.get("kernelspec") or {}).get("name")
nb.metadata["kernelspec"] = {"name": "pilot", "display_name": "pilot", "language": "python"}
status, error = "finished", None
try:
    NotebookClient(nb, timeout=timeout, kernel_name="pilot", resources={"metadata": {"path": os.path.dirname(src)}}).execute()
except CellTimeoutError as e:
    status, error = "timeout", str(e)[:1500]
except CellExecutionError as e:
    status, error = "error", f"{e.ename}: {e.evalue}"[:1500]
except DeadKernelError as e:
    status, error = "dead kernel", str(e)[:1500]
cells = []
for i, cell in enumerate(nb.cells):
    if cell.cell_type != "code":
        continue
    texts, err = [], []
    for o in cell.get("outputs", []):
        if o.output_type == "stream" and o.name == "stdout":
            texts.append(o.text)
        elif o.output_type == "stream":
            err.append(o.text)
        elif o.output_type in ("execute_result", "display_data"):
            t = o.data.get("text/plain")
            if t:
                texts.append(t)
    cells.append({"cell": i, "text": texts, "err": err})
json.dump({"status": status, "error": error, "kernel_in_file": name, "cells": cells}, open(out, "w"))
print(status, error or "")
