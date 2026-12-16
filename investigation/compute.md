# How much speed did the search need?

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

**The recorded price search fit comfortably on a laptop.** The harder constraint was what happened after a price was spotted. Even a perfect search cannot make two different purchases arrive together.

A single thread on a **16 GB Apple M1 Pro** processed the normalized NBA data already in memory. The 22 recording hours include 115 active games, some at the same time. One pass produced the same 35 first alerts as the research replay and agreed on the other 80 games with no alert.

| Work in one pass | Count |
| --- | ---: |
| Normalized price rows | 324,975,834 |
| Timestamp batches | 50,661,837 |
| Candidate pair checks | 4,931,317,180 |
| Time inside the loop, median of five runs | **23.772 seconds** |

A pair check asks if two contracts still meet the price, age and quantity rules. A single price change can cause many checks. A single game can produce millions of changes. This is a measurement of computational work.

## What the timing includes

The [C++17 implementation](native/benchmark.cpp) keeps current prices in memory. At a game’s start it examines every compatible pair. On subsequent updates it visits the pairs touching a changed price. When both prices change in the same millisecond it applies the entire batch before testing the pair once. This avoids creating an opportunity between two updates whose order is unknown.

Each pass saw the same rows. For each recording hour the clock timed the batch work, then the study summed that work across hours.

| Pass | Warmup | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Seconds | 22.869 | 24.419 | 23.772 | 24.759 | 21.493 | 22.783 |

Summing the repeated hours again for every game would overcount. The [hourly measurements](ledger/benchmark.csv) have one row per hour and pass. The [alert timings](ledger/completion.csv) have one row per alert and pass. Pass zero is the warmup in both.

## Can a backlog hide behind the median?

For each timestamp batch, subtract elapsed arrival time from the previous backlog, discard any negative remainder, then add measured processing time. This models one worker in order of arrival.

| Timing measure, five measured passes | Result |
| --- | ---: |
| Median completion including backlog at the 175 alert batches | 0.459 microseconds |
| Slowest of those alert batches | 4.584 microseconds |
| Highest within-hour 99th percentile across all batches | 5.375 microseconds |
| Hour runs with a delay above 5 ms somewhere | 108 of 110 |
| Longest delay anywhere | **121.23 milliseconds** |

Averages miss the pauses. The 175 alert batches are repeated measurements of 35 events. Archived arrival times have millisecond resolution. The finer units describe CPU work on this particular machine.

**Outside the timer** are obtaining the feed, parsing and normalizing messages, checking access, preparing orders, network travel, queuing, venue holds and receiving acknowledgments. The [NBA replay](basketball.md) varies the assumed extra delay. The [hockey case](scores.md#the-four-ticket-hockey-case) has a recorded hold of its own. Neither can be solved by citing a faster pair count.

## Run the logic locally

```sh
python3 -m investigation.demo
```

The [demo](demo.py) compiles the two offline C++ programs in a temporary directory and checks their behavior on synthetic data. It needs a C++17 compiler. It cannot reproduce the historical wall times or the original feed. The [audit](audit.py) recalculates the reported workload and timing summaries from the included measurement tables.

---

[Next · Research design](methods.md) · [Back to the investigation](README.md)
