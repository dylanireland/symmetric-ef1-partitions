#!/usr/bin/env python3
"""Checks the statements of the paper "Symmetric EF1 partitions: uniqueness and random instances" on small cases.

An instance is a table of whole numbers: v[i][g] is the value of good g for agent i, and values are added up.
A partition of the goods into as many bundles as there are agents is symEF1 if for every agent i and all bundles A, B

        v_i(A) >= v_i(B) - (the largest value that a good in B has for agent i).

Python 3.8 or later, no packages. The last line is CONFIRMED, or the program stops with an error.
"""
import itertools
import json
import os
import random
import time

START = time.time()


def say(*text):
    print(*text, "[%.1f s]" % (time.time() - START), flush=True)


# ---------------------------------------------------------------- the definition

def total(row, bundle):
    return sum(row[g] for g in bundle)


def rest(row, bundle):
    """Value of the bundle without its best good."""
    return total(row, bundle) - max((row[g] for g in bundle), default=0)


def is_symef1(v, bundles):
    return all(total(row, a) >= rest(row, b) for row in v for a in bundles for b in bundles)


def all_partitions(n, m):
    """Every partition of the goods 0, ..., m-1 into n bundles once. Bundles may be empty."""
    def place(g, bundles):
        if g == m:
            yield tuple(tuple(b) for b in bundles)
            return
        for b in bundles:
            b.append(g)
            yield from place(g + 1, bundles)
            b.pop()
            if not b:            # all empty bundles are alike
                return
    return place(0, [[] for _ in range(n)])


def symef1_partitions(v):
    """The same list as [p for p in all_partitions if is_symef1(v, p)], but it leaves out hopeless branches:
    the rest of a bundle never gets smaller when goods are added, and the value of a bundle can grow at most by the
    value of all goods that are not placed yet."""
    n, m = len(v), len(v[0])
    todo = [[sum(row[g:]) for g in range(m + 1)] for row in v]
    found, bundles = [], [[] for _ in range(n)]
    val = [[0] * n for _ in v]
    top = [[0] * n for _ in v]

    def place(g):
        for i in range(n):
            if min(val[i]) + todo[i][g] < max(a - b for a, b in zip(val[i], top[i])):
                return
        if g == m:
            p = tuple(tuple(b) for b in bundles)
            assert is_symef1(v, p)
            found.append(p)
            return
        for k in range(n):
            new = not bundles[k]
            old = [top[i][k] for i in range(n)]
            for i in range(n):
                val[i][k] += v[i][g]
                top[i][k] = max(top[i][k], v[i][g])
            bundles[k].append(g)
            place(g + 1)
            bundles[k].pop()
            for i in range(n):
                val[i][k] -= v[i][g]
                top[i][k] = old[i]
            if new:
                return
    place(0)
    return found


def distinct_goods(v):
    columns = list(zip(*v))
    return len(set(columns)) == len(columns) and all(any(c) for c in columns)


def same(p, q):
    return {frozenset(b) for b in p if b} == {frozenset(b) for b in q if b}


# ---------------------------------------------------------------- the instances of Section 2

def from_sets(n, sets):
    """Values 0 and 1: a good is given by the set of agents who want it."""
    return [[1 if i in s else 0 for s in sets] for i in range(1, n + 1)]


def zero_one(n, r, choose=None):
    """n + r goods: r pairs of complementary subsets of {1..k} and the sets {1..l} with k <= l <= n (k = r + 1), or for
    r = n just n pairs of complementary subsets of {1..n}. Returns the table and the only symEF1 partition."""
    k = min(r + 1, n)
    halves = [frozenset((1,) + c) for size in range(k - 1) for c in itertools.combinations(range(2, k + 1), size)]
    halves = halves[:r] if choose is None else choose.sample(halves, r)
    assert len(halves) == r
    sets, only = [], []
    for h in halves:
        only.append((len(sets), len(sets) + 1))
        sets += [h, frozenset(range(1, k + 1)) - h]
    if r < n:
        for l in range(k, n + 1):
            only.append((len(sets),))
            sets.append(frozenset(range(1, l + 1)))
    assert len(sets) == n + r and len(only) == n
    return from_sets(n, sets), only


def base(n):
    """The instance to which small goods are added. The first bundle takes all of them."""
    if n == 3:
        return ([[4, 4, 4, 1, 1, 2],
                 [4, 0, 4, 3, 2, 2],
                 [4, 4, 0, 3, 2, 2]], [(0,), (1, 2), (3, 4, 5)])
    everybody = frozenset(range(1, n + 1))
    sets, only = [everybody], [(0,)]
    for j in range(2, n + 1):
        only.append((len(sets), len(sets) + 1))
        sets += [frozenset((1, j)), everybody - {1 if j == 2 else j}]
    return from_sets(n, sets), only


def add_small(v, t):
    """Multiply by 2^t and add t goods that are worth 2^(t-1), ..., 2, 1 to everybody."""
    return [[x << t for x in row] + [1 << (t - 1 - s) for s in range(t)] for row in v]


def check_unique(v, only, brute):
    n, m = len(v), len(v[0])
    assert distinct_goods(v)
    found = symef1_partitions(v)
    assert len(found) == 1 and same(found[0], only), (v, found)
    if brute:
        assert [p for p in all_partitions(n, m) if is_symef1(v, p)] == found


# ---------------------------------------------------------------- two agents: the second partition of Section 3

def second_partition(v):
    """Two agents, at least four goods. Follows the proof and returns two different symEF1 partitions."""
    m = len(v[0])
    odd = m % 2
    dummy = m if odd else None
    rows = [list(row) + [0] * odd for row in v]
    size = m + odd
    order = [sorted(range(size), key=lambda g: (-row[g], g)) for row in rows]
    pairs = [[(o[2 * k], o[2 * k + 1]) for k in range(size // 2)] for o in order]
    if odd:
        assert dummy in pairs[0][-1] and dummy in pairs[1][-1]

    def component(start, edges):
        seen, stack = {start}, [start]
        while stack:
            x = stack.pop()
            for a, b in edges:
                for s, t in ((a, b), (b, a)):
                    if s == x and t not in seen:
                        seen.add(t)
                        stack.append(t)
        return seen

    edges = pairs[0] + pairs[1]
    # proper 2-coloring of every component
    color = {}
    for s in range(size):
        if s not in color:
            color[s], stack = 1, [s]
            while stack:
                x = stack.pop()
                for a, b in edges:
                    for c, d in ((a, b), (b, a)):
                        if c == x:
                            if d not in color:
                                color[d] = -color[x]
                                stack.append(d)
                            assert color[d] == -color[x]

    def bundles(col):
        return tuple(tuple(g for g in range(m) if col[g] == s) for s in (1, -1))

    def flipped(col, part):
        return {g: -c if g in part else c for g, c in col.items()}

    first = bundles(color)
    comp = component(0, edges)
    if len(comp) < size:
        if dummy in comp:
            comp = component(next(g for g in range(size) if g not in comp), edges)
        second, kind = bundles(flipped(color, comp)), "second cycle"
    else:
        last = size // 2 - 1
        P, Q = pairs
        near_q1 = [i for i in range(1, last + 1) if set(P[i]) & set(Q[0])]
        near_p1 = [j for j in range(1, last + 1) if set(Q[j]) & set(P[0])]
        i, j = next((i, j) for i in near_q1 for j in near_p1 if not (odd and i == last and j == last))
        arc = component(P[i][0], [e for k, e in enumerate(P) if k != i] + [e for k, e in enumerate(Q) if k != j])
        c0 = flipped(color, arc)
        assert c0[P[i][0]] == c0[P[i][1]] == c0[Q[j][0]] == c0[Q[j][1]]
        a = (set(Q[j]) & set(P[0])).pop()
        c = (set(P[i]) & set(Q[0])).pop()
        c1, c2 = flipped(c0, {a}), flipped(c0, {c})
        assert c1[P[0][0]] == c1[P[0][1]] and all(c1[x] != c1[y] for x, y in Q)
        assert c2[Q[0][0]] == c2[Q[0][1]] and all(c2[x] != c2[y] for x, y in P)
        good = [(name, bundles(col)) for name, col in (("A1,B1", c1), ("A2,B2", c2), ("A,B", c0)) if is_symef1(v, bundles(col))]
        assert good, v
        kind, second = good[0]
    assert is_symef1(v, first) and is_symef1(v, second) and not same(first, second), v
    return first, second, kind


# ---------------------------------------------------------------- many goods: the construction of Section 4 for {0..M}

def rough_division(goods, n):
    """Some division into n bundles in which the values of two bundles differ by at most 2 n^2 M for every agent. The paper
    gets one from a vertex of a polyhedron. Here every good goes to the bundle where it does the least harm."""
    worth = [[0] * n for _ in range(n)]
    bundles = [[] for _ in range(n)]
    for g in goods:
        def harm(k):
            return sum(sum((worth[i][a] + g[i] * (a == k) - worth[i][b] - g[i] * (b == k)) ** 2
                           for a in range(n) for b in range(a)) for i in range(n))
        k = min(range(n), key=harm)
        bundles[k].append(g)
        for i in range(n):
            worth[i][k] += g[i]
    return bundles, worth


def many_goods(n, M, goods, rng):
    """goods: any vectors in {0..M}^n. Adds n goods that are worth something to everybody and K unit goods for every agent,
    follows the proof, and checks the result with the definition."""
    bundles, worth = rough_division(goods, n)
    assert all(max(row) - min(row) <= 2 * n * n * M for row in worth)
    K = n * M * (2 * n * n + 1)
    for k in range(n):
        g = tuple(rng.randint(1, M) for _ in range(n))
        bundles[k].append(g)
        for i in range(n):
            worth[i][k] += g[i]
    for i in range(n):
        unit = tuple(int(a == i) for a in range(n))
        for _ in range(K):
            k = worth[i].index(min(worth[i]))
            bundles[k].append(unit)
            worth[i][k] += 1
        assert max(worth[i]) - min(worth[i]) <= 1
    numbers = iter(range(10 ** 6))
    partition = [[next(numbers) for _ in b] for b in bundles]
    v = [[g[i] for b in bundles for g in b] for i in range(n)]
    assert is_symef1(v, partition)


# ---------------------------------------------------------------- the checks

def main():
    rng = random.Random(20261224)

    # the definition agrees with the examples of Johnston and Kazachkov (arXiv 2406.13824)
    assert symef1_partitions([[1, 1, 1, 0], [1, 1, 0, 1], [1, 0, 1, 1]]) == []
    assert is_symef1([[1, 2, 3, 4, 5, 6], [1, 2, 4, 3, 5, 6], [1, 2, 4, 5, 3, 6]], [(0, 5), (2, 4), (1, 3)])
    assert symef1_partitions([[4, 2, 3], [4, 3, 2]]) == [((0,), (1, 2))]
    say("Examples 6, 11 and 16 of the source: none, the given partition, exactly one")

    # and so do the shares of random instances that have a symEF1 partition (Table 4 there, values 0 to 10000)
    shares = []
    for n, m, runs, source in ((3, 5, 3000, 78.503), (3, 6, 1000, 98.619), (4, 5, 1000, 23.053), (4, 6, 1000, 25.129)):
        hits = sum(bool(symef1_partitions([[rng.randint(0, 10000) for _ in range(m)] for _ in range(n)])) for _ in range(runs))
        assert abs(hits / runs - source / 100) < 5 * (source / 100 * (1 - source / 100) / runs) ** 0.5
        shares.append("%d agents, %d goods: %.1f%% (source %.1f%%)" % (n, m, 100 * hits / runs, source))
    say("Random instances with a symEF1 partition:", "; ".join(shares))

    # the tables of the paper
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "instances.json")) as f:
        tables = json.load(f)
    for name, item in tables.items():
        v = item["values"]
        n, m = len(v), len(v[0])
        every = list(all_partitions(n, m))
        found = [p for p in every if is_symef1(v, p)]
        assert distinct_goods(v) and len(found) == 1 and same(found[0], item["only"]), name
        letters = "  ".join("{" + ",".join(item["goods"][g] for g in b) + "}" for b in found[0])
        print("  %s: %d agents, %d goods, %d partitions, symEF1: %s" % (name, n, m, len(every), letters))
    say("Tables of the paper: exactly one symEF1 partition each")

    # Theorem 1 (b): exactly one symEF1 partition for n >= 3 and m > n
    for n, top in ((3, 13), (4, 13), (5, 13), (6, 13)):
        for m in range(n + 1, top + 1):
            if m <= 2 * n:
                v, only = zero_one(n, m - n)
                check_unique(v, only, brute=m <= 8)
                if n <= 5:
                    v, only = zero_one(n, m - n, choose=rng)
                    check_unique(v, only, brute=False)
            v, only = base(n)
            t = m - len(v[0])
            if t >= 0:
                check_unique(add_small(v, t), [only[0] + tuple(range(len(v[0]), m))] + only[1:], brute=m <= 8)
        say("Theorem 1 (b): %d agents, %d to %d goods, exactly one symEF1 partition" % (n, n + 1, top))
    v, only = zero_one(2, 1)
    check_unique(v, only, brute=True)

    # instances without a symEF1 partition for every m > n >= 3
    for n, top in ((3, 11), (4, 10), (5, 9)):
        for m in range(n + 1, top + 1):
            v = [[0 if g == i else 1 for g in range(n + 1)] for i in range(n)]
            assert symef1_partitions(add_small(v, m - n - 1)) == []
    say("Example 6 of the source with small goods added: no symEF1 partition")

    # m = n + 1, positive values, for every agent pairwise different
    for n, runs in ((2, 400), (3, 300), (4, 100), (5, 30)):
        for _ in range(runs):
            v = [rng.sample(range(1, 50), n + 1) for _ in range(n)]
            x, y = rng.sample(range(n + 1), 2)
            for i, row in enumerate(v):
                low, want = row.index(min(row)), y if i else x
                row[low], row[want] = row[want], row[low]
            check_unique(v, [(x, y)] + [(g,) for g in range(n + 1) if g not in (x, y)], brute=n <= 3)
    say("Remark on m = n + 1: 830 random instances with 2 to 5 agents")

    # Theorem 1 (a): two agents
    kinds = {}
    number = 0
    for m, top in ((4, 2), (5, 2), (6, 1), (4, 4)):
        for goods in itertools.combinations_with_replacement(itertools.product(range(top + 1), repeat=2), m):
            v = list(zip(*goods))
            first, second, kind = second_partition(v)
            kinds[kind] = kinds.get(kind, 0) + 1
            number += 1
    for _ in range(4000):
        m = rng.randrange(4, 26)
        scale = rng.choice((3, 10, 100, 10 ** 6))
        steep = rng.random() < 0.5
        v = [[rng.randrange(scale) << (rng.randrange(m) if steep else 0) for _ in range(m)] for _ in range(2)]
        kind = second_partition(v)[2]
        kinds[kind] = kinds.get(kind, 0) + 1
        number += 1
    say("Theorem 1 (a): the proof gives two symEF1 partitions in all %d instances with 4 to 25 goods," % number, kinds)
    least = {}
    for m in (3, 4, 5, 6):
        cols = [c for c in itertools.product(range(4), repeat=2) if any(c)]
        least[m] = min(len(symef1_partitions(list(zip(*goods)))) for goods in itertools.combinations(cols, m))
    assert least == {3: 1, 4: 2, 5: 3, 6: 5}, least
    say("Two agents, different goods, values 0 to 3: least numbers of symEF1 partitions", least)

    # Theorem 2: the construction for values in {0..M}
    number = 0
    for n, M, runs in ((2, 1, 40), (2, 2, 40), (2, 3, 40), (3, 1, 30), (3, 2, 20), (4, 1, 10)):
        types = list(itertools.product(range(M + 1), repeat=n))
        for _ in range(runs):
            many_goods(n, M, [rng.choice(types) for _ in range(rng.randrange(80))], rng)
            number += 1
    say("Theorem 2: the construction works in all %d cases tried" % number)
    print("CONFIRMED")


if __name__ == "__main__":
    main()
