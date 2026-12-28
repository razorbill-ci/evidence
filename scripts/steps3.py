"""Part 3 of the rules: small update steps. Start: python steps3.py 4 7 11 ... Two at a time; what is there is kept."""
import json, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from packages3 import PACKAGES, WARM

LIMITS = ["--cpus", "2", "--memory", "4g", "--memory-swap", "4g", "--pids-limit", "512", "--cap-drop", "ALL", "--security-opt", "no-new-privileges"]
STORE = ["-v", "pilot-store:/store", "-e", "UV_CACHE_DIR=/store", "-e", "UV_LINK_MODE=copy"]  # one package store for all, so nothing is downloaded twice
STEPS = [6, 12, 18, 24, 36, "newest"]
PAUSES, MINE = Path("pause"), "PAUSE-notebooks"
STOP = datetime(2026, 12, 28, 16, 0)
choice = {r["number"]: r for f in ("choice.json", "choice3.json") for r in json.load(open(f, encoding="utf-8")) if not r["left_out"]}
lock = threading.Lock()


class Stop(Exception):
    pass


def docker(*args, limit):
    try:
        p = subprocess.run(["docker", *args], capture_output=True, text=True, encoding="utf-8", timeout=limit)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "rm", "-f", args[args.index("--name") + 1]] if "--name" in args else ["docker", "version"], capture_output=True)
        return -1, "", "over the time limit"


def say(*words):
    line = time.strftime("%H:%M:%S ") + " ".join(map(str, words))
    with lock:
        print(line, flush=True)
        with open("steps3.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")


def turn():
    """Before each container: stop at the agreed time, and wait while another job has the computer."""
    while True:
        if datetime.now() > STOP:
            raise Stop
        others = [p for p in PAUSES.glob("PAUSE*") if p.name != MINE]
        if not others:
            (PAUSES / MINE).write_text("Notebooks are running, two at a time\n")
            return
        (PAUSES / MINE).unlink(missing_ok=True)
        time.sleep(15)


def run(vol, env, book, target):
    if target.exists():
        return json.loads(target.read_text(encoding="utf-8"))
    turn()
    t = time.time()
    code, text, err = docker("run", "--rm", "--name", f"{vol}-run", "--network", "none", *LIMITS, "-v", f"{vol}:/work:ro", "pilot3", "bash", "/opt/inside.sh", env, book, limit=1000)
    try:
        res = json.loads(text)
    except ValueError:
        res = {"status": "no result", "error": f"exit {code}: {(text + err)[-800:]}", "cells": []}
    res["seconds"] = round(time.time() - t, 1)
    target.write_text(json.dumps(res), encoding="utf-8")
    return res


def install(vol, out, name, day, packages):
    file = out / f"{name}.txt"
    if not file.exists():
        turn()
        code, text, err = docker("run", "--rm", "--name", f"{vol}-setup", *LIMITS, "-v", f"{vol}:/work", *STORE, "pilot3", "bash", "/opt/step.sh", name, day, packages, limit=1500)
        file.write_text(text + (err if code else ""), encoding="utf-8")
        if code and "FAILED" not in text:
            file.write_text(text + err + "\nFAILED install", encoding="utf-8")
    return file.read_text(encoding="utf-8")


def shown(freeze):
    return " ".join(l for l in freeze.split("\n") if l.split("==")[0] in ("numpy", "pandas", "scipy", "scikit-learn", "matplotlib"))


def one(n):
    r, vol, out = choice[n], f"pilot3-{n:02}", Path("results3") / f"{n:02}"
    out.mkdir(parents=True, exist_ok=True)
    if (out / "done.txt").exists():
        return
    book, made = r["notebook"], datetime.fromisoformat(r["date"].replace("Z", "+00:00")).replace(tzinfo=None)
    end = lambda why: ((out / "done.txt").write_text(why, encoding="utf-8"), say(n, "END:", why))
    try:
        turn()
        # A volume left by an interrupted run is thrown away, with its installed packages, and built again
        docker("volume", "rm", "-f", vol, limit=60)
        code, text, err = docker("run", "--rm", "--name", f"{vol}-setup", *LIMITS, "-v", f"{vol}:/work", "pilot3", "bash", "/opt/fetch.sh", r["repository"], r["commit"], limit=900)
        if code:
            return end("fetch failed: " + (text + err)[-300:])
        for f in out.glob("*.txt"):
            f.unlink()
        old = install(vol, out, "old", (made + timedelta(days=1)).strftime("%Y-%m-%d"), PACKAGES[n])
        if "FAILED" in old:
            return end("old version doesn't install: " + old[-400:])
        say(n, "old:", shown(old))
        if n in WARM:
            turn()
            code, text, err = docker("run", "--rm", "--name", f"{vol}-warm", *LIMITS, "-v", f"{vol}:/work", "pilot3", "bash", "/opt/inside.sh", "old", book, "warm", limit=1000)
            say(n, "warm-up", text[:80])
        for label, times in (("old", 5), ("self", 3)):
            for i in range(1, times + 1):
                res = run(vol, "old", book, out / f"{label}-{i}.json")
                if res["status"] != "finished":
                    return end(f"old version doesn't run: {res['status']} {(res['error'] or '')[:300]}")
        say(n, "old version runs,", res["seconds"], "s")
        before = old
        for step in STEPS:
            name = f"step-{step}"
            if step == "newest":
                day = "newest"
            else:
                month = made.month - 1 + step
                day = f"{made.year + month // 12}-{month % 12 + 1:02}-{min(made.day, 28):02}"
                if day > datetime.now().strftime("%Y-%m-%d"):
                    continue
            now = install(vol, out, name, day, PACKAGES[n])
            if "FAILED" in now:
                return end(f"{name} {day} doesn't install: {now[-400:]}")
            if now == before:
                say(n, name, "changes no package"); continue
            before = now
            for i in (1, 2, 3):
                res = run(vol, name, book, out / f"{name}-{i}.json")
            say(n, name, day, res["status"], (res["error"] or "")[-200:].replace("\n", " "), shown(now))
            if res["status"] != "finished":
                return end(f"breaks at {name} {day}: {(res['error'] or res['status'])[:300]}")
        end("ran with every step")
    except Stop:
        say(n, "stopped at the agreed time")
    finally:
        if (out / "done.txt").exists():
            docker("volume", "rm", "-f", vol, limit=60)


if __name__ == "__main__":
  with ThreadPoolExecutor(2) as pool:
      for f in [pool.submit(one, int(n)) for n in sys.argv[1:]]:
        try:
            f.result()
        except Exception as e:
            say("driver error", repr(e))
  (PAUSES / MINE).unlink(missing_ok=True)
  say("all done")
