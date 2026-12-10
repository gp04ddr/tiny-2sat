# 2-SAT Sprint Solver

A 2-SAT solver for make.fun's
[The 64-Instance 2-SAT Sprint](https://make.fun/bounty/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb)
bounty ($10, 5 paid places).

## What it does

Reads every `<id>.in` in the input directory — first line `T`, then per
instance `N M` followed by `M` clauses of two non-zero literals — and
writes `<id>.out` with one line per instance, `SAT` or `UNSAT`.

## How it works

The classic linear-time reduction to strong connectivity: each variable
gets two nodes (the literal and its negation), each clause `(a OR b)`
becomes the implications `(not a -> b)` and `(not b -> a)`, and the
formula is satisfiable exactly when no variable shares a strongly
connected component with its negation. Components come from Tarjan's
algorithm in a single iterative pass -- one walk, no reversed graph,
no recursion -- so the running time stays linear and the constant
stays small, which matters because the grade ranks equal scores by
time.

Deterministic — the same input bytes always produce the same output
bytes. No clock, no randomness. Pure Python 3 standard library, and
only `os` is imported, so startup stays short (the grade ranks equal
scores by wall time).

## Run

```sh
python3 main.py            # Python 3.13; reads $MAKEFUN_INPUT_DIR, writes $MAKEFUN_OUTPUT_DIR
```

Local test against the kit's practice set:

```sh
MAKEFUN_INPUT_DIR=<kit>/examples/input MAKEFUN_OUTPUT_DIR=/tmp/2sat-out python3 main.py
```

Practice results (kit scorer, `program/scorer/main.ts`): **100/100,
3/3 cases pass** -- ex1-brief 34/34, p1-practice 33/33, p2-chains
33/33, all three outputs byte-identical to the reference. Two runs
produce byte-identical outputs. Per-case wall time on this machine
(Python 3.12, one run per case file): ex1-brief 29 ms, p1-practice
120 ms, p2-chains 103 ms, against the 750 ms per-case cap.

Correctness was also checked against brute force on 2,000 random
small instances and against an independent Kosaraju implementation
on 300 random medium instances (N up to 300, M up to 3,000): no
differences.
