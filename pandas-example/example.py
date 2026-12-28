import pandas as pd, sys
s = pd.Series(pd.Categorical(["A", "A", "B"], categories=["A", "B", "C"]))
n = s.groupby(s).size()
print(sys.version.split()[0], pd.__version__, dict(n), "groups", len(n), "mean per group", float(n.mean()))
