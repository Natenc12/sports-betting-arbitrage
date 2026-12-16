#ifndef RETICK_CHECK_HPP
#define RETICK_CHECK_HPP

#include <array>
#include <cmath>
#include <algorithm>
#include <tuple>
#include <limits>
#include <cstdint>
#include <vector>
#include <cassert>

namespace confirm {

struct Update { long long t; int code; double p; };       // code = 2*venue + outcome
struct Hit    { long long time; int left, right, first, spare; };

namespace detail {

constexpr int    kVenues   = 7;
constexpr int    kCodes    = 2 * kVenues;
constexpr double kEps      = 1e-9;
constexpr double kBookLo   = 1.0;          // single-venue book sum bounds
constexpr double kBookHi   = 1.2;
constexpr double kCostLo   = 1.0 / 1.05;   // cross-venue combined cost band [lo-eps, hi-eps)
constexpr double kCostHi   = 0.995;
constexpr double kBudget   = 100.0;        // U = kBudget / combined cost
constexpr double kMinStake = 1.0;
constexpr double kScoreQuantum = 1e10;     // scores ranked after rounding to 1e-10
constexpr double kNegInf   = -std::numeric_limits<double>::infinity();
constexpr Hit    kNoHit{-1, -1, -1, -1, -1};

struct State {
    std::array<double, kCodes>    price{};  // 0 = invalid / never seen
    std::array<long long, kCodes> last{};   // timestamp of the last replacement
};

using ValidMask = std::array<bool, kVenues>;

// Cheapest valid venue for `outcome`, skipping venues skipA/skipB (-1 = skip none).
// Strict '<' keeps the lowest venue index on ties.
inline int cheapest(const State& s, const ValidMask& valid, int outcome, int skipA, int skipB) {
    int best = -1;
    for (int v = 0; v < kVenues; ++v) {
        if (!valid[v] || v == skipA || v == skipB) continue;
        if (best < 0 || s.price[2 * v + outcome] < s.price[2 * best + outcome]) best = v;
    }
    return best;
}

struct Decision {
    bool passesFirst  = false;   // test 1: selection exists
    bool passesSecond = false;   // test 2: selection exists and its spare is usable
    Hit  hit = kNoHit;
};

// Evaluates the state as of `now`, using only data already applied.
inline Decision evaluate(const State& s, long long now, long long maxAge) {
    // 1. Per-venue book validity: both codes priced, fresh, and sum within bounds.
    ValidMask valid{};
    for (int v = 0; v < kVenues; ++v) {
        const double a = s.price[2 * v], b = s.price[2 * v + 1];
        if (!(a > 0.0 && b > 0.0)) continue;
        const long long ageA = now - s.last[2 * v], ageB = now - s.last[2 * v + 1];
        const bool fresh = ageA >= 0 && ageA <= maxAge && ageB >= 0 && ageB <= maxAge;
        const double sum = a + b;
        valid[v] = fresh && sum >= kBookLo - kEps && sum <= kBookHi + kEps;
    }

    // 2. Cheapest valid offer per outcome, chosen independently.
    const int left  = cheapest(s, valid, 0, -1, -1);
    const int right = cheapest(s, valid, 1, -1, -1);
    if (left < 0 || right < 0) return {};

    // 3. Combined cost band and minimum stake. (left == right can never pass:
    //    a valid single-venue book sums to >= 1 - eps.)
    const double pL = s.price[2 * left], pR = s.price[2 * right + 1];
    const double cost = pL + pR;
    if (cost < kCostLo - kEps || !(cost < kCostHi - kEps)) return {};
    const double units = kBudget / cost;
    if (units * pL < kMinStake - kEps || units * pR < kMinStake - kEps) return {};

    // 4. Both orientations: f = outcome bought first; spare covers outcome 1-f.
    struct Option { int spare; double firstPrice, sparePrice, score; };
    std::array<Option, 2> opt{};
    for (int f = 0; f < 2; ++f) {
        const double firstPrice = (f == 0) ? pL : pR;
        const int    spare      = cheapest(s, valid, 1 - f, left, right);
        const double sparePrice = (spare < 0) ? 0.0 : s.price[2 * spare + (1 - f)];
        const double score      = (spare < 0) ? kNegInf
                                              : units * (kCostHi - firstPrice - sparePrice);
        opt[f] = Option{spare, firstPrice, sparePrice, score};
    }

    // 5. Rank: larger rounded score, then cheaper first leg, then orientation 0.
    const auto key = [&opt](int f) {
        return std::make_tuple(-std::round(opt[f].score * kScoreQuantum), opt[f].firstPrice, f);
    };
    const int f = (key(1) < key(0)) ? 1 : 0;
    const Option& chosen = opt[f];

    Decision d;
    d.passesFirst  = true;
    d.hit          = Hit{now, left, right, f, chosen.spare};
    d.passesSecond = chosen.spare >= 0
                  && units * chosen.sparePrice >= kMinStake - kEps
                  && chosen.score >= -kEps;
    return d;
}

inline bool same(const Hit& h, long long time, int left, int right, int first, int spare) {
    return std::tie(h.time, h.left, h.right, h.first, h.spare)
        == std::tie(time, left, right, first, spare);
}

} // namespace detail

// Earliest selection for test 1 ([0]) and test 2 ([1]) at batch timestamps <= cutoff.
inline std::array<Hit, 2> search(const std::vector<Update>& x, long long cutoff, long long maxAge) {
    std::array<Hit, 2> out{detail::kNoHit, detail::kNoHit};
    std::array<bool, 2> found{false, false};
    detail::State s;

    const std::size_t n = x.size();
    std::size_t i = 0;
    while (i < n && x[i].t <= cutoff) {
        const long long now = x[i].t;

        // Apply the whole equal-timestamp batch before looking at anything.
        std::uint32_t seen = 0, dup = 0;
        for (; i < n && x[i].t == now; ++i) {
            const Update& u = x[i];
            if (u.code < 0 || u.code >= detail::kCodes) continue;   // not a known code
            const std::uint32_t bit = std::uint32_t{1} << u.code;
            dup  |= seen & bit;
            seen |= bit;
            s.price[u.code] = (u.p > 0.0 && u.p < 1.0) ? u.p : 0.0; // NaN and out-of-range -> invalid
            s.last[u.code]  = now;
        }
        assert(i == n || x[i].t > now);                             // input must be time-sorted

        // A code repeated within one timestamp is invalid until a later replacement.
        for (int c = 0; c < detail::kCodes; ++c)
            if ((dup >> c) & 1u) s.price[c] = 0.0;

        const detail::Decision d = detail::evaluate(s, now, maxAge);
        if (d.passesFirst  && !found[0]) { out[0] = d.hit; found[0] = true; }
        if (d.passesSecond && !found[1]) { out[1] = d.hit; found[1] = true; }
        if (found[0] && found[1]) break;
    }
    return out;
}

// Two hand-computed cases. Uses assert only; a no-op under NDEBUG.
inline void selftest() {
    using detail::same;

    // Test A: orientation and spare.
    // t=1: venue0 (0.48, 0.55), venue1 (0.54, 0.50). left=0, right=1, cost 0.98.
    //      No third venue: both scores -inf, cheaper first leg (0.48) gives first=0.
    // t=2: venue2 (0.49, 0.53). f=0 score = U*(0.995-0.48-0.53) < 0,
    //      f=1 score = U*(0.995-0.50-0.49) > 0, so first=1, spare=2.
    {
        const std::vector<Update> x{
            {1, 0, 0.48}, {1, 1, 0.55}, {1, 2, 0.54}, {1, 3, 0.50},
            {2, 4, 0.49}, {2, 5, 0.53}};
        const std::array<Hit, 2> r = search(x, 10, 10);
        assert(same(r[0], 1, 0, 1, 0, -1));
        assert(same(r[1], 2, 0, 1, 1, 2));
        (void)r;
    }

    // Test B: duplicate invalidation, inclusive maxAge, staleness, inclusive cutoff.
    // t=1:  code 3 appears twice, so it is invalid and venue1 has no book: no hit.
    // t=3:  code 3 replaced; the other three codes are exactly maxAge=2 old: test 1 hits.
    // t=9:  venue2 arrives but venues 0 and 1 are stale: nothing.
    // t=10: venues 0 and 1 refreshed, venue2 is 1 old: test 2 hits, only if cutoff >= 10.
    {
        const std::vector<Update> x{
            {1, 0, 0.48}, {1, 1, 0.55}, {1, 2, 0.54}, {1, 3, 0.50}, {1, 3, 0.50},
            {3, 3, 0.50},
            {9, 4, 0.49}, {9, 5, 0.53},
            {10, 0, 0.48}, {10, 1, 0.55}, {10, 2, 0.54}, {10, 3, 0.50}};
        const std::array<Hit, 2> early = search(x, 9, 2);
        assert(same(early[0], 3, 0, 1, 0, -1));
        assert(same(early[1], -1, -1, -1, -1, -1));
        const std::array<Hit, 2> late = search(x, 10, 2);
        assert(same(late[0], 3, 0, 1, 0, -1));
        assert(same(late[1], 10, 0, 1, 1, 2));
        (void)early; (void)late;
    }
}

} // namespace confirm

#endif // RETICK_CHECK_HPP
