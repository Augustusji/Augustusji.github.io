# Evaluating table tennis rankings against prize money

**An independent study by Jiakang Ji, December 2026**  
Codex assisted with data preparation, analysis, visualization and reporting. This project has not undergone peer review.

## Which ranking follows prize earnings more closely?

For 33 men and 29 women who appeared on all three lists, WTT points tracked the order of prize earnings more closely than TTS points. One way to see the difference is to look at the top ten. In the men’s sample, WTT identified all ten highest earners and TTS identified nine. In the women’s sample, the corresponding counts were nine and eight.

Prize money offers one external benchmark. Tournament access, the events athletes enter and the size of each prize pool can all affect earnings. These comparisons cannot establish who plays better or whether ranking points cause earnings to change.

## Building a comparable sample

The starting material consisted of 19 screenshots. The two point systems each supplied a top 50 for men and a top 50 for women. The prize list combined both groups and stopped at position 113. Requiring all three records left 62 athletes. The other 51 entries in the prize excerpt fell outside the comparison. Athletes absent from that excerpt were never assigned zero earnings.

The study used one matched record per athlete. Within each sex, the analysis sorted dollars and each set of points from highest to lowest. Equal scores shared the average of their positions. Recomputing the ranks on the same set of athletes gives every list the same starting line. The [early fit](supplement/early-rank-fit.png) shows why this matters. It kept gaps left by excluded players in the two world rankings.

Figures 1 and 2 show the raw and log prize amounts. Figure 13 shows how the point distributions differ after standardization.

## Comparing the orders

Spearman’s correlation measures whether two lists put people in a similar order. A value of 1 means perfect agreement. Kendall’s tau-b assesses whether pairs of athletes appear in the same order and accounts for ties. Both measures favor WTT in the observed sample.

| Group | Athletes | Spearman WTT | Spearman TTS | Kendall WTT | Kendall TTS |
|---|---:|---:|---:|---:|---:|
| Men | 33 | 0.919 | 0.774 | 0.779 | 0.611 |
| Women | 29 | 0.944 | 0.805 | 0.813 | 0.635 |

See Figure 3 and the [correlation table](tables/correlations.xlsx). The paired differences below address how confidently the systems can be distinguished.

## Testing prediction on held-out athletes

A separate straight-line model used each system’s points to estimate the natural logarithm of one plus prize dollars. The log transformation reduces the influence of the highest prizes. For each group, both models used the same five folds. Every athlete was held out once per repeat, and the process ran ten times.

| Group | Mean RMSE with WTT | Mean RMSE with TTS |
|---|---:|---:|
| Men | 0.202 | 0.411 |
| Women | 0.339 | 0.443 |

Lower root mean squared error means smaller prediction errors on this log scale. These numbers describe held-out athletes in the same snapshot. They say little about earnings in a future season. Figure 4 shows the fitted lines. The [validation table](tables/cross-validation.xlsx) reports the held-out results.

## The top of the list and individual differences

At a cutoff of 20, WTT captured 19 of the highest earners in each group. TTS captured 17 men and 16 women. Both systems reached complete overlap at 50 and 100 because either cutoff includes everyone in the group. Figure 5 uses positions 1, 2, 3 and 4 for cutoffs 10, 20, 50 and 100.

Figures 6–9 show that median earnings decline across points groups and that a small number of athletes account for much of the money. The ten highest earners received 56.9% of the matched men’s total and 64.3% of the matched women’s total.

The rankings sometimes placed the same athlete more than 16 places apart. Comparing each placement with the athlete’s prize rank gives a more personal measure of agreement. **WTT was closer for 38 athletes, TTS for 17, and the absolute gaps were equal for 7.** Figures 10 and 11 show those differences. The [rank gap table](tables/rank-deviation.xlsx) separates the counts by group.

## How much uncertainty remains?

The analysis resampled athletes with replacement 10,000 times per group, keeping each athlete’s two scores and prize amount together. Each draw produced a difference in correlation, calculated as TTS minus WTT. A negative difference favors WTT.

| Measure | Men, paired 95% interval | Women, paired 95% interval |
|---|---:|---:|
| Spearman | [−0.338, −0.004] | [−0.330, −0.026] |
| Kendall | [−0.362, 0.014] | [−0.331, −0.041] |

Both Spearman intervals lie below zero, with the men’s upper endpoint close to zero. The men’s Kendall interval includes zero, so that comparison remains inconclusive.

![Corrected Figure 12. Only the men’s Kendall interval crosses zero.](evidence/12-bootstrap-corrected.svg)

**Correction to Figure 12.** The [original Chinese figure](figures/12_bootstrap_intervals.png) reverses the six row labels and rounds the horizontal scale to whole numbers. The English figure above uses the [bootstrap table](tables/bootstrap.xlsx) in its recorded order. Its fourth interval is men’s Kendall.

Removing the highest one, three or five earners from the combined sample before separating the groups left the Spearman ordering unchanged. After excluding five, correlations were 0.902 versus 0.748 for men and 0.923 versus 0.733 for women, WTT first.

## What the comparison can and cannot establish

The sample favors athletes who appear near the top of both rankings and earn enough to appear in the prize excerpt. Its size and selection limit generalization. The WTT men’s screenshot identifies the week of 14 December 2026. A common period was assumed in the project, but the exact prize window and the TTS publication date remain unverified. The records do not establish whether tournament categories, bonuses or other payments were included.

The result is a comparison of agreement with one benchmark in a particular group. Assessing playing strength would require a different outcome, such as independently observed future match results.

[Figure notes and reading guide](figures.md) · [Methods and provenance](facts.md) · [Data dictionary](data-dictionary.md) · [Reproduction guide](README.md)
