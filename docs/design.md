# When the MLB research decisions were made

[Full investigation](../README.md) · [MLB study](baseball.md) · [Methods](README.md) · [Sensitivity tests](sensitivity.md) · [Cases](../cases/README.md)

This is a retrospective measurement study. It uses the baseball portion of an earlier multi-sport investigation. I knew the sample, headline counts and one temporary price reversal before building this standalone implementation. There is no untouched test set. No model is tuned for returns. The sections below record each decision in the order it was made, so a reader can tell rules fixed in advance from checks added after seeing results.

## Decisions carried over from the earlier analysis

I kept the following rules from the earlier analysis. Use one first alert per game. Require both sides of three separate books to be at most 60 seconds old. The best prices with a break-even alternative must cover a half-cent allowance per dollar of payout. Compare ages of 5, 120 and 900 seconds, and allow pairs without a backup as a separate comparison. At five seconds ask how often both original sides are still at least as favorable, how often they never deteriorated in the record and how often both have new records and still qualify. Show every scheduled checkpoint out to five minutes. No inference about the probability of a fill.

## Additional diagnostics chosen for the standalone study

I chose four exploratory diagnostics. The primary policy stays fixed even if a comparison looks better.

1. Omit each of the seven books in turn and rescan the full universe. Let other books or a later alert take its place. Report the resulting sample and overlap. Removing observations from the original 12 answers a different question.
2. Count how often a usable price follows an identical price on the same selection and book with no intervening withdrawal or ambiguous record. This describes recording behavior. It cannot identify provider polling frequency.
3. For each primary case look for a comparison on the same game, contract, books and sides in the preceding two hours, at least a minute before the signal. Require the same pattern of updates to the two selected prices at that instant, both boards passing the same age and consistency checks and the chosen sides costing at least one dollar together per dollar returned. Match each named age within 15 seconds. Minimize the sum of absolute age differences, breaking ties in favor of the latest match. Use each eligible case once. Count how often both sides get another usable report in the next five seconds in both groups. Keep unmatched cases visible. Comparison windows precede the selected event, so this is descriptive and subject to selection. No significance test or treatment effect.
4. Show the effect of excluding the most favorable game and the most favorable UTC alert date at five seconds. Keep amounts without a second price separate. Compare half-cent and one-cent reserves without selecting a new set of games.

These choices expose dependence on the archive, sample selection and costs. Each later analysis is identified separately below. Diagnostic 3 found a suitable comparison for only two of the 12 alerts. In both, neither the alert nor its comparison had another usable report on both sides within five seconds. [Matched results](sensitivity.md#is-five-seconds-unusually-quiet)

## Additional sensitivity on schedule revisions

The source has 100 game IDs with a change to the listed start. Dropping them uses information from the whole file. Before rescanning, add a separate result that allows them and uses the earliest listed start for each ID, applying the same 15-minute cutoff. This is still a retrospective sample definition. It tests the size of this exclusion without claiming that a live observer knew the earliest start.

## Diagnostics suggested after the first replay

Only two of twelve primary alerts had an ordinary within-game match. That is too few to explain why reports were scarce. Count the first subsequent message on each of the 24 selected book/side streams through five minutes instead. Keep withdrawals, collisions and no messages distinct. The examples were already inspected when this idea was proposed. An adverse next record can follow selection at an unusually favorable price. Its direction is not a forecast for unselected quotes. The counts are reported in the [sensitivity tests](sensitivity.md#is-five-seconds-unusually-quiet), and the [MLB reporting cadence](cadence.md) compares five-second outcomes with earlier windows in the same games.

The scan also found repeated keys within one timestamp. As a sensitivity, permit identical simultaneous reports of a valid decimal price after projecting to the same book, side, game and exact line. A withdrawal or conflicting price still invalidates the selection. Count the effect on the full primary game screen. Do not use the permissive rule for the headline.

## Fixture identity check suggested in review

Several game IDs share a date and team pairing, including three alerts. Preliminary inspection of those three dates found doubleheaders. Check a stricter subset of all screened IDs using a separate schedule. Require a unique date, home and away combination among screened IDs, a single matching league fixture on that date, final status and an exact scheduled UTC timestamp match. Show how many IDs and alerts survive, alongside a check based on duplicate archive matchups alone. These checks use the completed schedule, so they describe sample sensitivity. They are unavailable as a pregame trading rule.

## Between checkpoints

The Seattle example returned to its initial margin by the one-second checkpoint. Its companion quote had also exceeded the 60-second cap before the price changed. After inspecting this example, add a path calculation on the same twelve cases, at every recorded change and age expiry through five minutes. Check whether both original boards stayed valid at the named limits, and separately whether a replacement was always priced. Each state covers integer milliseconds from its start through the millisecond before the next change. Include the endpoint when asking whether a condition ever failed. It diagnoses the archive under the chosen age rule. It adds no new sample and gives no latency estimate.

## Follow-up after a separate technical review

A separate technical review ([how reviews were done](../investigation/methods.md#implementation-and-review)) observed that identical reports reset the clock and that seven first alerts with a backup came after the corresponding first two-book alerts. Document the six required streams at each primary alert. Then repeat the complete screen with a 60-second limit measured from the start of the current identical-price run. A changed price, withdrawal or same-time collision breaks the run. Identical later records remain clock events but cannot make an old run young. Keep the definition of a new report and the other criteria fixed. Report the five-second results alongside the primary rule and the separately selected two-book alerts. The alternate age measures persistence of a value and can reject a currently offered price. Neither age convention is a measurement of customer access.
