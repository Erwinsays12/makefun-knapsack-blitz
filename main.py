"""Fastest exact 0/1 knapsack solver.

Reads one batch from /input/<id>.in (the only file in /input) and writes
one answer line per case to /output/<id>.out.  Standard input is closed
and standard output is not read, so all I/O is through those files.
For local testing: `python3 main.py <input> <output>`.

Per case the cheapest exact method is picked:

* every usable item fits  -> sum of values (no DP at all);
* capacity DP             -> when n * W is small;
* value DP                -> when n * total-value is small;
* meet in the middle       -> when n <= 32 and both DPs are big;
* Pareto-frontier DP       -> exact fallback (unreachable on inputs
                              that meet the four bounds the rules state).

Usable items are used as-is: no item-level dominance pruning is done,
because in 0/1 knapsack a lighter, more valuable item can still sit
beside a heavier one in the optimum (e.g. (4,40) and (6,30) with W=10
give 70 together).  Only subset-level Pareto pruning is valid, and
that is used inside meet-in-the-middle, where subsets are alternatives.
The DPs themselves run on C-speed list operations (map + slice
assignment) instead of Python-level inner loops.
"""

import os
import sys
from bisect import bisect_right

INF = 1 << 62


def cap_dp(items, W):
    """Max value with capacity W; dp[w] = best value using weight <= w."""
    dp = [0] * (W + 1)
    for wt, val in items:
        dp[wt:] = [a if a >= b + val else b + val
                   for a, b in zip(dp[wt:], dp[:W + 1 - wt])]
    return dp[W]


def val_dp(items, W, vtot):
    """Min weight for each value; answer is the largest value with weight <= W."""
    dp = [INF] * (vtot + 1)
    dp[0] = 0
    for wt, val in items:
        dp[val:] = [a if a <= b + wt else b + wt
                    for a, b in zip(dp[val:], dp[:vtot + 1 - val])]
    for v in range(vtot, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _subsets(part, W):
    """All Pareto-optimal (weight, value) pairs of subsets of part."""
    res = [(0, 0)]
    for wt, val in part:
        res += [(w + wt, v + val) for w, v in res if w + wt <= W]
    res.sort()
    pruned = []
    best = -1
    for w, v in res:
        if v > best:
            pruned.append((w, v))
            best = v
    return pruned


def mitm(items, W):
    """Meet in the middle: split in halves, combine via binary search."""
    half = len(items) // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    rw = [w for w, _ in right]
    rv = [v for _, v in right]
    best = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > best:
                best = tot
    return best


def frontier(items, W):
    """Pareto-frontier DP: exact fallback for any case.

    Pairs are kept sorted by weight with strictly increasing values,
    and at most one pair per weight (the best value for it), so the
    frontier holds at most min(W, total value) + 1 pairs.
    """
    pairs = [(0, 0)]
    for wt, val in items:
        cand = [(w + wt, v + val) for w, v in pairs if w + wt <= W]
        merged = sorted(pairs + cand)
        pruned = []
        best = -1
        prev_w = -1
        for w, v in merged:
            if w == prev_w:
                # same weight as the previous pair: only the largest
                # value survives (sorted order puts it last)
                pruned[-1] = (w, v)
                best = v
            elif v > best:
                pruned.append((w, v))
                best = v
                prev_w = w
        pairs = pruned
    return pairs[-1][1] if pairs else 0


def solve_case(items, total_w, total_v, W):
    """items: usable (weight <= W, value > 0) items of one case."""
    if total_w <= W:
        return total_v
    n = len(items)
    if n == 1:
        return items[0][1]
    if n == 2:
        (w1, v1), (w2, v2) = items
        return v1 + v2 if w1 + w2 <= W else (v1 if v1 >= v2 else v2)
    cap_cost = n * W
    val_cost = n * total_v
    if n <= 32:
        mitm_cost = (1 << (n // 2)) * 8
        if mitm_cost <= cap_cost and mitm_cost <= val_cost:
            return mitm(items, W)
    if cap_cost <= val_cost:
        if cap_cost <= 4000000:
            return cap_dp(items, W)
    elif val_cost <= 4000000:
        return val_dp(items, W, total_v)
    return frontier(items, W)


def main():
    if len(sys.argv) > 2:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        names = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
        in_path = "/input/" + names[0]
        out_path = "/output/" + names[0][:-3] + ".out"
        os.makedirs("/output", exist_ok=True)
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    p = 0
    t = nums[p]
    p += 1
    out = []
    for _ in range(t):
        n_in = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        total_w = 0
        total_v = 0
        for _ in range(n_in):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v:
                items.append((w, v))
                total_w += w
                total_v += v
        out.append(str(solve_case(items, total_w, total_v, W)))
    with open(out_path, "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main()
