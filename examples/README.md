# Examples

Three fictional cards. No real people, accounts, or businesses. Copy a directory into `problems/` before you run `pie` (the CLI reads `<root>/problems/<id>/`, and the default root is the current directory).

```bash
mkdir -p problems
cp -a examples/bakery-weekend-slump problems/
python3 -m pie lint bakery-weekend-slump
python3 -m pie diagnose bakery-weekend-slump
python3 -m pie show bakery-weekend-slump
```

Each card was built with the CLI. Timestamps were then set to a fixed fictional clock so the files do not depend on when they were generated. The stored `diagnosis` is the output of an earlier `pie diagnose` under `policy.example.json` (also the default when `policy.json` is absent): $20 per action, $100 total. A fresh `pie diagnose` keeps the same scores on these three cards. They already list resources, and none of their unknowns is `blocking`. The fresh evidence line is `no-blocking-unknown` rather than `unknowns-not-blocking`, and the diagnosis object also carries `rubric`, `judgment`, and `final`.

## family-loan-vs-promo

A household is choosing between paying a 13% installment loan and moving the balance onto a 0% card promo. Two defects are planted. `pie lint` exits 1. The other two examples exit 0.

1. **Open contradiction `C1`.** Fact F2 (fictional card agreement, confidence high) says the 0% promo ends 2026-08-31. Fact F3 (fictional promo mailer, confidence medium) says it ends 2026-11-30. The clash is flagged, not overwritten. `pie diagnose` scores Information 4 and the move is `resolve contradiction C1`. `pie lint` prints `WARN C1 open-contradiction`. An open contradiction is a warning because flagging it is the correct state. `pie set` on a fact claim is refused unless `--supersede` is given. `--supersede` keeps the old fact, marks it `superseded`, and adds a new fact. A history event `fact_overwritten`, or a contradiction side overwritten with `pie set`, is still the error `contradiction-overwritten`.

2. **Wrong number on the chosen next action.** `O2` costs $250 to "pay a fee and transfer the balance." That fee is not a sourced fact. Unknown `U1` still asks what the fee is. $250 is also over the $100 total cap and the $20 per-action cap. `pie lint` prints `ERROR O2 next-action-budget` and `WARN O2 next-action-needs-approval`. `pie diagnose` scores Energy 4 and the energy evidence says `cost $250.00 > remaining $100.00`. Information is also 4, and a tie breaks to Information, so the single move stays `resolve contradiction C1`. `pie act` runs lint first. While that error stands, `pie act --option O2` and `pie act --option O1` are both `REFUSED` (exit 1) and the ledger records `REFUSED` with the error id `next-action-budget`. There is no bypass flag. After `pie next` points at `O1`, the open contradiction is only a warning, `pie act --option O1` is `EXECUTED`, and `pie act --option O2` is `DENIED` (exit 2) for the total budget.

The tool does not recompute interest. For a human reading the card: simple interest on $4,800 at 13% for six months is $312. Nothing in the card claims a different interest figure. The planted wrong number is the $250 fee.

## bakery-weekend-slump

A one-person bakery's Saturday sales fell after a fictional road closure. Four sourced facts, one tracked unknown, two options. The next action is `O1`: stand at the detour with a sample tray, class `write`, cost $15, under both caps. `pie lint` prints `ok` and exits 0. Scores are 5 / 5 / 5, so `weakest` is null and the move is `run the next action`.

## flaky-test-suite

A fictional CI job fails in `test_retry_timeout`, which binds port 8765. The next action is `O1`: read the last 30 logs and tally port collisions, class `read`, cost $0. `pie lint` exits 0. Scores are 5 / 5 / 5, so `weakest` is null and the move is `run the next action`. The code change (`O2`) is on the card and is not the next action.
