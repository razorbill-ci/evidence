"""What each notebook imports and its repository asks for, by hand from needs3.py, before any ran. "." is the repository's own package.
openpyxl is there where a notebook reads or writes Excel files."""
PACKAGES = {4: "pandas matplotlib", 7: "pandas openpyxl", 8: ". pandas matplotlib", 9: ". matplotlib", 10: "pandas scipy scikit-learn",
            11: "", 12: "matplotlib pandas seaborn", 13: "matplotlib pandas seaborn", 14: "pandas openpyxl", 15: "matplotlib pandas seaborn",
            16: "matplotlib", 17: "matplotlib pandas scipy seaborn", 18: "pandas seaborn", 19: "matplotlib pandas scipy seaborn", 20: ". altair",
            21: "matplotlib pandas seaborn", 22: ". autograd graphviz IPython matplotlib nbconvert nbformat networkx openfermion pandas", 23: ".", 24: "matplotlib pandas scikit-learn", 25: "matplotlib numba ipywidgets",
            26: "matplotlib pandas seaborn", 27: "pandas openpyxl", 28: "matplotlib pandas", 29: "matplotlib", 30: "."}
WARM = {8}
