# Fastest exact 0/1 knapsack solver

Entry for the make.fun competition **0/1 Knapsack Blitz: Fastest Solver Wins**
(`u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`).

`main.py` reads one batch of 0/1 knapsack cases from `/input/<id>.in` and
writes one answer line per case to `/output/<id>.out`. Every answer is the
exact optimum — no heuristics, no approximations.

## Input format

```
T
N W
w1 v1
...
```

First line `T`, then per case a line with `N` (items) and `W` (capacity),
then `N` lines of weight and value. Answers are one maximum total value
per case, in input order.

## Method (chosen per case, cheapest exact one wins)

- **All items fit** (`total weight <= W`): the answer is the sum of values.
- **Capacity DP** when `n * W` is small: `dp[w]` = best value with weight
  `<= w`, updated with C-speed list comprehensions.
- **Value DP** when `n * total value` is small: `dp[v]` = minimum weight
  achieving value `v`.
- **Meet in the middle** when `n <= 32` and both DPs are big: split the
  items in halves, enumerate Pareto-optimal subsets, combine with binary
  search.
- **Pareto-frontier DP** as an exact fallback.

Items heavier than `W` and items of value `0` are dropped first (they can
never be part of an optimum). No item-level dominance pruning is done:
in 0/1 knapsack a lighter, more valuable item can still sit beside a
heavier one in the optimum.

## Run locally

```
python3 main.py <input-file> <output-file>
```

Python 3.13, standard library only, no network.
