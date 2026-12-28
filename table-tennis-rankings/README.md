# WTT and TTS rankings against prize money

Independent project by Jiakang Ji, December 2026. Codex assisted with preparation, analysis and graphics. This is an exploratory portfolio study without peer review.

[Read the case](case-study.md) · [Check the methods and values](facts.md) · [Read the figure notes](figures.md) · [Look up fields](data-dictionary.md)

## Reading the materials

The **13 unaltered Chinese PNGs** in `figures/` are the final study figures. Their original resolution is 2,000 × 1,320 pixels, except Figure 10 at 2,200 × 1,450. The PNGs record 11,811 pixels per metre, the standard rounded encoding for nominal 300 dpi (299.9994 dpi). The 4,200 × 3,000 early figure in `supplement/` retains gaps in the original rankings.

**Figure 12 requires a correction.** Its six original labels run in reverse order and its fractional ticks were rounded to integers. Use [the corrected chart](evidence/12-bootstrap-corrected.svg) with [the paired differences](tables/bootstrap.xlsx). The original is preserved separately. In Figure 5 the four horizontal positions correspond to 10, 20, 50 and 100. Figures 10 and 11 include athletes’ competition names. All figures have English text alternatives and interpretation notes in [the guide](figures.md) and [the machine-readable catalog](figures.json).

The four single-sheet Excel extracts contain aggregate numbers. They omit the private rows, underlying screenshots, workbook internals and original file locations.

- [Correlations with prize money](tables/correlations.xlsx)
- [Repeated five-fold validation](tables/cross-validation.xlsx)
- [Paired bootstrap differences](tables/bootstrap.xlsx)
- [Counts and average rank gaps](tables/rank-deviation.xlsx)

## Rebuild the public summary

From the extracted directory, use a new destination. The script needs no network access or athlete data. For the tested versions use Python 3.12 and the packages in [requirements.txt](requirements.txt). Only openpyxl is needed for this first check.

```sh
python -m pip install -r requirements.txt
python code/verify.py public-check
```

The script checks aggregate group totals, weighted gaps, interval directions, sample sizes and validation settings. It calculates the observed differences and writes a fresh results JSON and English Figure 12. Compare those files with `evidence/`. The public summary cannot reconstruct the original observations.

## Recompute the statistical analysis with authorized input

[The main Python program](code/main.py) retains the numerical algorithms from the project. It requires an authorized copy of the stage-one matched workbook in the format specified in [the data dictionary](data-dictionary.md). The original lists and the matched rows have no verified redistribution license and are excluded. The study cannot be fully replicated from this package alone.

```sh
python code/main.py matched.xlsx private-run
python code/main.py matched.xlsx private-run-with-figures --font cjk-font.ttc
```

Choose an unused output directory for each run. The second command also needs a locally available font file that supports simplified Chinese. Keep the regenerated material private because some tables and charts contain athlete-level data. The portable edition exports 19 CSV tables with the original analysis field names. It omits the legacy Office formatting, report templates, and packaging routines. It corrects plot labels and fractional ticks in newly rendered charts. The original PNGs in this package remain unchanged.

The full run was tested with the held-back workbook, all 30,000 paired differences and the model, validation, overlap, group and sensitivity results. The results matched the source tables at numerical precision. A fresh rendering can differ from the archival PNGs because of corrected labels, fonts and software versions. The checksum list covers every accompanying file except itself.
