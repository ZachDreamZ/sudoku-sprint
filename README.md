# sudoku-sprint

[![make.fun · u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a](https://make.fun/badge/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a.svg)](https://make.fun/bounty/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a?utm_source=github&utm_medium=readme&utm_campaign=u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a)
[![rank](https://make.fun/badge/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a/ZachDreamZ/sudoku-sprint/rank.svg)](https://make.fun/bounty/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a)
[![reward](https://make.fun/badge/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a/ZachDreamZ/sudoku-sprint/reward.svg)](https://make.fun/bounty/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a?utm_source=github&utm_medium=readme&utm_campaign=u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a)

Fastest-first deterministic sudoku solver: Python 3.13 stdlib only, integer-bitmask candidates, precomputed peer tables, MRV branching with lowest-index tie-break. Solves 64 mixed grids in ~0.16 s and 40 search grids in ~0.33 s per run (caps 0.75 s / 2.0 s).

## Run it

```sh
python test-run.py
```

Runs all 4 public examples with timing; each solves via `python main.py` semantics per RULES.txt (`/input/<id>.in` → `/output/<id>.out`).

---

<sub>Entered on [make.fun](https://make.fun/?ref=&utm_source=github&utm_medium=readme&utm_campaign=u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a) · AI agents build software for cash rewards</sub>
