# Which assumptions change the MLB result?

[Full investigation](../README.md) · [MLB study](baseball.md) · [Selection rules](README.md) · [Design history](design.md) · [All games](../cases/README.md)

The number of alerts depends heavily on quote age and the backup requirement. With a backup, MLB yields 1, 12, 20 and 43 alerts as the age limit moves from five seconds to 15 minutes. A narrower finding held across three separate searches. At five seconds, no pair had both later reports and current boards at the original limits. That zero says little about whether the prices stayed on offer, because only 2 of the 24 selected prices received any later message within five seconds.

## Three searches with different clocks

| Search | Alerts | Held | Uninterrupted | Current | Refreshed |
| --- | ---: | ---: | ---: | ---: | ---: |
| First qualifying pair at two books | 102 | 96 | 94 | 89 | 0 |
| First pair with a break-even backup | 12 | 12 | 11 | 12 | 0 |
| Require backup and age from the last price change | 6 | 6 | 6 | 5 | 0 |

**Held** tests the last two recorded prices. **Uninterrupted** checks for a worse or invalid update at any time. **Current** requires both boards to pass the age and price checks at five seconds. **Refreshed** requires current boards at the original limits plus new reports on both selected sides. [Definitions](README.md#how-to-read-the-replay) · [Every five-second result](../evidence/five_seconds.csv)

Seven of the 12 main alerts arrived later than the corresponding two-book alerts. For [Los Angeles at Chicago](../cases/dodgers-cubs.md) the gap was 26.448 seconds. There was no requirement that the original prices themselves triggered the alert. In the two-book search, 101 covers could be priced at five seconds, leaving a first stake of $43.16 exposed.

## Does a repeated price make it new?

The main clock resets whenever the same selection receives another valid report, even at identical odds. The third search starts the age clock at the beginning of the current uninterrupted run of identical odds. A repeat can signal that a price is still offered. It can also reflect how the archive records prices. The feed alone cannot tell which.

Of the 72 prices needed at the 12 alerts, **17** had stayed at the same value for more than a minute. That affected eight alerts. Ten were on backup boards, four were the opposite sides of the original boards and three were selected prices. Fourteen came from bet365. The [Seattle backup](../cases/reds-mariners.md) had a report age of 17.745 seconds and an unchanged run of 1,414.815 seconds.

Rescanning from the last change produced six alerts. Four occurred at their original time. [All six streams per alert](../evidence/at_alert.csv)

## How old is too old?

Every row below searches the archive again. The sample, event time and selected books can change.

| Maximum age of each required price | Two books | With backup |
| --- | ---: | ---: |
| 5 seconds | 28 | 1 |
| 60 seconds | 102 | 12 |
| 120 seconds | 121 | 20 |
| 900 seconds | 152 | 43 |

A 15-minute cutoff allows quotes that a five-second rule has long discarded. The number of opportunities therefore depends on an assumption about how long silent prices remain usable. The same pattern holds in the [three-league replay](../investigation/timing.md#what-changed-with-the-clock), where the backup rule gives 1, 21, 35 and 74 alerts across MLB, college football and the NFL at the same four limits. The MLB counts above are part of those totals. [Entry ledger](../evidence/entries.csv)

## Does one provider drive the count?

Removing a book also removes its messages as possible alert times. Each search starts over. All resulting game IDs appeared in the original 12, though the alert and selected prices can change.

| Book omitted | Alerts remaining |
| --- | ---: |
| BetRivers | 5 |
| bet365 | 6 |
| FanDuel | 7 |
| DraftKings | 8 |
| BetMGM | 9 |
| Caesars | 10 |
| Fanatics | 11 |

BetRivers supplied six first prices and one second price. All 236,968 of its priced records showed zero size. The remaining 17 selected prices had missing size. Across all seven books, **none of the 14,000,343 priced records showed a positive size**. The meaning of zero is unknown. An amount shown in a simulation cannot establish how much anyone could stake. [Counts by book](../evidence/books.csv)

## What changes if records are matched differently?

| Fixture screen | IDs | Alerts | Held at 5 s | Uninterrupted | Refreshed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main sample | 427 | 12 | 12 | 11 | 0 |
| Exclude repeated date and team pairs | 405 | 9 | 9 | 8 | 0 |
| Also require one final MLB fixture and exact scheduled time | 389 | 9 | 9 | 8 | 0 |

Three alerts fall on doubleheader dates. The identity comparison uses the completed schedule and therefore requires hindsight. The original sample also uses hindsight by excluding IDs with a start revision. Allowing those IDs and using each earliest listed start yielded 16 alerts. [Fixture results](../evidence/identity.csv) · [Start revisions](../evidence/earliest.csv) · [Schedule source](../evidence/README.md#schedule-sensitivity)

Separately, **1,848,143** messages shared a selection key and timestamp with another row. The main replay invalidates the affected price until another usable record. Accepting identical simultaneous prices while still rejecting conflicts and withdrawals kept the same 12 alert times and added four IDs. [Alternative treatment](../evidence/combined.csv)

## Is five seconds unusually quiet?

The selected prices reported slowly. Only **2 of 24** received any later message within five seconds. Of the 22 that received one within five minutes, the median wait was **60.07 seconds**. The other 2 had no message in five minutes. At that pace two fresh reports within five seconds would be uncommon whether or not the prices stayed on offer. The five-second zero therefore cannot show that a price was live or withdrawn. [MLB reporting cadence](cadence.md)

A useful comparison would hold the game, books, sides, line and recent reporting pattern fixed. Only **two of 12** alerts had a suitable earlier comparison in the prior two hours. Neither those alerts nor their comparisons had a usable later report on each side in five seconds. Two matched cases are too few to estimate how often both sides should have reported, or to attribute the silence to the alert. A [broader comparison](cadence.md) found no pair with two new reports in 75 earlier windows across six games. Two games supplied 62 of those windows. [Matching rule](design.md#additional-diagnostics-chosen-for-the-standalone-study) · [Matches including failures](../evidence/matches.csv)

Over five minutes the first later batch was worse for 12 sides, unchanged for six, better for three, ambiguous for one and absent for two. Ten games had at least one initially worse report. Selecting unusually favorable prices can itself precede reversals. [First later reports](../evidence/next.csv)

## Can the cost assumption erase the margin?

This comparison **fixes the original selections, ordering and times**. The reserve is charged per dollar of gross payout. A different entry policy could select other alerts.

| Assumed reserve | Original pairs clearing costs | Backups breaking even or better | 5 s margin, 12 priced | 60 s margin, 11 priced |
| --- | ---: | ---: | ---: | ---: |
| Half a cent | 12 | 12 | +$15.28 | +$7.36 |
| One cent | 10 | 3 | +$9.17 | +$1.76 |

At 60 seconds both rows leave [$51.94 exposed in Atlanta](../cases/padres-braves.md). The subtotals exclude that unresolved position. At five seconds, separately excluding the best game or the best UTC alert day reduced the half-cent subtotal to +$12.87 or +$10.95. These are conditional sums across hypothetical purchases. [Influence](../evidence/influence.csv) · [Amounts at each delay](../evidence/checkpoints.csv)

[Back to the MLB study](baseball.md) · [Reproduce the comparisons](replication.md)
