# Futoshiki Blitz — Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/atu098/futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/atu098/futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A pure-standard-library Python program that solves batches of Futoshiki
puzzles (N = 4..8, up to 32 per file): each grid is a Latin square
respecting the given numbers and every inequality clue.

It keeps each cell's candidates as a bitmask and propagates with a
work queue — singletons clear their row/column peers, and for `a < b`
the bounds travel through empty cells (`a` below `b`'s maximum, `b`
above `a`'s minimum). Rows/columns are then scanned for hidden
singles, only in units a shrink touched. Branching picks the cell
minimising candidates/(1+activity), where activity grows for cells
involved in contradictions and failed guesses; if a search ever
passes 2500 nodes it restarts from root probing (dropping candidates
whose trial propagation contradicts).

## Run

```bash
python3 -P -s main.py
```

Reads the only file in `MAKEFUN_INPUT_DIR` (else `/input`) and writes
the solved grids to the same stem with `.out` in `MAKEFUN_OUTPUT_DIR`
(else `/output`). With no input directory present it reads stdin and
writes stdout, for local checks.
