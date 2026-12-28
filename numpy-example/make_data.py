"""Write the invented sensor readings once. Uses only the standard library, so no NumPy version is involved."""
import array, hashlib, math, random, sys
rng = random.Random(20261227)
n = 30 * 24 * 3600
data = array.array("f", (10 + 0.8 * math.sin(2 * math.pi * i / 86400) + rng.gauss(0, 0.5) for i in range(n)))
if sys.byteorder != "little":
    data.byteswap()
raw = data.tobytes()
open(sys.argv[1], "wb").write(raw)
print(n, "readings, sha256", hashlib.sha256(raw).hexdigest())
