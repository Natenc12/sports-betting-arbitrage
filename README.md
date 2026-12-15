# The second price

**When two sportsbooks still show a profitable pair of prices five seconds later, how often did the data feed actually report both prices again?**

In this sample, all **12** pairs still showed the original prices or better after five seconds. **11** had no recorded interruption. **None** had new qualifying reports on both sides. Of 24 selected prices, 22 had no further message at all. Silence tells us little about what a customer could buy.

The replay covers 14,307,483 pregame messages from seven sportsbooks in [SmartStake’s MLB archive](https://huggingface.co/datasets/SmartStake/mlb-mainlines). A simulated alert required two opposing prices that covered assumed costs and a break-even backup at a third book. The clock starts at the first such alert per game ID.

**[Open the interactive study](index.html)** locally in a browser after downloading this folder. The file works offline. [Methods and replication](METHODS.md) · [Case-level evidence](evidence/paths.csv) · [Study design and later checks](design.md)

![Seattle’s simulated margin dropped from $1.92 to $0.21 when a quote aged out, moved to $1.25 after new reports and recovered before the one-second snapshot.](figures/seattle.svg)

## Run it

From this folder, with Python 3.9 or newer. The short replay needs no installation, credentials or internet.

```sh
python3 replay.py
python3 replay.py --game 'm~6476d5be' --ms 86
python3 -m unittest discover -s tests
```

The quick run reconstructs **810,060 messages** for the 12 selected IDs and 10 comparison IDs, then checks the resulting alerts and seven tables. The sample deliberately includes every primary alert. It cannot estimate how often an alert occurs. The [full replay](METHODS.md#rebuild-the-full-scan) uses the 37 pinned public source files to check selection, exclusions and controls from scratch.

## What changes the answer?

- **Remove the backup requirement.** A separate scan found 102 qualifying game IDs. After five seconds 96 pairs held both prices, but none had new qualifying reports on both sides. Seven of the 12 primary alerts occurred later than the first two-book opportunity for that ID. [Compare the clocks](evidence/five_seconds.csv)
- **Repeated prices.** Measuring from the last price change instead of the last report halved the count from 12 to six.
- **Quote age.** Reducing the allowed age from 60 seconds to 5 leaves one qualifying game ID. Allowing 15 minutes raises the count to 43. Each rule rescans every eligible contract.
- **Identity.** Requiring a unique matchup and exact agreement with a separate final schedule leaves nine alerts. All nine held at five seconds. None had both sides reported again at the limits.
- **Recorded size.** Seven of the 12 pairs used BetRivers. Every priced BetRivers row showed zero size, whose meaning is unclear. Removing that book and searching again left five alerts.
- **Missing prices.** At one minute, 11 simulated covers had a combined margin of +$7.36 after an assumed cost allowance. The remaining first purchase left $51.94 exposed. A missing price is neither a refusal nor a zero-dollar outcome.

The contribution is an auditable comparison of last recorded prices, changes between snapshots and new evidence on the same selections. It is a retrospective study of a short 2026 sample. No positive size was recorded on any of the 14,000,343 priced messages. There are no customer orders, accepted stakes or realized returns in this analysis.

[SmartStake (2026), *SmartStake MLB Mainline Odds (2026)*](https://huggingface.co/datasets/SmartStake/mlb-mainlines) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Attribution and transformations](DATA.md).
