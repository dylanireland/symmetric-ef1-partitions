#!/usr/bin/env python3
"""Second check of the paper "Symmetric EF1 partitions: uniqueness and random instances". It shares no code with verify.py.

Sets of goods are bit masks here, and the bundles are chosen one after the other instead of the goods. The program counts
the symEF1 partitions of the instances in the paper again, changes these instances a little so that all values are positive
and different, and tests the lemmas on random numbers.
Python 3.8 or later, no packages. The last line is CONFIRMED, or the program stops with an error.
"""
import json
import pathlib
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import gcd
from random import Random

rnd = Random(406138)


class Table:
    """Values of all sets of goods, and what is left of them without the best good."""

    def __init__(self, v):
        self.n, self.m = len(v), len(v[0])
        self.worth, self.left = [], []
        for row in v:
            worth, best = [0] * (1 << self.m), [0] * (1 << self.m)
            for s in range(1, 1 << self.m):
                g = s.bit_length() - 1
                r = s ^ (1 << g)
                worth[s] = worth[r] + row[g]
                best[s] = max(best[r], row[g])
            self.worth.append(worth)
            self.left.append([a - b for a, b in zip(worth, best)])

    def fits(self, s, t):
        return all(w[s] >= l[t] and w[t] >= l[s] for w, l in zip(self.worth, self.left))

    def symmetric(self):
        """All symEF1 partitions, as sorted tuples of masks (with a 0 for every empty bundle)."""
        out = []

        def choose(remaining, taken):
            if len(taken) == self.n - 1:
                last = (remaining,)
                if all(self.fits(remaining, t) for t in taken):
                    out.append(tuple(sorted(taken + last)))
                return
            if not remaining:                                   # only empty bundles from here on
                if all(self.fits(0, t) for t in taken):
                    out.append(tuple(sorted(taken + (0,) * (self.n - len(taken)))))
                return
            first = remaining & -remaining
            rest = remaining ^ first
            part = rest
            while True:
                s = part | first
                if all(self.fits(s, t) for t in taken):
                    choose(remaining ^ s, taken + (s,))
                if not part:
                    return
                part = (part - 1) & rest

        choose((1 << self.m) - 1, ())
        assert len(set(out)) == len(out)
        return out


def mask(goods):
    return sum(1 << g for g in goods)


def expect_one(v, bundles):
    got = Table(v).symmetric()
    assert got == [tuple(sorted(mask(b) for b in bundles))], (v, got)


# ---------------------------------------------------------------- the instances

def wanted_by(n, goods):
    return [[int(agent in g) for g in goods] for agent in range(1, n + 1)]


def unique_zero_one(n, r):
    """Proposition with values 0 and 1: the complementary pairs are written down from the binary digits of 1, 2, ..., r."""
    k = r + 1 if r < n else n
    goods, bundles = [], []
    for code in range(1, r + 1):
        s = {a for a in range(1, k + 1) if code >> (a - 1) & 1}
        bundles.append([len(goods), len(goods) + 1])
        goods += [s, set(range(1, k + 1)) - s]
    for l in range(r + 1, n + 1):
        bundles.append([len(goods)])
        goods.append(set(range(1, l + 1)))
    assert all(goods) and len({frozenset(g) for g in goods}) == n + r
    return wanted_by(n, goods), bundles


def unique_large(n):
    """Proposition for n >= 4: g, p_2, ..., p_n, q_2, ..., q_n."""
    agents = set(range(1, n + 1))
    goods = [agents] + [{1, j} for j in range(2, n + 1)] + [agents - {1}] + [agents - {j} for j in range(3, n + 1)]
    return wanted_by(n, goods), [[0]] + [[j - 1, n + j - 2] for j in range(2, n + 1)]


def with_small(v, bundles, t):
    m = len(v[0])
    w = [[2 ** t * x for x in row] + [2 ** (t - 1 - s) for s in range(t)] for row in v]
    return w, [bundles[0] + list(range(m, m + t))] + bundles[1:]


def shaken(v, bundles):
    """The change of the remark on zeros and ties, plus noise. All values become positive and different for every agent."""
    m = len(v[0])
    common = 1
    for b in bundles:
        common = common * len(b) // gcd(common, len(b))
    eps = 1000 * m * m * common
    share = {g: eps // len(b) for b in bundles for g in b}
    out = []
    for row in v:
        noise = rnd.sample(range(1, 4 * m), m)
        out.append([20 * eps * x + share[g] + noise[g] for g, x in enumerate(row)])
        assert min(out[-1]) > 0 and len(set(out[-1])) == m
    return out


def check_instances():
    data = json.loads((pathlib.Path(__file__).resolve().parent / "instances.json").read_text())
    for name, item in data.items():
        expect_one(item["values"], item["only"])
    print("ok  the %d tables: one symEF1 partition each" % len(data))
    v3, b3 = data["Table 2"]["values"], data["Table 2"]["only"]
    done = 0
    for n, top in ((3, 11), (4, 11), (5, 10)):
        for m in range(n + 1, top + 1):
            cases = []
            if m <= 2 * n:
                cases.append(unique_zero_one(n, m - n))
            v, b = (v3, b3) if n == 3 else unique_large(n)
            if m >= len(v[0]):
                cases.append(with_small(v, b, m - len(v[0])))
            assert cases
            for v, b in cases:
                assert len(set(zip(*v))) == m and all(map(any, zip(*v)))
                expect_one(v, b)
                if m <= 10:
                    expect_one(shaken(v, b), b)
                done += 1
    print("ok  Theorem 1 (b): %d instances with 3, 4, 5 agents and up to 11 goods, also after a small change of all values" % done)
    for n, m in ((3, 4), (3, 6), (3, 8), (4, 5), (4, 7), (5, 6), (5, 8)):
        v = [[int(a != g) for g in range(n + 1)] for a in range(n)]
        w, _ = with_small(v, [[]], m - n - 1)
        assert Table(w).symmetric() == []
    print("ok  instances without a symEF1 partition")


# ---------------------------------------------------------------- two agents

def check_two_agents():
    tried = 0
    for m in (4, 5, 6, 7):
        for goods in combinations_with_replacement(list(product(range(3), repeat=2)), m):
            if m == 7 and rnd.random() > 0.2:
                continue
            assert len(Table(list(zip(*goods))).symmetric()) >= 2, goods
            tried += 1
    for _ in range(1500):
        m = rnd.randint(4, 9)
        kind = rnd.randrange(3)
        v = [[rnd.randint(1, 60) if kind == 0 else rnd.randint(1, 3) ** rnd.randint(0, 6) if kind == 1 else 1000 + rnd.randint(0, 90)
              for _ in range(m)] for _ in range(2)]
        assert len(Table(v).symmetric()) >= 2, v
        tried += 1
    print("ok  Theorem 1 (a): at least two symEF1 partitions in %d instances with 2 agents and 4 to 9 goods" % tried)


def good(values, a, b):
    left = [sum(values[x] for x in s) - max((values[x] for x in s), default=0) for s in (a, b)]
    return sum(values[x] for x in a) >= left[1] and sum(values[x] for x in b) >= left[0]


def check_pair_lemma():
    seen = {"b good": 0, "b not good": 0, "c": 0, "c without the assumption": 0}
    for _ in range(40000):
        h = rnd.randint(2, 6)
        x = sorted((rnd.choice((rnd.randint(0, 9), rnd.randint(0, 100), 2 ** rnd.randint(0, 9))) for _ in range(2 * h)), reverse=True)
        pairs = [(2 * k, 2 * k + 1) for k in range(h)]
        side = {}
        for p, q in pairs:
            side[p] = rnd.randrange(2)
            side[q] = 1 - side[p]
        a, b = [g for g in side if side[g]], [g for g in side if not side[g]]
        assert good(x, a, b)                                                             # (a)
        i = rnd.randint(1, h - 1)
        delta = sum((x[p] - x[q]) * (1 if side[p] else -1) for k, (p, q) in enumerate(pairs) if k not in (0, i))
        for g in pairs[i]:
            side[g] = 0
        condition = x[1] + delta - x[pairs[i][0]] - x[pairs[i][1]]
        a, b = [g for g in side if side[g]], [g for g in side if not side[g]]
        if condition >= 0:                                                               # (c)
            assert good(x, a, b)
        seen["c" if condition >= 0 else "c without the assumption"] += 1
        side[0] = side[1] = 1
        a, b = [g for g in side if side[g]], [g for g in side if not side[g]]
        assert good(x, a, b) or condition > 0                                            # (b)
        seen["b good" if good(x, a, b) else "b not good"] += 1
    assert min(seen.values()) > 1000
    print("ok  the lemma on pairs, 40000 random cases:", seen)


# ---------------------------------------------------------------- random instances

def kernel_vector(rows, size):
    """A vector different from 0 that is orthogonal to all rows. There are fewer rows than unknowns."""
    rows = [list(map(Fraction, r)) for r in rows]
    pivots, done = [], 0
    for col in range(size):
        hit = next((r for r in range(done, len(rows)) if rows[r][col]), None)
        if hit is None:
            free = col
            break
        rows[done], rows[hit] = rows[hit], rows[done]
        lead = rows[done][col]
        rows[done] = [x / lead for x in rows[done]]
        for r in range(len(rows)):
            if r != done and rows[r][col]:
                f = rows[r][col]
                rows[r] = [x - f * y for x, y in zip(rows[r], rows[done])]
        pivots.append(col)
        done += 1
    out = [Fraction(0)] * size
    out[free] = Fraction(1)
    for r, col in enumerate(pivots):
        out[col] = -rows[r][free]
    return out


def classes(vectors, n):
    """The lemma on rounding: n classes whose sums differ by at most 2 n^2 times the largest possible entry."""
    x = [[Fraction(1, n)] * n for _ in vectors]
    while True:
        open_ = [j for j, row in enumerate(x) if max(row) < 1]
        if len(open_) <= n * n:
            break
        use = open_[:n * n + 1]
        names = [(j, k) for j in use for k in range(n) if x[j][k]]
        rows = [[int(j == a) for a, _ in names] for j in use]
        rows += [[vectors[a][i] if b == k else 0 for a, b in names] for i in range(n) for k in range(n)]
        d = kernel_vector(rows, len(names))
        step = min(x[j][k] / -e for (j, k), e in zip(names, d) if e < 0)
        for (j, k), e in zip(names, d):
            x[j][k] += step * e
            assert x[j][k] >= 0
    return [max(range(n), key=lambda k: row[k]) for row in x]


def check_random_case(n, unit, sigma, delta, others):
    """The proposition on random instances. All values are whole numbers from 0 to unit, sigma and delta are given on this scale."""
    bound = 2 * n * n + 1
    K = -(-n * bound * unit // sigma)
    high = sigma + 2 * n * K * delta
    assert high <= unit and 2 * delta < sigma
    goods = [[rnd.randint(0, unit) for _ in range(n)] for _ in range(others)]
    where = classes(goods, n)
    spread = 0
    for i in range(n):
        sums = [sum(g[i] for g, k in zip(goods, where) if k == b) for b in range(n)]
        spread = max(spread, max(sums) - min(sums))
    assert spread <= 2 * n * n * unit
    for b in range(n):                                      # a good that is worth at least sigma + 2nK delta to everybody
        goods.append([rnd.randint(high, unit) for _ in range(n)])
        where.append(b)
    nominal = [[sum(g[i] for g, k in zip(goods, where) if k == b) for b in range(n)] for i in range(n)]
    for i in range(n):
        for _ in range(K):
            b = min(range(n), key=lambda c: nominal[i][c])
            nominal[i][b] += sigma
            goods.append([rnd.randint(sigma - delta, sigma + delta) if a == i else rnd.randint(0, delta) for a in range(n)])
            where.append(b)
        assert max(nominal[i]) - min(nominal[i]) <= sigma
    for i in range(n):
        parts = [[g[i] for g, k in zip(goods, where) if k == b] for b in range(n)]
        worth = [sum(p) for p in parts]
        assert max(worth) - min(worth) <= high
        assert min(worth) >= max(sum(p) - max(p) for p in parts)
    return spread / unit


def check_random():
    worst, runs = 0, 0
    for n, M, sizes in ((2, 1, (0, 1, 7, 50)), (2, 3, (5, 60)), (3, 1, (10, 40)), (3, 2, (30,))):
        for size in sizes:
            worst = max(worst, check_random_case(n, M, 1, 0, size))
            runs += 1
    for n, sizes in ((2, (0, 3, 40, 60)), (3, (5, 30))):
        unit = 800 * n * 4 * n * (2 * n * n + 1)
        for size in sizes:
            worst = max(worst, check_random_case(n, unit, unit // 4, 100, size))
            runs += 1
    print("ok  Theorem 2: the construction in %d random cases for {0..M} and [0,1], largest difference after the rounding %.2f" % (runs, worst))


if __name__ == "__main__":
    check_instances()
    check_two_agents()
    check_pair_lemma()
    check_random()
    print("CONFIRMED")
