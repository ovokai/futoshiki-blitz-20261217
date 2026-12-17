# Futoshiki Blitz Solver

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ovokai/futoshiki-blitz-20261217/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ovokai/futoshiki-blitz-20261217/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the [Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) bounty on make.fun.

`main.py` (Python 3, standard library only) reads a batch of Futoshiki
puzzles from `/input/<id>.in` and writes the solved grids to
`/output/<id>.out`. Run by hand with no `/input`, it reads stdin and
writes stdout instead.

## Approach

- Each cell's candidates are a bitmask over values 1..N.
- Queue-driven propagation: a settled cell evicts its value from its
  row and column; every inequality `a < b` trims `a` below `max(b)`
  and `b` above `min(a)`, so bounds travel through empty cells.
- Hidden singles: a value that fits in exactly one cell of a row or
  column forces that cell (found bitwise with once/twice masks),
  rechecked only for rows/columns a shrink actually touched.
- Branching picks the cell with fewest candidates (MRV), values
  ascending, copying the small domain list per guess.

Benchmarked locally against a full-sweep propagation solver and a
plain queue solver on the practice file and on generated
minimal-clue puzzles; the hidden-single version was several times
faster than both. All three public examples reproduce the reference
output byte for byte.
