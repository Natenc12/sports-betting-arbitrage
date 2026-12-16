# What the box scores caught

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

**Of 2,302 disputed player statistics, 2,291 matched the next local day.** Checking the archive’s own win labels would have missed the problem. They agreed with its own statistics.

> The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".

## Independent grading

The [MLB player archive](archive.md) contained 621,391,637 rows. Many prices refer to the same underlying fact. A hitter’s hits total, for example, can settle multiple different thresholds. Compare each game, player and statistic once. Match teams and local dates against independent records, excluding ambiguous identities and doubleheaders.

| Statistic | Independent comparisons | Disagreements |
| --- | ---: | ---: |
| Total bases | 13,768 | 926 |
| Hits | 13,767 | 777 |
| Runs batted in | 13,759 | 597 |
| Pitcher strikeouts | 1,361 | 2 |
| **Total** | **42,655** | **2,302** |

The audit covered 784 games. Disagreements affected 120. To test a possible date mismatch, compare the disputed value to the same player's statistic on nearby dates. The denominator changes because players may have a day off or lack a unique match.

![Of 2,302 disputed stats, 2,291 match the next day. Of 1,636 with a prior-day match available, only 472 agree with it.](figures/dates.svg)

Most disputes, 2,294, involved games whose local start date differed from the UTC date. In a stricter sample requiring messages before the independent start and a scheduled time less than two hours away, 1,810 of 1,821 disputes still matched the following day.

**Interpretation.** A date or game-key mismatch would explain this pattern. The provider’s internal process is unknown. The return calculations below use the independent grades. In a May–June subset of 181 entries with both sources, switching grades changed seven win/loss labels and moved the return from −7.56% to −5.94%.

**Later follow-up.** The [baseball data audit](../audit/README.md) uses a separate one-minute sample. In 441 player pairs, one archive game ID covered games on consecutive dates. Archive grades reversed the ranking of two fixed forecasts in that subset. Across all 3,306 pairs the ranking held. Those scores recompute from [included data](../audit/hits.csv). This chapter’s identity joins stay omitted. [Methods](../audit/methods.md)

[Statistics compared](ledger/grades.csv) · [All five date offsets](ledger/grade_dates.csv) · [Sources](sources.md)

## Could a lineup change predict a price move?

This was a different research direction. If the change tells us which side is more attractive, we might need only one price. It would be a directional prediction with exposure to the score.

The archive has **85,030,536 messages** around 2,456 lineup announcements. Identity and timing checks retained 2,186 posts covering 1,093 games. The recorded post can arrive after the news. The study also assumes the eventual batting order was known at the post. A late scratch could make that assumption wrong.

One test waited for two reference venues to move in the same direction. In May–June, 167 of 3,787 comparable player, post, market and line combinations moved enough within the two-minute comparison. There were 20 apparently favorable individual target offers. Only two had a fresh two-sided recheck in the next 5–30 seconds. One still cleared the 1% threshold. [Announcement windows](ledger/posting.csv)

## Use the batting order itself

Compare a hitter’s slot to the median of up to five previous starts on the same team, requiring at least three. A promotion of at least two places points to over ½ hit. A demotion of that size points to under ½. Take the earliest eligible two-sided retail update 5–30 seconds after the post. Only one entry per player and game.

| Period | Large changes | Matched moves | Average move in predicted direction | Won–lost | Simulated return |
| --- | ---: | ---: | ---: | ---: | ---: |
| March–April | 925 | 323 | +1.11 points | 111–90 | −3.45% |
| May–June | 1,476 | 403 | +1.25 points | 117–121 | −8.27% |
| July | 422 | 31 | +1.77 points | 33–38 | −13.88% |

The move compares the same venue before the post and 10–15 minutes later using probabilities adjusted for the book’s margin. Take the median change across qualifying venues for each player. Reverse the sign for demotions and weight the two directions by the number with matched prices. A single venue supplied 341 of the 403 May–June measurements and all 31 in July. A later price is only a benchmark.

Price movement and entry require different observations. Among 118 May–June entries with later benchmarks, the initial implied disadvantage was 6.44% of stake. Later prices improved the comparison by 1.88 percentage points, leaving a 4.56% disadvantage. The prediction got the direction right on average. The price was still expensive.

**Across 510 simulated entries, 297 games and 83 dates, the record was 261–249 and the return was −7.15%.** Adding one unit of cost per 100 staked gave −8.15%. Resampling whole dates 5,000 times gave a central 95% range of **−15.13% to +0.81%**. The positive end matters. The sample is too noisy to rule out a small edge.

[Price changes](ledger/movements.csv) · [Outcomes by rule](ledger/lineups.csv) · [Daily returns](ledger/lineup_dates.csv) · [Repeat the calculation](resample.py) · [Designs](protocols/market.md)

---

[Next · The C++ benchmark](compute.md) · [Back to the investigation](README.md)
