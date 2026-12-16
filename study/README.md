# How to follow an MLB price through the code

[Full investigation](../README.md) · [MLB study](../docs/baseball.md) · [Methods](../docs/README.md) · [Evidence](../evidence/README.md) · [Reproduction](../docs/replication.md)

Start with [Cincinnati at Seattle](../cases/reds-mariners.md). Its archive ID is `m~6476d5be`. To see why the projected margin falls at 86 ms, follow that ID across three files.

1. In [the entry records](../evidence/at_alert.csv), the FanDuel companion is 59,915 ms old. The board passes through 60,000 ms inclusive.
2. In [the engine](engine.py), `Board.books` checks both timestamps at the book. At 86 ms the companion is 60,001 ms old. The board fails even though the Seattle quote still has its opening odds.
3. In [the interval ledger](../evidence/intervals.csv), `cover` changes to bet365. The `trace` function keeps the first stake fixed and reprices the opposing side for the original payout. The projected margin falls to 21 cents. The next state at 273 ms records a worse Seattle price while bet365 still supplies the cover.

## Map of the calculation

| Question | Implementation | Inspect the result |
| --- | --- | --- |
| Which records belong together? | [archive.py](archive.py) verifies the [source hashes](source.csv) and uses DuckDB to normalize games, lines and sides. | [Games](../evidence/games.csv) · [Books](../evidence/books.csv) |
| Which pair qualifies first? | [engine.py](engine.py) consumes same-time batches, checks complete boards, ranks backups and keeps one entry per game and rule. | [Entries](../evidence/entries.csv) |
| What changed after the alert? | [replay.py](../replay.py) rebuilds the selected games. [diagnostics.py](diagnostics.py) traces intervals, later messages and comparison clocks. | [Paths](../evidence/paths.csv) · [Next reports](../evidence/next.csv) |
| Do the games match the schedule? | [schedule_check.py](schedule_check.py) compares date, teams, scheduled time and final status. | [Fixture check](../evidence/identity.csv) |
| How were the pages made? | [cases.py](cases.py) joins [editorial observations](observations.csv) with the replay. [charts.py](charts.py) draws the time series. [render.py](render.py) checks the published files against regenerated output. | [Game pages](../cases/README.md) |
| Can the archive reproduce the result? | [get_source.py](get_source.py) retrieves the pinned inputs. [reproduce.py](reproduce.py) runs the stages in a new directory and compares their outputs. | [Reproduction guide](../docs/replication.md) |

## A second implementation

[The SQL check](../tests/checkpoints.sql) looks backward from each checkpoint in the raw extract. The Python engine moves forward through messages. Both must give the same result for every field of every game and delay. This test assumes the chosen entries. The [synthetic reference](../tests/test_reference.py) separately exercises selection and tie-breaking.

[Read the test cases](../tests/test_engine.py) · [Return to the MLB study](../docs/baseball.md)
