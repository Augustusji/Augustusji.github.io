# Data dictionary

## Published tables

Each workbook contains one visible worksheet. Headers are on row 6, starting in column B. Values are static statistical extracts, stored at source precision. The display rounds most estimates to four decimals.

| File | What each row represents | Definitions |
|---|---|---|
| correlations.xlsx | Group, system and measure | N counts athletes. Coefficient compares raw points with prize dollars. Pearson r measures a linear association, Spearman ρ compares ranks, and Kendall τ-b compares ordered pairs with a tie adjustment. The lower and upper columns contain approximate 95% limits for a single coefficient. Two unbounded Kendall upper limits exceed 1. |
| cross-validation.xlsx | Group and system | Folds counts test partitions per repeat. Repeats counts shuffles. Seed initializes the split generator. Mean RMSE and MAE are root mean squared and mean absolute errors on ln(1 + USD). Mean R² compares squared errors to variation around the group mean. |
| bootstrap.xlsx | Group and paired rank measure | Mean gap is the mean of TTS minus WTT correlations over Draws. Bounds are empirical 2.5% and 97.5% quantiles. Tail area doubles the smaller inclusive tail fraction at zero. Seed initializes the resampling generator. |
| rank-deviation.xlsx | Group | Athletes counts matched records. Closer counts use the smaller absolute rank gap to earnings. Equal gaps includes ties in absolute error. Mean gap is the arithmetic average of the absolute gaps in places, separately for each ranking. |

Men and Women are the primary groups. Pooled coefficients combine the raw observations. Pooled rank gap counts and means combine within-sex comparisons. In the JSON file, observed_tts_minus_wtt is the difference between observed coefficients, distinct from the resampled mean.

## Private input for the analysis program

The historical workbook uses sheet `明细`. Headers occupy B5:K5. Columns L and M can contain legacy gaps, which are ignored. Rows 6–67 contain 62 athletes in ascending order of the original mixed prize rank. Use only an authorized copy. The following describes the schema without supplying player records.

| Column | Required header | Code field | Meaning |
|---|---|---|---|
| B | 性别 | gender | 男子 for men or 女子 for women |
| C | 运动员姓名 | name | Unique normalized name or stable unique ID |
| D | 奖金金额（美元） | bonus | Positive prize amount in USD, with cents retained |
| E | 奖金榜原始混合名次 | original_bonus_rank | Original position from 1 through 113 |
| F | 奖金榜筛选后混合名次 | source_mixed_rank | Position after matching, before separating groups |
| G | 奖金榜性别内补位名次 | source_gender_rank | Prize position after matching within sex |
| H | TTS积分 | tts_points | TTS points |
| I | TTS名次 | tts_source_rank | TTS position on its original top 50 |
| J | WTT积分 | wtt_points | WTT points |
| K | WTT名次 | wtt_source_rank | WTT position on its original top 50 |

The workbook already contains the three-way intersection. The program skips OCR and matching. The source display names were normalized before analysis and do not preserve every original spelling.

## Recomputed fields

| Field or output | Meaning |
|---|---|
| log_bonus | Natural logarithm of one plus prize dollars |
| prize_rank_sample, tts_rank_sample, wtt_rank_sample | Within-sex descending midrank, where 1 is highest |
| D_TTS, D_WTT | Ranking position minus prize position. A positive value means a worse position by points. |
| abs_D_TTS, abs_D_WTT | Absolute distance to prize rank |
| delta_abs_D_TTS_minus_WTT | Absolute TTS gap less absolute WTT gap. A positive value favors WTT. This sign convention differs from the correlation gap. |
| closer_to_prize | WTT, TTS or 相同 for equal gaps |
| tts_points_z, wtt_points_z | Points centered on the within-sex mean and divided by the corresponding sample standard deviation |
| Top K | Membership uses midrank ≤ min(K, N). Effective overlap divides the intersection count by min(K, N). |
| Points group | Ceiling of five times the midrank divided by the group size, from 1 (highest) to 5 (lowest) |
| Prize share | Sum of prizes in a selection divided by the matched group’s total prize money |

Private CSV stems include matched and mapping for the sample, checks, fields and ties for data quality, correlation, models and cv for the main comparisons, top_k, quantiles and concentration for grouped results, individual, counts and gaps for rank distances, score_comparison and score_description for the point scales, bootstrap and draws for uncertainty, and sensitivity for exclusions.
