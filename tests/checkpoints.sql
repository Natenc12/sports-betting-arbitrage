-- Independently reconstruct paths.csv from two files supplied by test_sources.py.
-- Freeze the selected entries. No precomputed states from the event loop are used.
WITH entries AS (
    SELECT game, market, line, ms AS alert, first_side, "first" AS first_book,
           "second" AS second_book, p, q, 100.0 / (p + q) AS units
    FROM read_csv($entries)
    WHERE age_s = 60 AND backup = 1 AND omit IS NULL
),
reports AS (
    -- A withdrawal is an observation with a null cost. Discarding it here
    -- would silently revive an earlier price.
    SELECT e.game, e.ms AS t, e.book, e.side = a.first_side AS on_first_side,
           CASE WHEN count(*) = 1 AND isfinite(min(e.odds)) AND min(e.odds) > 1.02
                THEN 1.0 / min(e.odds) END AS cost
    FROM read_csv($events) e JOIN entries a USING (game, market, line)
    GROUP BY ALL
),
clocks AS (
    SELECT a.*, d AS delay_ms, alert + d AS cutoff
    FROM entries a
    CROSS JOIN (VALUES (0),(50),(500),(1000),(5000),(15000),
                       (30000),(60000),(120000),(300000)) AS ticks(d)
),
history AS (
    -- Look back afresh at each checkpoint. A recovered price can still have a break.
    SELECT game, delay_ms, book, on_first_side,
           arg_max_null(cost, t) AS latest, max(t) AS stamp,
           min(t - alert) FILTER (
               WHERE t > alert AND (cost IS NULL OR cost >
                   (CASE WHEN on_first_side THEN p ELSE q END) + 1e-9)
           ) AS first_break
    FROM clocks JOIN reports USING (game)
    WHERE t <= cutoff
    GROUP BY game, delay_ms, book, on_first_side
),
boards AS (
    SELECT game, delay_ms, book,
           max(latest) FILTER (WHERE on_first_side) AS a,
           max(latest) FILTER (WHERE NOT on_first_side) AS b,
           max(stamp) FILTER (WHERE on_first_side) AS ta,
           max(stamp) FILTER (WHERE NOT on_first_side) AS tb,
           min(first_break) FILTER (WHERE on_first_side) AS ba,
           min(first_break) FILTER (WHERE NOT on_first_side) AS bb
    FROM history
    GROUP BY game, delay_ms, book
),
eligible AS (
    SELECT game, delay_ms, book, a, b, ta, tb, ba, bb,
           coalesce(least(ta, tb) >= cutoff - 60000
                    AND a + b BETWEEN 1 - 1e-9 AND 1.2 + 1e-9, false) AS usable
    FROM boards JOIN clocks USING (game, delay_ms)
),
covers AS (
    SELECT game, delay_ms, book, b, tb
    FROM eligible JOIN clocks USING (game, delay_ms)
    WHERE usable AND book <> first_book
    QUALIFY row_number() OVER (PARTITION BY game, delay_ms ORDER BY b, book) = 1
)
SELECT c.game, c.delay_ms,
       coalesce(x.a <= p + 1e-9 AND y.b <= q + 1e-9, false) AS held,
       x.ba IS NULL AND y.bb IS NULL AS uninterrupted,
       x.ba AS first_break_ms, y.bb AS second_break_ms,
       held AND x.usable AND y.usable AS "current",
       "current" AND x.ta > alert AND y.tb > alert AS refreshed,
       cutoff - x.ta AS first_age_ms, cutoff - y.tb AS second_age_ms,
       x.a AS first_cost, y.b AS second_cost,
       z.book AS cover, cutoff - z.tb AS cover_age_ms,
       coalesce(z.tb > alert, false) AS cover_updated,
       p * units AS first_stake, z.b * units AS second_stake,
       (0.995 - p - z.b) * units AS net, (0.99 - p - z.b) * units AS net_full,
       CASE WHEN z.book IS NULL THEN p * units ELSE 0 END AS exposed
FROM clocks c
JOIN eligible x ON (x.game, x.delay_ms, x.book) = (c.game, c.delay_ms, c.first_book)
JOIN eligible y ON (y.game, y.delay_ms, y.book) = (c.game, c.delay_ms, c.second_book)
LEFT JOIN covers z ON (z.game, z.delay_ms) = (c.game, c.delay_ms)
ORDER BY c.game, c.delay_ms
