# Evidence for the Razorbill proposal

These are the measurements behind the proposal "You updated NumPy. Did your results change?", made on 27 and 28 December 2026. They were made by hand and with the small scripts in [scripts](scripts), not with Razorbill.

**No paper is called wrong here.** A changed number can come from a package update, and random variation can also cause one. That's why we repeat the runs and check the cause. A changed number doesn't show which value is the better one, or that a conclusion fails. In the SciPy case the newer, two-sided value is the usual choice.

The notebooks belong to their authors. We link to them and copy none of them. The notebooks come from the public study by [Samuel and Mietchen](https://arxiv.org/abs/2308.07333), which lists 1,203 notebooks from biomedical papers that ran without errors.

## How we compared

- In parts 1 to 3, everything stays the same except one package: data, code, computer and all other versions. For the 25 notebooks in part 4, all packages move forward together. The versions are in [versions](versions).
- For notebooks: five runs with the old version, three more as a check, and three with each new version. The cases in parts 1 and 2 were installed again and repeated once more. The two examples in part 3 describe their own runs.
- **When a number has moved:** for the first ten notebooks and the NumPy example, if the middle value of the new runs lies outside the range of the five old runs. In parts 1 and 2 and for the 25 notebooks, only numbers count that were the same in all eight old runs, and all three new runs have to agree. A relative difference below 0.000001 counts as "last digits only".
- Only printed numbers are compared, not pictures.

## 1. SciPy 1.7: the Mann-Whitney U test

Up to SciPy 1.6, a call without `alternative` gave half the two-sided p-value. Since 1.7 it is two-sided ([release notes](https://docs.scipy.org/doc/scipy/release/1.7.0-notes.html), "Other changes"). We searched for notebooks that make such a call, so these cases don't show how common the change is.

We found 38 candidates. Three are copies of others, so they are 35 different notebooks ([list](results/scipy-candidates.csv)). We tried nine, and eight ran. The ninth stopped with an error in the old version. For 19 of the other 26, our check couldn't find every file name from the code in the repository, so data is probably missing. Seven of the eight had been saved with the older values:

| Notebook | p-values | Example, SciPy 1.6.3 | Same number, SciPy 1.7.3 |
| --- | --- | --- | --- |
| [PhyliCS_usage](https://github.com/bioinformatics-polito/PhyliCS_usage), `synth.ipynb` | 2 | 0.00294 | 0.00589 |
| [dallenogare2019](https://github.com/chitnislabnih/dallenogare2019), `all_and_external_areas_FigS2.ipynb` | 2 | 3.8e-07 | 7.6e-07 |
| [dallenogare2019](https://github.com/chitnislabnih/dallenogare2019), `Length_Histogram_Comparison_Fig6.ipynb` | 4 | 0.0093 | 0.0186 |
| [NTM_Soil](https://github.com/Strong-Lab/NTM_Soil), `Permuted_Feature_Importances_Soil_Composition_Distributions.ipynb` | 9 | 0.1088 | 0.2176 |
| [h5n1-cambodia](https://github.com/blab/h5n1-cambodia), `figure-2a,b,S3-and-SNP-stats.ipynb` | 3 | 0.1094 | 0.2187 |
| [SARSCoV2_transmission_in_domestic_cats](https://github.com/katarinabraun/SARSCoV2_transmission_in_domestic_cats), `SFS.ipynb` | 4 | 0.0522 | 0.1044 |
| [hpo_ova_eggL_screen](https://github.com/extavourlab/hpo_ova_eggL_screen), `03_ROC_curve_analysis_of_network_metrics.ipynb` | 12 | **0.0430** | **0.0860** |

**All 36 p-values doubled, as far as their printed digits show, and one crossed 0.05.** [Every value, with commit and cell](results/scipy-p-values.csv). With SciPy 1.6.3, 32 of the 36 are the saved numbers digit for digit, and four differ by less than 0.0015%.

The eighth, `ReviewCorrelation.ipynb` in [G4Conservation](https://github.com/UdeS-CoBIUS/G4Conservation), was already saved with the values of the newer SciPy, so it isn't counted.

**Shortened for the run:** from three notebooks we ran only the cells that lead to the test (soil, flu, cats), without one import or two lines that load R. For two notebooks we created an empty folder for their pictures, and for one of these we also replaced a path of the authors' own computer. That path is blacked out in our scripts.

## 2. scikit-learn 1.4: KMeans

KMeans starts from several points and keeps the best result. In 1.4 the default number of starts, `n_init`, went from 10 to one, with the usual way of choosing the points ([documentation](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html)). Versions 1.2 and 1.3 warned about it.

We looked at 31 candidates. Two are copies of others, so they are 29 different notebooks ([list](results/kmeans-candidates.csv)). Three had their data and a fixed seed, so we tried them. One needed more than our limit of ten minutes per cell, and two worked. Of the first one below we ran only the cells that lead to the result, the second ran whole. We compared 1.3.2 with 1.4.2:

| Notebook | What the notebook prints | 1.3.2 | 1.4.2 |
| --- | --- | --- | --- |
| [pinsoro-kinematics-study](https://github.com/severin-lemaignan/pinsoro-kinematics-study), `analyses_notebook.ipynb` | Clips in the same group in both versions of a film | 7 of 20 | 5 of 20 |
| [EPI_ML](https://github.com/yshen25/EPI_ML), `ML_pipeline.ipynb` | Ten most important features | with MolLogP and MinEStateIndex | with FractionCSP3 and LabuteASA instead |

- **The cause was checked in both directions,** three runs each: 1.4.2 with ten starts gives the old output, 1.3.2 with the new default gives the new one.
- [The whole ranking of features](results/kmeans-feature-ranking.csv).
- **Limits:** in the first notebook the count is the saved one, but the groups behind it differ from the saved ones already in the old version. In the second, MolLogP, which the paper names among its top features, falls from place 7 to 12. The accuracy isn't the saved one even in the old version, so we don't use it.

## 3. Two examples of our own

**NumPy 2.** [analysis.py](numpy-example/analysis.py) computes a mean from invented sensor readings that [make_data.py](numpy-example/make_data.py) writes. We wrote it around a documented change: a single float32 value combined with a Python float now stays float32, and before it became float64 ([migration guide](https://numpy.org/doc/2.0/numpy_2_0_migration_guide.html)).

| Five runs each | NumPy 1.26.4 | NumPy 2.5.5 | 1.26.4 again |
| --- | --- | --- | --- |
| Lowest to highest | 10.19991 to 10.20032 | 10.20338 to 10.20379 | the same digits as the first time |
| Median | 10.20022 | 10.20377 | 10.20022 |

The median rose by 0.0035, or 0.035%, about 8.5 times the range of the old runs. A second mean, calculated in 64 bits, didn't move. The old values agree with it to within 0.000000000001, so the old version is the more exact one here. [All values](numpy-example/results.jsonl).

**pandas 3.** [example.py](pandas-example/example.py) counts records in three categories, one of them empty. pandas 2.3.3 shows three groups, 3.0.0 shows two, so the average per category goes from 1.0 to 1.5. pandas 2.3.3 warns about the change ([output](pandas-example/results.txt), [release notes](https://pandas.pydata.org/docs/whatsnew/v3.0.0.html)).

## 4. Notebooks that weren't chosen for a change

**Ten notebooks, drawn at random.** Eight ran in the old version, six of them printed numbers, and five gave the same digits in all eight runs. The sixth, [Metropolis MCMC for coin fairness inference](https://github.com/Boussau/Notebooks), uses random numbers without a fixed seed. When we compared the old version with itself, two of its seven printed numbers "moved": a probability, and one minus the same probability. So this is one false alarm, printed twice. [Output](results/first-ten.txt).

**Chance alone can explain it.** For independent runs of one number that varies continuously, the middle of three new runs lies outside the range of five old ones in 3 of 14 cases, about 21%, although nothing has changed. [The calculation](scripts/false_alarm_rate.py) goes through all orders. With ten old and nine new runs it would be about 2%.

**25 notebooks, updated step by step.** Five are those that repeated exactly, and 20 were newly drawn. For each step, we installed the packages that were available 6, 12, 18, 24 and 36 months after the notebook's commit, and then the newest versions, all for Python 3.9. So a package only moves if it had a newer version that fits.

| | Notebooks |
| --- | --- |
| Tried | 25 |
| Ran in the old version | 22 |
| With numbers to compare | 20 |
| Of these, ran through every step | 11 |
| Of these, stopped with an error at some step | 9 |

In the steps that finished, and among the numbers that were the same in all eight old runs, we saw only tiny differences (rounding around zero, or last digits), changed labels, reordered rows, and other choices among equal values. Numbers that already varied in the old version were left out, so a change in them could have been missed. [Output for every step](results/step-by-step.txt), [list of all notebooks](results/notebooks-tried.csv).

## Licences

Texts and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Scripts: [Apache-2.0](LICENSE-CODE.txt). The scripts are the ones that we used, written for one computer and one day. To run them again, change the paths and the fixed stopping times in `drive.py` and `steps3.py`. The scripts that set up the packages are in [scripts/steps](scripts/steps). The search scripts also need the study's public tables and the notebooks themselves. `fetch_all.py` and `fetch_scipy.py` download the notebooks, and [scan2.json](scripts/scan2.json) holds what the search found. We left out the error messages of the study's own runs.

If you wrote one of these notebooks and something here is wrong or unclear, please open an issue.
