// Offline compute-timing instrument: historical replay only, nothing but arithmetic inside the timed regions.
// See demo.py for the input format and a deterministic local example.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <limits>
#include <memory>
#include <numeric>
#include <string>
#include <type_traits>
#include <vector>

struct Row { double bid, ask, qty; int32_t t, stamp, k, tied; };
static_assert(sizeof(Row) == 40 && offsetof(Row, t) == 24 && offsetof(Row, tied) == 36 &&
              std::is_trivially_copyable<Row>::value, "Row must be exactly 40 bytes, no padding");
static_assert(std::numeric_limits<double>::is_iec559 && sizeof(double) == 8, "IEEE-754 binary64 required");

struct Game { int32_t start, stop; int tb, te, pb, pe; double rate; };  // token range, pair range
struct Pair { int32_t a, b; };
struct Tok  { double ask, fee, qty; int64_t exp; };                     // exp = stamp+5000, or NEVER if unsupported
struct Sig  { int32_t t, a, b, n; int64_t svc, que; };

static constexpr double  LIM   = 1.0 - 1e-9;
static constexpr int64_t NEVER = std::numeric_limits<int64_t>::min();
using Clock = std::chrono::steady_clock;

[[noreturn]] static void die(const char* m) { std::fprintf(stderr, "error: %s\n", m); std::exit(1); }

int main(int argc, char** argv) {
    if (argc != 3) die("usage: bench <catalog.txt> <observations.bin>");
    const uint16_t probe = 1;
    if (*reinterpret_cast<const unsigned char*>(&probe) != 1) die("little-endian host required");

    // ---- catalog ----
    std::ifstream cf(argv[1]);
    long kk = -1;
    if (!(cf >> kk) || kk < 0 || kk > 2000) die("catalog: bad K");
    const int K = int(kk);
    std::vector<Game> gm;
    std::vector<int32_t> tg(K), axis(K), side(K);
    std::vector<float> th(K);
    for (int k = 0; k < K; ++k) {
        long g, st, sp; int ax, sd; float h; double r;
        if (!(cf >> g >> ax >> sd >> h >> r >> st >> sp)) die("catalog: short or malformed line");
        if (g < 0 || g > long(gm.size()) || ((ax | sd) & ~1) != 0 || !std::isfinite(h) || !(r == 0.0 || r == 0.05) ||
            st < 0 || st > sp || sp > 3600000) die("catalog: field out of contract");
        if (g == long(gm.size())) gm.push_back(Game{int32_t(st), int32_t(sp), k, k, 0, 0, r});
        else if (g != long(gm.size()) - 1) die("catalog: game ids not sequential");
        Game& G = gm.back();
        if (G.rate != r || G.start != st || G.stop != sp) die("catalog: rate/start/stop differ within a game");
        G.te = k + 1; tg[k] = int32_t(g); axis[k] = ax; side[k] = sd; th[k] = h;
    }
    std::string extra;
    if (cf >> extra) die("catalog: more than K lines");
    const size_t NG = gm.size();

    // ---- pairs (sorted by (a,b) within game) and CSR adjacency (partners ascending) ----
    std::vector<Pair> pr;
    std::vector<int> off(K + 1, 0);
    for (Game& G : gm) {
        G.pb = int(pr.size());
        for (int a = G.tb; a < G.te; ++a) if (side[a] == 0)
            for (int b = G.tb; b < G.te; ++b)
                if (side[b] == 1 && axis[b] == axis[a] && th[a] < th[b]) { pr.push_back({a, b}); ++off[a + 1]; ++off[b + 1]; }
        G.pe = int(pr.size());
    }
    for (int k = 0; k < K; ++k) off[k + 1] += off[k];
    std::vector<int32_t> adj(pr.size() * 2);
    {
        std::vector<int> pos(off.begin(), off.end() - 1);
        for (const Pair& p : pr) { adj[pos[p.a]++] = p.b; adj[pos[p.b]++] = p.a; }
    }
    std::vector<int32_t> ord(NG);                       // game ids ordered by start (index only; inputs untouched)
    std::iota(ord.begin(), ord.end(), 0);
    std::stable_sort(ord.begin(), ord.end(), [&](int32_t x, int32_t y) { return gm[x].start < gm[y].start; });

    // ---- observations: read once, validate contract (no sorting) ----
    std::ifstream bf(argv[2], std::ios::binary | std::ios::ate);
    if (!bf) die("cannot open observations");
    const std::streamoff bytes = bf.tellg();
    if (bytes < 0 || bytes % 40 != 0) die("observation file size is not a multiple of 40");
    const size_t N = size_t(bytes) / 40;
    std::unique_ptr<Row[]> R(new Row[N]);
    bf.seekg(0);
    if (N && !bf.read(reinterpret_cast<char*>(R.get()), bytes)) die("short read");
    for (size_t j = 0; j < N; ++j) {
        const Row& r = R[j];
        if (r.t < 0 || r.t >= 3600000 || r.k < 0 || r.k >= K || r.stamp > r.t || (r.tied & ~1) != 0) die("observation out of contract");
        if (j && (r.t < R[j - 1].t || (r.t == R[j - 1].t && r.k <= R[j - 1].k))) die("observations not strictly sorted by (t,k)");
    }
    auto nextT = [&](size_t i, size_t s) -> int32_t {
        return s == NG ? R[i].t : i == N ? gm[ord[s]].start : std::min(R[i].t, gm[ord[s]].start);
    };
    size_t NB = 0;                                      // distinct times in (rows U game starts), for reserve only
    for (size_t i = 0, s = 0; i < N || s < NG; ++NB) {
        const int32_t now = nextT(i, s);
        while (i < N && R[i].t == now) ++i;
        while (s < NG && gm[ord[s]].start == now) ++s;
    }

    std::vector<Tok> tk(K);
    std::vector<int32_t> touched(K), full(NG), fresh;
    std::vector<Sig> sg(NG);
    std::vector<int64_t> que;
    que.reserve(NB); fresh.reserve(NG);

    for (int pass = 0; pass <= 5; ++pass) {             // pass 0 = warmup
        std::fill(tk.begin(), tk.end(), Tok{0, 0, 0, NEVER});
        std::fill(touched.begin(), touched.end(), -1);
        std::fill(full.begin(), full.end(), -1);
        std::fill(sg.begin(), sg.end(), Sig{-1, -1, -1, -1, -1, -1});
        que.clear();
        size_t i = 0, s = 0, peak = 0;
        uint64_t checks = 0;
        int64_t work = 0, backlog = 0, qmax = 0, prev = std::numeric_limits<int32_t>::min();
        int32_t ep = 0;                                 // batch epoch

        auto eval = [&](int32_t now, int32_t g, int32_t a, int32_t b) {
            ++checks;
            const Tok &A = tk[a], &B = tk[b];
            if (now > A.exp || now > B.exp) return;     // absent / invalid / stale at batch time
            const double x = A.ask, y = B.ask;
            if (!((x + A.fee) + (y + B.fee) + .005 < LIM)) return;
            const double m = std::min(x, y), c = std::ceil(LIM / m);
            if (!(c <= 100.0)) return;
            int32_t n = c < 5.0 ? 5 : int32_t(c);
            if (n * m < LIM) ++n;
            if (n > 100 || A.qty < n || B.qty < n) return;
            Sig& S = sg[g];
            if (S.t < 0) { S.t = now; S.a = a; S.b = b; S.n = n; fresh.push_back(g); }
            else if (S.t == now && (a < S.a || (a == S.a && b < S.b))) { S.a = a; S.b = b; S.n = n; }
        };

        while (i < N || s < NG) {
            const int32_t now = nextT(i, s);
            const auto t0 = Clock::now();
            const size_t b0 = i;
            for (; i < N && R[i].t == now; ++i) {       // 1) apply every row at this t
                const Row& r = R[i];
                Tok& T = tk[r.k];
                const bool ok = r.tied == 0 && std::isfinite(r.bid) && std::isfinite(r.ask) && std::isfinite(r.qty) &&
                                r.bid > 0 && r.ask > r.bid && r.ask < 1 && r.qty >= 5;
                T.ask = r.ask; T.qty = r.qty;
                T.fee = gm[tg[r.k]].rate * r.ask * (1 - r.ask);
                T.exp = ok ? int64_t(r.stamp) + 5000 : NEVER;
                touched[r.k] = ep;
            }
            for (; s < NG && gm[ord[s]].start == now; ++s) {   // 2) starting games: all pairs
                const int32_t g = ord[s];
                if (now >= gm[g].stop) continue;
                full[g] = ep;
                for (int p = gm[g].pb; p < gm[g].pe; ++p) eval(now, g, pr[p].a, pr[p].b);
            }
            for (size_t j = b0; j < i; ++j) {           // 3) pairs touched by this batch, each exactly once
                const int32_t u = R[j].k, g = tg[u];
                if (now < gm[g].start || now >= gm[g].stop || full[g] == ep) continue;
                if (side[u] == 0) { for (int e = off[u]; e < off[u + 1]; ++e) eval(now, g, u, adj[e]); }
                else { for (int e = off[u]; e < off[u + 1]; ++e) if (touched[adj[e]] != ep) eval(now, g, adj[e], u); }
            }
            const int64_t el = std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() - t0).count();

            work += el;
            backlog = std::max<int64_t>(0, backlog - (int64_t(now) - prev) * 1000000) + el;
            prev = now;
            qmax = std::max(qmax, backlog);
            que.push_back(backlog);
            peak = std::max(peak, i - b0);
            for (int32_t g : fresh) { sg[g].svc = el; sg[g].que = backlog; }
            fresh.clear();
            ++ep;
        }

        const size_t batches = que.size();
        int64_t p99 = 0;
        if (batches) {                                  // nearest-rank p99
            auto it = que.begin() + std::ptrdiff_t((batches * 99 + 99) / 100 - 1);
            std::nth_element(que.begin(), it, que.end());
            p99 = *it;
        }
        for (size_t g = 0; g < NG; ++g) {
            const Sig& S = sg[g];
            std::printf("%d,%zu,%d,%d,%d,%d,%zu,%zu,%lld,%lld,%lld,%lld,%lld,%zu,%llu\n",
                        pass, g, S.t, S.a, S.b, S.n, i, batches, (long long)work, (long long)p99, (long long)qmax,
                        (long long)S.svc, (long long)S.que, peak, (unsigned long long)checks);
        }
        std::fflush(stdout);
    }
    return 0;
}
