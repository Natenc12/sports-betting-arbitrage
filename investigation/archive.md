# What the source files count

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

**The 127 SmartStake files contain 1,251,154,157 rows before filtering.** They span six SmartStake datasets used in different parts of the project. The files occupy 5,211,476,347 bytes in compressed Parquet form. Each has a different SHA-256 digest. The same price can still appear many times.

![Source volume by archive family. The periodic comparisons and the CPU benchmark are counted separately.](figures/scope.svg)

## The source records

| SmartStake dataset, 2026 | File dates | Files | Rows before screening | Research use |
| --- | --- | ---: | ---: | --- |
| MLB player props | Mar–Jul | 18 | 621,391,637 | [Player identity and grade audit](lineups.md) · [Repeated game IDs](../audit/README.md) |
| NFL odds ticks | Oct 4, 8, 18 | 3 | 172,918,661 | [Individual price updates](players.md) |
| College football mainlines | Aug 27–Oct 31 | 40 | 172,700,424 | [Game prices](timing.md) |
| MLB mainlines | Jun 30–Aug 7 | 37 | 149,734,016 | [Game prices and detailed cases](../docs/baseball.md) |
| MLB lineup reactions | Mar–Jul | 5 | 85,030,536 | [Windows around lineup posts](lineups.md) |
| NFL mainlines | Sep 9–Nov 1 | 24 | 49,378,883 | [Game prices](timing.md) |
| **All six** | | **127** | **1,251,154,157** | |

File dates identify partitions. They do not promise continuous coverage between endpoints. The [manifest](ledger/files.csv) has one row per file, with path, size, SHA-256 and Parquet footer count. The audit matched the original files against the recorded digests. Of these, 124 files with **1,078,235,496 rows** come from five CC BY datasets. The three NFL tick files require separate access. The repository contains aggregate findings about those days.

There are at least three kinds of overlap. Lineup windows can include prices in the player archive. The shorter NFL mainline files and the tick archive cover some of the same games. A single football row can summarize a run of repeated prices. File hashes detect identical files. They cannot deduplicate those economic observations.

## From source to decision

Follow just the three game-price datasets. **371,813,323** source rows across 101 files described **1,752** game IDs. A stable game needed one start, consistent teams and an unambiguous file and fixture mapping.

| Stage | MLB | College football | NFL | All |
| --- | ---: | ---: | ---: | ---: |
| Source IDs | 565 | 1,067 | 120 | 1,752 |
| IDs with inconsistent starts | 100 | 30 | 1 | 131 |
| Further team-name conflicts | 0 | 6 | 0 | 6 |
| Stable IDs | 465 | 1,031 | 119 | 1,615 |
| IDs with eligible message rows | 427 | 1,031 | 119 | 1,577 |
| Pregame rows in the screen | 14,307,483 | 75,671,655 | 22,428,072 | 112,407,210 |
| IDs crossing the two-book threshold | 102 | 88 | 23 | 213 |
| IDs also qualifying with a backup | 12 | 9 | 0 | **21** |

The market and venue filters remove most of the raw records. The 137 identity exclusions use information from the complete file. That makes this a clean historical comparison with a retrospective eligibility filter. It would have been impossible to know every later revision in real time.

[Fixture decisions](ledger/fixtures.csv) · [Venue counts](ledger/sizes.csv) · [Replay logic](mainlines.py) · [What happened after the 21 alerts](timing.md)

## Full-hour exchange recordings

A separate source consists of **22 full hourly files with 2,368,166,294 rows**, covering the wider exchange. Those are the rows in the source files before matching the relevant markets and contracts. The main extracts contain **72,530,789** order book snapshots and price changes. These hours are distinct from the 22 hours in the [NBA benchmark](compute.md).

| Purpose | Hours | Source rows | Selected messages |
| --- | ---: | ---: | ---: |
| Check earlier gaps in July against full books | 7 | 585,316,948 | 6,581,839 |
| Soccer on six PMXT weekend dates | 6 | 531,562,872 | 20,152,564 |
| Soccer on four AG6 weekdays | 4 | 343,989,816 | 16,501,119 |
| Soccer on five October V3 dates | 5 | 907,296,658 | 29,295,267 |
| **Totals** | **22** | **2,368,166,294** | **72,530,789** |

The first seven hours supplied baseball and World Cup records. Three UFC cases from the earlier screen had no full-book match. The 15 soccer hours also supplied **1,561,119** messages for a separate pregame sample of 227 other matches. This reuses the same source files. Adding their raw row counts again would double count them.

The [hourly inventory](ledger/recordings.csv) counts each file once, regardless of the number of contracts extracted. It gives file sizes, SHA-256 digests and both counts. Local verification compared each input hash with the saved manifest and checked the row counts in the original and resulting Parquet files. All 22 files together occupy 19,157,891,626 bytes and are part of the final study inventory below.

[Soccer and exchange results](exchanges.md) · [Sources and conditions](sources.md)

## Other measures of scale

| Separate measurement | Unit and boundary |
| --- | --- |
| [9,368,825 retail comparisons](retail.md) | One provider game, market, line and observation. A single game can generate thousands. |
| [2,067,214 game snapshots](scores.md) | A different search allowing related lines and refunds. Several markets are considered together. |
| [22,375,273 exchange price states](ledger/states.csv) | The time between changes in a reconstructed book, including 941 empty intervals. |
| [324,975,834 normalized rows](compute.md) | Workload in a single preloaded NBA benchmark pass. One batch can trigger many of the 4,931,317,180 pair checks. |
| [47 matched buyer–alert pairs](receipts.md) | Successful purchases by others. This sample has no count of failed attempts. |

These are different views of overlapping research. The main evidence about whether a strategy travels is in **games, dates and outcomes**, with the market rules and the sampling clock held in view.

## The wider project files

The final decision study had its own [file inventory](ledger/inventory.csv). It lists 1,510 inputs totaling 43,635,040,238 bytes, including recordings, prepared extracts, schedules and source documentation. There were 1,505 distinct file hashes. Its 574 CSV results occupied another 495,746,176 bytes. Some outputs repeat by design.

The local verification read the full contents and checked every digest. The repository publishes the size breakdown and selected evidence. A reader cannot independently verify the private files from that summary. The inputs include transformed data. Their bytes should stay separate from the six-archive count.

[Source access and transformations](sources.md) · [Check the manifest](archive.py) · [66 research designs](protocols/README.md)

---

[Next · NFL player markets](players.md) · [Back to the investigation](README.md)
