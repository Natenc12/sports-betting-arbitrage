# NFL player markets

[All designs](README.md) · [Read the results](../players.md) · [Main study](../../README.md)

These are historical research plans. They describe proposed simulations and the evidence known at that stage.

- [01. Cross-market replication protocol](players.md#01-cross-market-replication-protocol)
- [02. Count markets and timed quotes](players.md#02-count-markets-and-timed-quotes)
- [03. Chronological comparison within the 2025 NFL archive](players.md#03-chronological-comparison-within-the-2025-nfl-archive)
- [04. Price changes and missing observations](players.md#04-price-changes-and-missing-observations)
- [05. A replay of individual NFL player price updates](players.md#05-a-replay-of-individual-nfl-player-price-updates)

---

## 01. Cross-market replication protocol

Written before computing any cross-book results for rushing yards, receptions or passing yards. The archive schema, coverage and threshold encoding were inspected first. Receiving yards, including the one-batch stale milestone experiment, is prior evidence. All markets share the same source and season. This is a local protocol, without third-party registration.

### Question and decision

Does adding milestone prices uncover discrepancies repeatedly in other statistics? The two primary replications are rushing yards and receptions. Report passing yards separately because its milestone line type differs. For each market count distinct player-games with at least one positive comparison that never had a positive ordinary-only comparison. Require such cases in at least two different games in different weeks to call that market recurrent. Count weeks from first positives. Require both primary markets to meet that standard for a broad replication, one for partial, neither for none. Repeat excluding prices yielding over 8% and excluding bet365. These are descriptive criteria for recurrence, not tests of statistical significance or execution. Do not pool markets to rescue a negative result.

### Fixed selection

- Use the 2025 regular season and the baseline's 194 archived versions. Keep the three named NJ feeds, full-event scope, strict team, schedule, unique player mapping from that statistic's ordinary market and weekly roster. Match exact game, player, statistic, batch stamp and publication before kickoff. Require stamp no later than publication and less than 15 minutes earlier. This measures batch delay only. Exclude inferred, opening and consensus prices.
- Follow the baseline's ordinary half-unit lines with exactly one two-sided market at the book, whole American prices of magnitude at least 100, and its conflict rule by side and threshold. Accept player_STAT_milestones_N_or_more only when N equals the positive numeric value and side is noside. Require null line type except passing yards, where the feed uses moneyline. Check conflicts against core-prefixed categories too. Include those categories only in a separate broader screen. Prefer ordinary on identical duplicates.
- Require different books. An under through K−1 covers the full integer range with an over starting at N ≤ K. Return is the smaller equalized payout divided by total outlay minus one. Require return above 1e−11 as a fraction to exclude floating-point ties. Keep the best per player-game-publication, then the first positive per player-game for economics, using baseline tie ordering. Also show exact complements alone. No outcome-based selection.
- Compare against ordinary-only on the same archive. Show same-book contradictions separately. For the mechanism compare directional book pairs with and without a higher ordinary line at the under book, conditional on a covering milestone and both ordinary lines being observed. Report gaps separately for receptions. Examine time, operator, repeated observations and week dependence. These are exploratory diagnostics.
- Deliberately replace the milestone with the previous pregame batch's price at the same book and threshold, requiring it in both. Repeat for the under and for two batches. Keep only matched observations within each test. Measure new and lost positives. Never combine mixed-time returns with the main result.
- Follow each first positive to the next pregame publication for its game and statistic, even if the player is missing. Track changed thresholds separately. Do not infer continuous availability, suspension or acceptance. Assess whether the local samples support 5, 15, 30 and 60 second checks. If they cannot, report unknown and stop short of estimating duration.
- Use a simulated $100 total per first positive, cent stakes, round payouts down and ignore overlap bonuses. Count offensive snaps as played, inactive as dual refund, report unresolved participation separately. Stress price changes, costs, smaller capacity, asymmetric failure and inconsistent settlement as scenarios only. Do not estimate annual profit, win probability or real acceptance rates.
- No external data, sign-ups, accounts, payments, messages, live collection or orders. A future independent validation needs new, permitted local observations with quote times, market identity and status. No validation against a future sample is claimed here.

---

## 02. Count markets and timed quotes

The NFL results from the review are exploratory. Keep them separate from the four-market protocol. Reconstruct the isolated ordinary screens, the first subsequent eligible game batch, and three-book comparisons on identical lines. For pricing stress use the original ordinary reception cases and a five-point bet365-only shock. Quantify how much an early-versus-late comparison changes when restricted to the same player, game and line at all three books. Use the first capture more than 48 hours out and the last within 24 hours. Isolate any selection from requiring both observations.

Before inspecting cross-book results in the new free samples, designate NBA made threes and NHL shots on goal as targets, with NBA points and NHL goalie saves as higher-count comparisons where present. MLB pitcher strikeouts are a separate test if available. Use pregame, identical player, game, market, timestamp and half-unit threshold, distinct books, both sides, one quote per book and threshold, and the baseline sample's American price filter of 100 to 500 in absolute value. Exclude contradictory same-book prices. Count the best cross per player-game-capture. Report player-games separately. Match the same player, time and pair of books for the NBA comparison where possible. No pooling across sports, no inference of zero when quotes are absent.

Link each side back to the exact snapshot in line history. Show how many pairs have both reported updates at or before capture and within 60 seconds. A second screen tests whether any pair qualifies after removing individually unmatched, future-dated and older updates. That age bound does not measure duration. Unchanged prices, unknown clock order and missing statuses cannot establish either availability or continuity. Report whether bet365 is present and whether repeat observations support timing at 5, 15, 30 or 60 seconds. Closing-only data with asynchronous timestamps must be reported separately.

---

## 03. Chronological comparison within the 2025 NFL archive

All-season summaries are already known. This is an exploratory replay with an internal time split. It cannot serve as independent validation.

Compare the same 11 ordinary markets as the count study. Use two separate windows, more than 48 hours out and at most 24 hours out. Require three complete books at the same exact half line in the same batch. Use the best quoted pair at each publication. Each rule may take its first qualifying pair per player-game within its window. Never require a later observation or count repeat sightings as new attempts.

Rank the 22 rules by total quoted minimum gain after a hypothetical $1 cost per $100 pair in weeks 1–9. Only attempt when the cent-rounded quoted gain exceeds $1. Break ties alphabetically by statistic then window. Select just the leader, freeze it at noon UTC on November 4, 2025, then report weeks 10–18 on publications from that instant onward. Exclude earlier publications for that later group. Use no participation data in selection. Show all rules and weeks, including empty ones. Count all comparable player-games separately. Weekly rosters and the archive's player mappings are retrospective identity filters.

For the simulation assume participation if the player took offensive snaps and refund both sides for confirmed inactivity. Deduct the same cost on all attempts. Compare listed prices with the original split held fixed when the second quote worsens five American points. If the second side is unavailable, compare a loss on the first side with filling the remaining amount at the third book's simultaneous archived quote. Model either order, bet365 first and last where present, otherwise the smaller then larger book ID first. Include one worst failure and a whole publication failing together. No failure frequency is assumed. The same-batch third price is a hypothetical backup whose availability is unknown.

---

## 04. Price changes and missing observations

Before screening SmartStake's open 2026 NFL game lines, use DraftKings against FanDuel as the primary pair. Compare each with Pinnacle and separately BetOnline. The latter is the sparse-feed control identified by SmartStake. Do not mix in exchanges. These are game markets, a timing experiment separate from the player research.

Use pregame spreads and total points, including alternate lines. Require opposite sides of the same half-point line for one game, decimal prices 1.2 through 6, no deletion or missing price, and an implied return above 1% and at most 5%. The lower bound is a hypothetical cost buffer and the upper bound follows SmartStake's bad-print sensitivity. Count larger discrepancies separately. One observation per leg suffices. Treat a conflicting state at the same timestamp as unknown. Never infer an observation from a missing update.

Compare the first qualifying observation under two methods. First, carry the latest prices until a change, withdrawal or kickoff. Second, require documented observations from both books within the previous five seconds, using only the first and final timestamps of each run as observations. Check both starts and final resends. Retain the first qualifying time per game, market, line and ordered pair of books under each method. Report distinct games and concentration. These are overlapping comparisons.

Recheck the same two selections at 5, 15, 30 and 60 seconds after the first recent pair. Require both observations after detection and within five seconds of the checkpoint. Count confirmed changes and unchanged pairs still above 1%, below threshold, unavailable, outliers and unknowns separately. A missing effective price can mean small reported size. A deletion can be a feed refresh. Neither proves a sportsbook suspension. Show the carried result too. No claims about continuous availability, actual execution, settlement or other markets.

---

## 05. A replay of individual NFL player price updates

Use SmartStake's historical 2026 NFL tick data locally. October 4 UTC is a pilot selected for Sunday coverage. If the fields permit comparison, use October 8 UTC to sample early markets and October 18 UTC as a separate Sunday repeat. No inference from the absence of rows outside each file. Report each day separately. Restrict events to pregame and preserve every price change, removal and repeated observation in the chosen feeds. Keep regional and synthetic book keys separate.

Use ordinary reception totals within 24 hours of scheduled kickoff and quarterback interceptions more than 48 hours out. Match the same game, player ID, full game market and positive half-unit line. Compare bet365 with DraftKings and FanDuel separately and use DraftKings against FanDuel as a control. Do not infer New Jersey coverage from the name of a book.

Require decimal prices between 1.2 and 6 inclusive for the two selected offers. Null prices, deleted records and prices of 1 or less are unavailable. Never use a future observation. Tied timestamps with conflicting information are unknown until resolved. Count the first pair per player, game, market, book pair and day that exceeds a theoretical 1% return and is at most 5%, before costs. Flag larger values separately. Multiple book pairs, lines and days can describe the same player-game. Report unique player-games too.

Compare carrying the most recent observations within the file with requiring both selected prices observed within five seconds. The strict test also requires both opposite quotes observed within five seconds, valid and internally consistent at each book. Report eligible coverage under each test. At 5, 15, 30 and 60 seconds recheck the exact two selections for each first recent and strict case. Require a new observation on both sides after detection within the previous five seconds of each checkpoint. Treat unknowns separately from removals, favorable changes, prices unchanged and declines. Do not count missing observations as failures. Keep feed timestamps, quoted size, grading and ticket acceptance distinct. If the feed lacks sufficient follow-up, quantify that even for ordinary comparisons without a price gap.

---

[All designs](README.md) · [Read the results](../players.md) · [Main study](../../README.md)
