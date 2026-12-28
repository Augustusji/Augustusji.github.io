# Figure guide

All 13 study images and the exploratory supplement retain their original Chinese labels and bytes. Each link opens the original image. Text alternatives and reading notes follow below.

**Figure 12 has reversed labels.** Read the [corrected English chart](evidence/12-bootstrap-corrected.svg) before the original. The paired table confirms that only the men’s Kendall interval includes zero.

## 01  Ranking points and prize money

**How do points relate to earnings?**

[01_points_vs_prize.png](figures/01_points_vs_prize.png)

Each dot represents a matched athlete. The panels show TTS on the left and WTT on the right, with men above women. The curves trace local averages.

The points on the right follow a narrower upward path. The separate horizontal scales reflect different point systems, so the slopes cannot be compared directly.

**Finding**  Prize amounts range from $30,275 to $504,517. Every observed amount is positive.

**Reading note**  A negative tick on the lower panel comes from axis padding.

**Alt text**  Four plots of points against US dollars. The WTT dots cluster more closely around the rising curves for both groups.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed.

## 02  Prize money on a logarithmic scale

**How do points relate to earnings?**

[02_points_vs_log_prize.png](figures/02_points_vs_log_prize.png)

The same 62 observations appear with the vertical axis transformed to ln(1 + prize money in USD). Curves show locally weighted fits.

The transformation reduces the visual influence of the largest prizes. Athletes with similar TTS points can still have widely different earnings.

**Finding**  The broad pattern survives the change of scale. The order of athletes by earnings stays the same.

**Reading note**  The original rounds log-axis labels to integers.

**Alt text**  Four scatterplots show an upward relationship after the log transformation, with greater spread in the TTS panels.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed.

## 03  Correlations with prize money

**Which order agrees more closely with earnings?**

[03_correlations.png](figures/03_correlations.png)

The left panel shows men and the right shows women. Dots give Pearson, Spearman and Kendall coefficients. Lines show approximate 95% intervals for each coefficient.

Spearman asks whether athletes with more points generally earn more. For men the coefficients are 0.919 for WTT and 0.774 for TTS. For women they are 0.944 and 0.805.

**Finding**  WTT shows stronger rank agreement in both groups.

**Reading note**  Read the horizontal ticks as −1, −0.5, 0, 0.5, 1. The original rounds fractional ticks and crowds labels. The original normal approximation gives two Kendall upper limits above 1. Use the paired intervals in the corrected Figure 12 for differences.

**Alt text**  WTT has higher correlations than TTS for all three measures in both groups. See the paired comparison in Figure 12.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed.

## 04  Linear and local fits to log prize money

**How well do points predict earnings within this sample?**

[04_regression_lowess.png](figures/04_regression_lowess.png)

Straight lines show ordinary least squares fits. Green curves allow the local trend to bend. Each group and point system has its own model.

A closer fit to these dots is only the first check. The study also held athletes out of each fit and measured the errors on their log prize amounts.

**Finding**  Mean cross-validated RMSE for WTT versus TTS is 0.202 versus 0.411 for men and 0.339 versus 0.443 for women.

**Reading note**  The chart shows in-sample fits. The validation workbook supplies the held-out errors. Log ticks are rounded.

**Alt text**  Four panels compare straight and smooth fits. The WTT observations cluster more closely around the fitted lines.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed.

## 05  Overlap with the top prize earners

**Do the same athletes appear near the top?**

[05_top_k_overlap.png](figures/05_top_k_overlap.png)

From left to right the four positions represent the top 10, 20, 50 and 100. Blue circles show TTS and orange squares WTT. Filled symbols represent men and open symbols women.

WTT identifies 10 of the 10 highest-earning men and 9 of the 10 highest-earning women in the sample. TTS identifies 9 and 8 respectively.

**Finding**  At 20 the counts are 19 versus 17 for men and 19 versus 16 for women, WTT first.

**Reading note**  The original labels positions 1 through 4. Always display the cutoff key. Overlap divides by min(K, group size), so 50 and 100 cannot distinguish the rankings.

**Alt text**  WTT overlaps more with the prize list at 10 and 20. Both lists reach complete overlap once the cutoff exceeds each group size.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed.

## 06  Median prizes by TTS points group

**How are prizes distributed across the rankings?**

[06_tts_quantiles.png](figures/06_tts_quantiles.png)

Groups run from the highest TTS points on the left to the lowest on the right. The blue line shows men and the purple line women.

For women the median falls from $362,258 in the highest group to $55,775 in the lowest. Each point summarizes only five to seven athletes.

**Finding**  The corresponding male medians at the two ends are $281,779 and $67,837.50.

**Reading note**  The lines join groups ordered by points. They do not trace changes over time.

**Alt text**  Both median prize lines decline from group one to group five. The final two men’s groups are close together.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed.

## 07  Median prizes by WTT points group

**How are prizes distributed across the rankings?**

[07_wtt_quantiles.png](figures/07_wtt_quantiles.png)

Each group contains athletes from roughly one fifth of the WTT points order within each sex. Orange shows men and purple shows women.

Median prizes decline from $290,124.75 to $64,787.50 for men and from $362,258 to $45,910.25 for women.

**Finding**  The highest WTT group has the highest median in each sample.

**Reading note**  The same group numbers can contain different athletes in Figures 6 and 7.

**Alt text**  Two lines fall across five groups of decreasing WTT points. The highest median is in the first women’s group.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed.

## 08  Median prizes across both points systems

**How are prizes distributed across the rankings?**

[08_quantile_median_compare.png](figures/08_quantile_median_compare.png)

Four lines put the TTS and WTT group medians on one scale. Group 1 holds the highest point totals within each group and system.

The highest women’s groups share the same median, yet their membership can differ. A single median cannot tell us how closely the two lists order individual athletes.

**Finding**  All four series decline from the first to the fifth group.

**Reading note**  The lines connect ordered groups, with five to seven athletes per group.

**Alt text**  Four descending lines compare median prizes. Both highest women’s groups start at $362,258.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed.

## 09  Share of prize money held by the top K

**How are prizes distributed across the rankings?**

[09_prize_concentration.png](figures/09_prize_concentration.png)

The lines show the share of each group’s prize total earned by the top K athletes selected by prize amount, TTS points or WTT points.

The ten highest earners account for 56.9% of the men’s sample total and 64.3% of the women’s. A list can capture most of that money even when it misses an athlete.

**Finding**  At K = 10, WTT captures 56.9% for men and 64.2% for women. TTS captures 55.5% and 62.1%.

**Reading note**  Each denominator covers only the matched athletes of that sex.

**Alt text**  Cumulative prize shares rise rapidly. At ten athletes the WTT share nearly matches the prize-ordered share in both panels.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed.

## 10  The largest differences between the two rankings

**Where do individual rankings differ?**

[10_ranking_difference.png](figures/10_ranking_difference.png)

Bars show the 20 largest absolute gaps between TTS and WTT ranks within the matched groups. Blue indicates men and purple women.

This comparison uses the two point rankings alone. A large gap tells us that the systems disagree. Figure 11 adds the prize benchmark.

**Finding**  The largest exact gap is 16.5 places. A tie in points can produce a half-rank.

**Reading note**  Labels round to whole places. The bars preserve the fractional values. This is a selection among tied positions at the cutoff.

**Alt text**  Horizontal bars compare 20 athletes. The two longest bars represent gaps of 16.5 and 16 places.

**Original**  Simplified Chinese. Competition names appear in the chart. No contact details, local paths or account identifiers observed.

## 11  Which ranking is closer for each athlete?

**Where do individual rankings differ?**

[11_individual_deviation.png](figures/11_individual_deviation.png)

The horizontal axis measures TTS rank minus prize rank. The vertical axis uses WTT rank minus prize rank. A positive value means a lower placement than the athlete’s prize position.

Points closer to the horizontal axis than to the vertical axis favor WTT. On either diagonal both systems miss by the same number of places. Some points overlap.

**Finding**  The split is 21, 11 and 1 for men and 17, 6 and 6 for women, in WTT, TTS and equal order.

**Reading note**  The original labels selected athletes and rounds the intermediate tick marks.

**Alt text**  Signed rank gaps for 62 athletes. WTT is closer for 38, TTS for 17, and the absolute gaps are equal for 7.

**Original**  Simplified Chinese. Competition names appear in the chart. No contact details, local paths or account identifiers observed.

## 12  Paired bootstrap differences in rank agreement

**How uncertain are the differences?**

[Read the corrected chart first](evidence/12-bootstrap-corrected.svg)

[12_bootstrap_intervals.png](figures/12_bootstrap_intervals.png)

Each difference subtracts WTT from TTS. The dots mark bootstrap means and the bars span the middle 95% of 10,000 paired draws per group.

Both Spearman intervals lie below zero. The men’s Kendall interval runs from −0.362 to 0.014, leaving its direction uncertain. For women the Kendall interval stays below zero.

**Finding**  The men’s Spearman upper limit of −0.004 is close to zero. Evidence differs by statistic.

**Reading note**  Correction required. The original reverses the row labels and rounds the horizontal ticks. From the top the bars show pooled Spearman, pooled Kendall, men’s Spearman, men’s Kendall, women’s Spearman and women’s Kendall. Use the English chart and table for interpretation.

**Alt text**  Original plot with reversed row labels. The fourth bar from the top is men’s Kendall and crosses zero. Refer to the corrected English plot.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed.

## 13  Distribution of standardized ranking points

**How do the two points scales differ?**

[13_score_distributions.png](figures/13_score_distributions.png)

Each score is measured in sample standard deviations above or below the mean for that sex and system. The histograms then combine the standardized observations.

A score of zero means the group average. Comparing the shapes this way avoids treating a point in one system as equivalent to a point in the other.

**Finding**  The most populated WTT bin contains 24 athletes, compared with 15 for TTS. The panels use different vertical scales.

**Reading note**  The peaks describe each scoring distribution. They provide no test of which ranking is more accurate.

**Alt text**  Blue TTS and orange WTT histograms show counts in half-standard-deviation bins. WTT has a taller peak below the mean.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed.

## S1  Exploratory fit using the original world ranks

**How does the ranking convention affect the result?**

[early-rank-fit.png](supplement/early-rank-fit.png)

The exploratory chart pairs prize positions within each matched group with the published list positions. The four fitted lines separate the two systems and the two groups.

When an unmatched athlete leaves the study, the early chart retains a gap in the world ranking. The final comparisons close those gaps and average tied positions.

**Finding**  Early rank-fit R² values for WTT and TTS were 0.8071 and 0.4955 for men, and 0.8067 and 0.5668 for women.

**Reading note**  Supplement only. These are exploratory fits of ranks and have a different outcome from the log-prize regressions.

**Alt text**  An early four-line rank fit with original ranking positions and separate points scales for TTS and WTT.

**Original**  Simplified Chinese. No names, private identifiers or contact information observed. Selected prize amounts appear on the upper axis.
