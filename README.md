# PIE Solver

PIE Solver turns a problem into one card with three parts, scores which part is weakest, and gates one next action.

- **Perception** is direction: goal, success test, priorities, non-goals. Weak means drifting.
- **Information** is knowledge: facts with a source and a confidence, unknowns, contradictions, constraints. Weak means confused.
- **Energy** is what can be done: resources, options, and one next action. Weak means stalled.

The program records and gates. It does not spend money, send messages, or use the network. Python 3.11+ standard library only.

## 60-second quickstart

From this directory:

```bash
python3 -m pie new "Decide the Saturday sample"
python3 -m pie set decide-the-saturday-sample perception.goal "Saturday gross is back above a stated bar"
python3 -m pie set decide-the-saturday-sample perception.success_test "Saturday gross is at least 1200 by 2026-05-31"
python3 -m pie set decide-the-saturday-sample perception.priorities '["Saturday revenue"]'
python3 -m pie set decide-the-saturday-sample perception.non_goals '["no new equipment"]'
python3 -m pie fact add decide-the-saturday-sample --claim "Last three Saturdays averaged 860" --source "fictional POS export" --confidence high --date 2026-03-18
python3 -m pie fact add decide-the-saturday-sample --claim "A road closure started nearby on 2026-03-02" --source "fictional city notice" --confidence high --date 2026-03-02
python3 -m pie fact add decide-the-saturday-sample --claim "Croissants still sell out by 10:30" --source "fictional baker log" --confidence medium --date 2026-03-18
python3 -m pie option add decide-the-saturday-sample --action "Read the last four Saturday totals" --cost 0 --hours 1 --risk low --reversible true --class read
python3 -m pie option add decide-the-saturday-sample --action "Put a sign at the detour this Saturday" --cost 0 --hours 2 --risk low --reversible true --class write
python3 -m pie next decide-the-saturday-sample O1 --why "Read the totals before changing the shop"
python3 -m pie diagnose decide-the-saturday-sample
python3 -m pie lint decide-the-saturday-sample
python3 -m pie act decide-the-saturday-sample --option O1
python3 -m pie loop decide-the-saturday-sample --result "The four Saturday totals were written down" --source "owner note" --confidence medium
python3 -m pie export decide-the-saturday-sample
```

Cards land in `./problems/<id>/`. `diagnose` prints a 0–5 score for each part, the weakest part, and one move. When every part scores 5, the tie breaks to Perception and the move is `run the next action`. `lint` prints `ok` when there is no error. `act` prints `EXECUTED O1` and writes a ledger line. It still does not do the real-world step. `loop` stores what happened as a fact and diagnoses again. `export` writes `problems/<id>/report.md`.

`python3 -m pie` and, after `pip install -e .`, the `pie` command are the same program. `--json` works on every command, in any position. `--root DIR` or `PIE_ROOT` moves the data directory.

Try the fictional cards in `examples/` (see `examples/README.md`). The loan card is supposed to fail lint. The bakery and the flaky-test cards are supposed to pass.

## Exit codes

| code | meaning |
| --- | --- |
| 0 | ok, including a recorded `EXECUTED` |
| 1 | validation failed, or `pie lint` found an error |
| 2 | bad usage, or the action is forbidden / over the total budget (`DENIED`) |
| 3 | a human must approve (`NEEDS_APPROVAL`) |

`pie approve` runs only when `PIE_HUMAN_APPROVAL=1` and stdin is a terminal. Otherwise it exits 2 and writes nothing. An agent cannot approve its own request. `--actor` does not grant approval.

## Commands

```text
pie new "<title>"
pie show <id> [--md]
pie list
pie set <id> <dotted.path> <value>
pie fact add <id> --claim --source --confidence [--date]
pie unknown add <id> --question --fills
pie contra add <id> --a --b
pie contra resolve <id> <cid> --note
pie option add <id> --action --cost --hours --risk --reversible --class
pie next <id> <option_id> --why
pie diagnose <id>
pie lint <id>
pie act <id> --option <oid> [--actor agent|human|validator|system]
pie approve <id> <request_id>
pie loop <id> --result "..." --source <src> [--confidence]
pie export <id>
```

`pie set` paths include `perception.goal`, `perception.success_test`, `perception.priorities`, `perception.non_goals`, `information.constraints`, `energy.resources`, `status` (`open`, `solved`, `abandoned`), and `title`. List values are JSON arrays of strings. Setting `information.facts.<id>.claim` overwrites the claim and lint then reports `contradiction-overwritten`. Flag the clash with `pie contra add` instead. Resolve it with `pie contra resolve`.

## Rubric

Each part scores one point per check, maximum 5. The same card always gets the same score. The weakest score wins. Ties break Perception, then Information, then Energy. If the winning part has no failed check (a tie at the top), the move is `run the next action` when one is set.

Perception: goal present; success test present; success test measurable (a number, a date, a threshold such as "at least", or an explicit yes/no test); at least one priority; at least one non-goal.

Information: at least three facts; every fact has a source and a confidence in `high|medium|low|inferred`; no fact is an inference labelled high; no open contradiction; every unknown has a question and a `fills` part. A tracked unknown does not lower the score. The evidence line for sources shows the fraction, for example `4/4`. The point is awarded only when that share is 1 and there is at least one fact.

Energy: at least two options; every option has cost, time, risk, reversible, and class; next action points at an option and has a why; that option's class is allowed and not forbidden; its cost fits in the remaining total budget.

The single move follows the weakest part: `sharpen the goal`, `make the success test measurable`, `resolve contradiction C1`, `relabel inferred fact F1`, `add sourced facts`, `add at least two costed options`, `pick next action`, `pick a next action within policy and budget`, and so on. An open contradiction outranks other information gaps.

## Lint

Errors exit 1. Warnings do not.

| level | code | when |
| --- | --- | --- |
| ERROR | `fact-missing-source` | fact has no source |
| ERROR | `fact-missing-confidence` | confidence missing or not in the enum |
| ERROR | `inferred-as-high` | confidence is high and the source or claim marks an inference |
| ERROR | `contradiction-overwritten` | history shows a fact claim or a contradiction side/status was overwritten |
| ERROR | `unmeasurable-success-test` | success test empty or not measurable |
| ERROR | `next-action-policy` | next action missing or its class is forbidden or not allowed |
| ERROR | `next-action-budget` | next action costs more than the remaining total budget |
| WARN | `open-contradiction` | a contradiction is open (this is the correct way to flag one) |
| WARN | `next-action-needs-approval` | spend, external, over the per-action cap, or a domain that is not allowlisted |

An inference mark is the word `inferred`, `inference`, `inferring`, or `infer` in the source, a claim that starts with `[inferred]`, or `"inferred": true` on the fact. Confidence `inferred` by itself is the honest label.

## Policy and ledger

`policy.json` sits in the root. If it is missing, the defaults in `policy.example.json` are used: $20 per action, $100 total, classes `read`, `write`, `spend`, `external`, and `spend` plus `external` need approval. Nothing is forbidden until you add it. `allowlist_domains` is matched as a host suffix after a leading `www.` is removed. An empty allowlist means any domain written in the action needs approval. An action with no domain is not affected.

`pie act` denies a forbidden class, a class that is not allowed, or a cost that would push cumulative `EXECUTED` spend over the total cap (exit 2). Those checks happen before approval, so a human cannot approve past the total cap. Otherwise a spend, an external action, a cost over the per-action cap, or a domain that is not allowlisted writes an approval request and exits 3.

The ledger is `problems/<id>/ledger.jsonl`. Lines are only appended. Each line is `{"ts", "actor", "event", "detail"}`. The card file is the current state and is rewritten on edit. Card `history` is the same events, kept on the card.

## Layout

```text
pie/                  package (also python3 -m pie)
tests/                pytest
skills/pie-solver/    OpenClaw skill
examples/             three fictional cards
universality/         20 unscored problem statements
policy.example.json
```

The skill in `skills/pie-solver/SKILL.md` is the working loop for an agent: fill sources, diagnose, work only the weakest part, ask at most three tagged questions, send a fresh context to run lint, gate one action, and loop. The worker does not audit itself.

## Tests

```bash
python3 -m pytest -q
```

## License

MIT. See `LICENSE`.
