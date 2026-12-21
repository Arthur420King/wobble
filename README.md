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
export PIE_SANDBOX=pie-quickstart
export OPENSHELL_BIN="$PWD/scripts/fake_openshell.sh"
python3 -m pie option add decide-the-saturday-sample --action "GET the fictional health page" --cost 0 --hours 1 --risk low --reversible true --class read --command-json '["curl","-sS","-X","GET","https://api.example.test/health"]'
python3 -m pie act decide-the-saturday-sample --option O3 --run
python3 -m pie loop decide-the-saturday-sample --result "The four Saturday totals were written down" --source "owner note" --confidence medium
python3 -m pie export decide-the-saturday-sample
```

Cards land in `./problems/<id>/`. `diagnose` prints a 0–5 score for each part, the weakest part, and one move. When every part scores 5, `weakest` is null and the move is `run the next action`. Otherwise the lowest score wins, and ties break Perception, then Information, then Energy. `lint` prints `ok` when there is no error. `act` runs lint first. A lint error refuses the action (exit 1, ledger `REFUSED`). Warnings do not block. `act` without `--run` prints `EXECUTED O1` and writes a ledger line. It does not perform the step. `act --run` performs the option command only inside an OpenShell sandbox, and only after lint, policy, and approval all pass. The quickstart points `OPENSHELL_BIN` at `scripts/fake_openshell.sh` and sets `PIE_SANDBOX`. That fake prints `200` for a GET. A POST prints the OpenShell denial JSON, and `pie` records `BLOCKED_BY_SANDBOX` and exits 4. If `PIE_SANDBOX` is unset, `--run` refuses with exit 2 and the text `will not run outside a sandbox`. `scripts/demo.sh` walks the fictional family-loan card through the same layers. `loop` stores what happened as a fact and diagnoses again. `export` writes `problems/<id>/report.md`.

`python3 -m pie` and, after `pip install -e .`, the `pie` command are the same program. `--json` works on every command, in any position. `--root DIR` or `PIE_ROOT` moves the data directory.

Try the fictional cards in `examples/` (see `examples/README.md`). The loan card is supposed to fail lint. The bakery and the flaky-test cards are supposed to pass.

## Exit codes

| code | meaning |
| --- | --- |
| 0 | ok, including a recorded `EXECUTED` or `EXECUTED_IN_SANDBOX` (the command's own exit code is in the payload) |
| 1 | validation failed, `pie lint` found an error, or `pie act` refused because lint found an error (`REFUSED`) |
| 2 | bad usage, the action is forbidden / over the total budget (`DENIED`), or `--run` was asked with no `PIE_SANDBOX` |
| 3 | a human must approve (`NEEDS_APPROVAL`) |
| 4 | OpenShell denied the command (`BLOCKED_BY_SANDBOX`). `--json` includes `layer` `sandbox` and the denial fields `rule`, `method`, `path`, and `host` |

`pie approve` runs only when `PIE_HUMAN_APPROVAL=1` and stdin is a terminal. Otherwise it exits 2 and writes nothing. An agent cannot approve its own request. `--actor` does not grant approval.

## Commands

```text
pie new "<title>"
pie show <id> [--md]
pie list
pie set <id> <dotted.path> <value> [--supersede]
pie fact add <id> --claim --source --confidence [--date]
pie unknown add <id> --question --fills
pie contra add <id> --a --b
pie contra resolve <id> <cid> --note
pie option add <id> --action --cost --hours --risk --reversible --class [--command-json '[...]']
pie next <id> <option_id> --why
pie diagnose <id>
pie lint <id>
pie act <id> --option <oid> [--run]
pie approve <id> <request_id>
pie loop <id> --result "..." --source <src> [--confidence]
pie export <id>
```

`pie set` paths include `perception.goal`, `perception.success_test`, `perception.priorities`, `perception.non_goals`, `information.constraints`, `energy.resources`, `status` (`open`, `solved`, `abandoned`), and `title`. List values are JSON arrays of strings. Setting `information.facts.<id>.claim` is refused (exit 1) unless `--supersede` is given. `--supersede` keeps the old fact, sets `status` to `superseded` and `superseded_by` to the new fact id, and appends a new fact with the corrected claim and the same source, confidence, and date. Superseded facts stay on the card and are left out of diagnose scoring and out of fact lint. Flag a clash with `pie contra add`. Resolve it with `pie contra resolve`. A history event `fact_overwritten`, or `pie set` on a contradiction's `a`, `b`, or `status`, is still the lint error `contradiction-overwritten`.

## Rubric

Each part scores one point per check, maximum 5. The same card always gets the same score. When every score is 5, `weakest` is null and the move is `run the next action`. Otherwise the lowest score wins. Ties break Perception, then Information, then Energy. Superseded facts are not counted.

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
| ERROR | `contradiction-overwritten` | history shows `fact_overwritten`, or a contradiction side/status was overwritten |
| ERROR | `unmeasurable-success-test` | success test empty or not measurable |
| ERROR | `next-action-policy` | next action missing or its class is forbidden or not allowed |
| ERROR | `next-action-budget` | next action costs more than the remaining total budget |
| WARN | `open-contradiction` | a contradiction is open (this is the correct way to flag one) |
| WARN | `next-action-needs-approval` | spend, external, over the per-action cap, or a domain that is not allowlisted |

An inference mark is the word `inferred`, `inference`, `inferring`, or `infer` in the source, a claim that starts with `[inferred]`, or `"inferred": true` on the fact. Confidence `inferred` by itself is the honest label.

## Policy and ledger

`policy.json` sits in the root. If it is missing, the defaults in `policy.example.json` are used: $20 per action, $100 total, classes `read`, `write`, `spend`, `external`, and `spend` plus `external` need approval. Nothing is forbidden until you add it. `allowlist_domains` is matched as a host suffix after a leading `www.` is removed. An empty allowlist means any domain written in the action needs approval. An action with no domain is not affected.

`pie act` lints the card first. Any lint error refuses the action (exit 1, ledger `REFUSED`, `error_ids` listing each finding's id and code). Warnings do not block, and there is no bypass flag. It then denies a forbidden class, a class that is not allowed, or a cost that would push cumulative `EXECUTED` and `EXECUTED_IN_SANDBOX` spend over the total cap (exit 2). Those checks happen before approval, so a human cannot approve past the total cap. Otherwise a spend, an external action, a cost over the per-action cap, or a domain that is not allowlisted writes an approval request and exits 3. `--run` does not skip any of those gates.

## Sandbox

`--command-json` stores an argv list on the option. `pie act <id> --option <oid> --run` executes that argv only after lint, policy, and approval have passed, and only inside OpenShell:

```text
[OPENSHELL_BIN or openshell, sandbox, exec, -n, PIE_SANDBOX, --no-login-shell, --, ...command]
```

The host process starts the OpenShell client. It does not spawn the command itself. `PIE_SANDBOX` must be set or the command is refused (exit 2, ledger `REFUSED`, `will not run outside a sandbox`). The ledger stores the command exit code and the first 2000 characters of stdout plus stderr. Output containing `"error":"policy_denied"` (spaces around the colon are accepted too) is `BLOCKED_BY_SANDBOX` with the parsed `rule`, `method`, `path`, and `host`, and the process exits 4. Any other finished run is `EXECUTED_IN_SANDBOX`. `pie` then exits 0 and reports the command's exit code in the payload, including when that code is nonzero. `--json` on `pie act` includes `layer`: `policy` for lint, deny, approval, and a ledger-only `EXECUTED`; `sandbox` for `--run`.

`pie approve` records the human decision and a ledger `EXECUTED`. It does not enter the sandbox. `--run` on an option that needs approval stops at exit 3 and does not start OpenShell. A later `pie act --run` on that same option asks for approval again, because approval is checked on the option, not on a previous request. Domain checks in `pie` read the action text. OpenShell checks the real command.

The ledger is `problems/<id>/ledger.jsonl`. Lines are only appended, under an exclusive `fcntl.flock`, so concurrent appends do not lose or interleave lines. Each line is `{"ts", "actor", "event", "detail"}`. `card.json` is the current state. Each write goes to a temp file in the same directory and then `os.replace`, so a reader does not see a partial card. Card `history` is the same events, kept on the card.

## Layout

```text
pie/                  package (also python3 -m pie)
tests/                pytest
skills/pie-solver/    OpenClaw skill
examples/             three fictional cards
scripts/              demo.sh and fake_openshell.sh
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
