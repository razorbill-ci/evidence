"""Mean concentration from a month of sensor readings."""
import json, platform, sys
import numpy as np

CALIBRATION = 1.02

readings = np.fromfile(sys.argv[1], dtype="<f4")
seed = int(sys.argv[2])
keep = np.random.default_rng(seed).random(len(readings)) >= 0.10
used = readings[keep]

total = 0.0
for reading in used:
    total += reading * CALIBRATION
loop_mean = total / len(used)

print(json.dumps({
    "numpy": np.__version__, "python": platform.python_version(), "seed": seed,
    "loop_mean": float(loop_mean),
    "check_mean": float(np.mean(used.astype(np.float64)) * CALIBRATION),
    "readings": int(len(used)),
}))
