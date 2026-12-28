"""Compare the saved outputs of repeated runs. The rules are in the rules."""
import re

NUMBER = re.compile(r"(?<![\w.])[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?(?![\w])")
ADDRESS = re.compile(r"0x[0-9a-fA-F]+")
WRAPPER = re.compile(r"\bnp\.(?:float|int|uint)\d+\(([^()]*)\)")
WRAPPED_BOOL = re.compile(r"\bnp\.(True|False)_")
SMALL = 1e-6


def read(run):
    """{(cell, position): number} and {cell: the text around the numbers}."""
    numbers, form = {}, {}
    for cell in run["cells"]:
        text = ADDRESS.sub("ADDR", "\n".join(cell["text"]))
        text = WRAPPED_BOOL.sub(r"\1", WRAPPER.sub(r"\1", text))
        for i, found in enumerate(NUMBER.finditer(text)):
            numbers[cell["cell"], i] = float(found.group())
        form[cell["cell"]] = " ".join(NUMBER.sub("#", text).split())
    return numbers, form


def median(values):
    values = sorted(values)
    half = len(values) // 2
    return values[half] if len(values) % 2 else (values[half - 1] + values[half]) / 2


def compare(old_runs, new_runs):
    """Which numbers left the range of the old runs, and which cells have a different form."""
    old, new = [read(r) for r in old_runs], [read(r) for r in new_runs]
    forms = {c: {f[1].get(c) for f in old} for c in old[0][1]}
    unsteady = {c for c, seen in forms.items() if len(seen) > 1}
    changed_form = {c for c in forms if c not in unsteady and {f[1].get(c) for f in new} != forms[c]}
    moved, compared, noisy = [], 0, 0
    for key in old[0][0]:
        if key[0] in unsteady or key[0] in changed_form:
            continue
        before, after = [r[0][key] for r in old], [r[0][key] for r in new]
        compared += 1
        noisy += min(before) != max(before)
        middle, was = median(after), median(before)
        if any(x != x for x in before + after) or min(before) <= middle <= max(before):
            continue
        size = abs(middle - was) / max(abs(was), abs(middle))
        moved.append({"cell": key[0], "position": key[1], "old": before, "new": after, "relative": size, "last_digits": size < SMALL})
    return {"compared": compared, "varies_in_old_version": noisy, "moved": moved, "changed_form": sorted(changed_form), "unsteady_form": sorted(unsteady)}


if __name__ == "__main__":
    run = lambda *t: {"cells": [{"cell": 0, "text": list(t)}]}
    same = compare([run("a 1.0 b 2")] * 5, [run("a 1.0 b 2")] * 3)
    assert same["compared"] == 2 and not same["moved"] and not same["changed_form"]
    noise = compare([run(f"x {v}") for v in (1, 2, 3, 4, 5)], [run(f"x {v}") for v in (2, 4, 4)])
    assert noise["varies_in_old_version"] == 1 and not noise["moved"]
    shift = compare([run("x 1.0")] * 5, [run("x 1.1")] * 3)
    assert len(shift["moved"]) == 1 and not shift["moved"][0]["last_digits"]
    tiny = compare([run("x 1.00000000")] * 5, [run("x 1.00000001")] * 3)
    assert tiny["moved"][0]["last_digits"]
    look = compare([run("3.0 True")] * 5, [run("np.float64(3.0) np.True_")] * 3)
    assert not look["changed_form"] and not look["moved"] and look["compared"] == 1
    form = compare([run("3.0")] * 5, [run("[3.0, 4.0]")] * 3)
    assert form["changed_form"] == [0] and not form["moved"]
    assert read(run("<obj at 0x7f12ab> p1 v2.0"))[0] == {}
    print("controls pass")
