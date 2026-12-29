# What spatial transcriptomics can and cannot resolve between tissue sections

This repository contains the screening decisions, method annotations, source data and analysis code for our review of 130 approaches to spatial transcriptomics alignment and three-dimensional tissue reconstruction. The review evaluates published evidence and publicly available source code. We did not rerun the alignment or reconstruction methods.

## Finding the data

| File | Contents |
| --- | --- |
| [Supplementary Tables](Supplementary_Tables.xlsx) | A guide and 13 tables. Table 2 records the screening of 845 reports. Table 3 describes the 130 approaches. Table 13 links source identifiers to the bibliography. |
| [Source Data](Source_Data.xlsx) | Plot values for Figures 1, 2 and 4–7 |
| [Method coding](data/selection_20261207/unified_coding_130.csv) | One row per approach. Match `Method_ID` to `Method ID` in the evidence table. |
| [Evidence](data/selection_20261207/evidence_en.csv) | Evidence behind the method annotations |
| [Statistical summaries](data/stats_summary_130.json) | Counts, confidence intervals and comparisons reported in the review |

The two input tables use the identifiers in Supplementary Table 13. Match `Ref_No` in the coding table and `Source_ID` in the evidence table to these identifiers.

## Reproducing the summaries

Use Python 3.10 or later with the packages in [requirements.txt](requirements.txt). From the repository root, run

```sh
python scripts/reproduce_stats.py
```

The script writes `data/stats_summary_130.json`. It checks that the two tables cover the same 130 methods and that the two cohorts contain 98 and 32 approaches.

The figure scripts are in [scripts](scripts). Rendering all figures with `python scripts/build_all_figures_130.py` also requires Chromium or Google Chrome, `rsvg-convert`, and Arial or Liberation Sans. Set `CHROME` to the browser executable path if needed.

The code is available under the MIT License. The review data are available under CC BY 4.0. See [LICENSE](LICENSE) for the terms.
