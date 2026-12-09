# Writer verification from isolated English and Amharic touchscreen glyphs: code

Code for the article "Session drift and cross-script persistence in writer verification from isolated English and Amharic touchscreen glyphs" (International Journal of Biometrics, manuscript IJBM-365626, revised version).

## Contents

* `Experiment_29_Handwriting_revised.ipynb`: the complete analysis. Parts A to E reproduce the original analyses, and Part F contains the analyses added during review.
* `requirements.txt`: the exact package versions used for the revised results.

## How to run

1. Install Python 3.13 and run `pip install -r requirements.txt`.
2. Copy `Handwriting_Data_English.csv` and `Handwriting_Data_Amharic.csv` from this repository into the notebook folder, renamed to `Handwriting Data English.csv` and `Handwriting Data Amharic.csv`.
3. Run all cells in order. The configuration cell sets `SMOKE_TEST = False`, `FAST_MODE = False`, five folds and B = 1,000 bootstrap replicates. Figures are written to `v9_results/` and the revision tables to `rev_*.csv`.

The complete run took about 2.5 hours on 2 CPU cores with 8 GB of RAM, and no GPU is needed. The random seed is 42 throughout.
