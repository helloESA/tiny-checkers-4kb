# Tiny Checkers — a checkers engine in under 4 KB of Python

![make.fun bounty](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)
![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/helloESA/tiny-checkers-4kb/rank.svg)
![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/helloESA/tiny-checkers-4kb/reward.svg)

Entry for [The strongest checkers engine in 4 KB of Python](https://make.fun/bounty/tiny-checkers-01-run-20261201) on make.fun.

`main.py` is the whole engine (4,024 bytes): English draughts with
compulsory captures, played over the make.fun env protocol. Inside:
negamax alpha-beta search with iterative deepening to a fixed node
budget (never a clock, so replays match move for move), quiescence
through capture sequences, a transposition table, and a material +
advancement + centre evaluation. Deterministic — the same position
always gets the same move.

Design notes: pure-Python negamax alpha-beta with iterative
deepening to a fixed node budget, capture quiescence, a transposition
table and a material + advancement + centre evaluation; deterministic.

Run it with `MAKEFUN_ENV_URL` set; Python 3.13, standard library only.
