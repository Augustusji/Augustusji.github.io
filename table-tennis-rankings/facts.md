# Evidence and provenance

## What was recorded

The December 17, 2026 project used local images with that modification date. A file timestamp cannot establish a leaderboard’s publication date.

| Input | Coverage | Evidence and limits |
|---|---|---|
| WTT | Six images, ranks 1–50 in each singles group | The first men’s image reads “2026 Week #51 - December 14th”. The women’s images lack a separate date heading. WTT is the project label. |
| TTS | Six images, ranks 1–50 per group | Individual rows carry different dates. No definitive publication date appears. The women’s images repeat rank 18 at a boundary. |
| Prize list | Seven images, combined ranks 1–113 | Project owner confirmed USD and an excerpt. Exact source URL, payout rules, events, expenses, taxes and dates were not established. |
| Matched input | 62 rows, 33 men and 29 women | First-stage detail sheet. All ten retained source fields agree with the final master. The 186 retained numeric amounts and point totals were checked against the images by source rank. |
| Scope | 62 positive prizes totaling $8,744,008 | Minimum $30,275 and maximum $504,517. All 62 display names are unique. Uniform names alone cannot establish the original spelling in each source. |

The source labels reflect the project’s filing system. Public reference pages include [TTS Ranking](https://ttsranking.com/), [World Table Tennis](https://www.worldtabletennis.com/rankings) and the [ITTF rankings index](https://www.ittf.com/rankings/). No permanent, versioned links were preserved with the screenshots. These links provide context only. No grant to redistribute the underlying lists was verified. The source images, OCR text and athlete-level tables remain private.

## Results traced to the analysis tables

All paired values below use WTT first, except for signed differences, which use TTS minus WTT.

| Measure | Men | Women | Evidence |
|---|---:|---:|---|
| Spearman ρ | 0.918693 / 0.773859 | 0.944335 / 0.804926 | correlations, rows 8 and 11, 14 and 17 |
| Kendall τ-b | 0.779147 / 0.611007 | 0.812808 / 0.635468 | correlations, rows 9 and 12, 15 and 18 |
| Pearson r | 0.977023 / 0.768281 | 0.981600 / 0.908512 | correlations, rows 7 and 10, 13 and 16 |
| Mean CV RMSE | 0.201784 / 0.410530 | 0.338868 / 0.443385 | cross-validation, rows 7–10 |
| Mean CV MAE | 0.165899 / 0.301647 | 0.259829 / 0.351078 | cross-validation, rows 7–10 |
| Closer counts and equal gaps | 21 / 11 / 1 | 17 / 6 / 6 | rank-deviation, rows 7–9 |
| Top 10 intersection | 10 / 9 | 9 / 8 | top_k_analysis, Figure 5 |
| Top 20 intersection | 19 / 17 | 19 / 16 | top_k_analysis, Figure 5 |
| Spearman after dropping top five combined earners | 0.901905 / 0.747858, n = 31 | 0.922735 / 0.732650, n = 26 | sensitivity_analysis |

Ranks use within-sex descending midranks. Among the retained men, TTS had two tied pairs and WTT one. There were no tied prizes or tied women’s scores. A raw amount and its natural log transformation have the same order. Pearson and the linear models depend on the units.

| Group | Metric | Observed gap | Mean bootstrap gap | Paired 95% percentile interval | Two-sided tail area |
|---|---|---:|---:|---|---:|
| Men | Spearman | −0.14483 | −0.14625 | [−0.33792, −0.00406] | 0.0440 |
| Men | Kendall | −0.16814 | −0.16775 | [−0.36207, 0.01446] | 0.0742 |
| Women | Spearman | −0.13941 | −0.14352 | [−0.33037, −0.02572] | 0.0076 |
| Women | Kendall | −0.17734 | −0.17717 | [−0.33079, −0.04124] | 0.0098 |

Observed gap is the difference in the two original coefficients. The dots in Figure 12 are the averages of the resampled differences. The bootstrap workbook includes supplemental pooled estimates and the corrected plot follows its row order. The two-sided tail area doubles the smaller empirical fraction on either side of zero, counting equality on both sides. No multiplicity adjustment was applied. The pooled results mix sex-specific scoring scales and are secondary.

## Reproduction details

- Study groups used seeds 2027 for men, 2028 for women and 2026 for the supplemental pooled run. These seeds initialize separate NumPy generators for prediction splits and paired resampling. Row order follows the original combined prize rank.
- For each predictor fit a separate intercept and slope for ln(1 + USD) by ordinary least squares. HC3 standard errors apply to the full-sample coefficients. The descriptive LOWESS curves use a span of 0.45.
- Each of ten repetitions randomly partitions the sample into five folds. The same folds are used for both systems. The code calculates errors over the full set of out-of-fold predictions in each repetition, then averages the ten metrics. RMSE is in natural-log units.
- Each group has 10,000 independent paired resamples of athletes with replacement. Recalculate midranks in each draw. Take the 2.5th and 97.5th percentiles of the differences. The stored draws, their summaries and the cross-validation results matched a rerun of the statistical code.
- For the sensitivity check remove the top 1, 3 or 5 prize recipients in the combined sample, then split by sex. Figure 9 uses denominators within sex. Every cutoff at or above the group size includes all athletes.
- Original approximate individual intervals use Fisher z for Pearson and Spearman, and a tie-adjusted normal approximation for Kendall. Two WTT Kendall upper endpoints exceed 1. These are artifacts of the unbounded approximation. True correlations cannot exceed 1. The paired bootstrap answers the comparison question directly.
- The original analysis contains no measure of future match outcomes and does not isolate participation, opportunity or tournament prize schedules. The results support an association in the matched sample only.

## Source chain

Nineteen source images supplied the matched workbook. The final analytical script used that workbook alone, regenerated ranks and wrote 12 analytical workbooks, 13 figures and two Chinese reports. The original archive matched all 29 final items and the one input workbook byte for byte. The later 13-slide presentation and the early rank-fit figure are separate. The final Word report has a 16-page review render. The original analysis, the two research reports and the rerun agree on the headline metrics. Figure-specific issues are documented in [the reading guide](figures.md).
