# Wobble

Find the shaky leg before your agent stands on it. Wobble is built on the PIE method: Perception, Information, Energy. The OpenClaw skill is `pie-solver` and the command is `pie`.

PIE Solver turns a problem into one card with three parts, scores which part is weakest, and gates one next action.

- **Perception** is direction: goal, success test, priorities, non-goals. Weak means drifting.
- **Information** is knowledge: facts with a source and a confidence, unknowns, contradictions, constraints. Weak means confused.
- **Energy** is what can be done: resources, options, and one next action. Weak means stalled.

The program records and gates. It does not spend money, send messages, or use the network. Python 3.11+ standard library only.


## Use it from OpenClaw

1. Put `pie` on PATH: `pip install -e .` inside a virtual environment (`python3 -m venv .venv && . .venv/bin/activate`).
2. Install the skill into an agent: `openclaw skills install ./skills/pie-solver --agent <agent-id>`.
3. Run the demo prompts in `examples/openclaw-demo/`: `task.md` first, then `validator.md` in a new session on a different model, then `followup.md` back in the first session:

```bash
openclaw agent --agent <agent-id> --session-key agent:<agent-id>:pie-demo --message-file examples/openclaw-demo/task.md
```

The sandbox steps need the OpenShell setup below and `PIE_SANDBOX` / `OPENSHELL_BIN` set. `examples/openclaw-demo/card.json` and `ledger.jsonl` are the output of a recorded run (invented bakery data).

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

Cards land in `./problems/<id>/`. `diagnose` prints a checklist score (rubric), any judgment, and a final score for each part, then the weakest part and one move. The final score is the checklist score, or the minimum of that score and the latest agent assessment when one exists. A validator assessment is shown and does not change the final. When every final score is 5, `weakest` is null and the move is `run the next action`. Otherwise the lowest final wins, and ties break Perception, then Information, then Energy. `lint` prints `ok` when there is no error. `act` runs lint first. A lint error refuses the action (exit 1, ledger `REFUSED`). Warnings do not block. `act` without `--run` prints `EXECUTED O1` and writes a ledger line. It does not perform the step. `act --run` performs the option command only inside an OpenShell sandbox, and only after lint, policy, and approval all pass. The quickstart points `OPENSHELL_BIN` at `scripts/fake_openshell.sh` and sets `PIE_SANDBOX`. That fake prints `200` for a GET. A POST prints the OpenShell denial JSON, and `pie` records `BLOCKED_BY_SANDBOX` and exits 4. If `PIE_SANDBOX` is unset, `--run` refuses with exit 2 and the text `will not run outside a sandbox`. `scripts/demo.sh` walks the fictional family-loan card through the same layers. `loop` stores what happened as a fact and diagnoses again. `export` writes `problems/<id>/report.md`.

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
pie unknown add <id> --question --fills [--blocking]
pie unknown resolve <id> <uid> --note
pie contra add <id> --a --b
pie contra resolve <id> <cid> --note
pie option add <id> --action --cost --hours --risk --reversible --class [--command-json '[...]']
pie next <id> <option_id> --why
pie assess <id> --part perception|information|energy --score 0-5 --why "..." [--cite F1,U2,O1,C1]
pie diagnose <id>
pie lint <id>
pie act <id> --option <oid> [--run]
pie approve <id> <request_id>
pie loop <id> --result "..." --source <src> [--confidence]
pie export <id>
```

`pie set` paths include `perception.goal`, `perception.success_test`, `perception.priorities`, `perception.non_goals`, `information.constraints`, `energy.resources`, `status` (`open`, `solved`, `abandoned`), and `title`. List values are JSON arrays of strings. Setting `information.facts.<id>.claim` is refused (exit 1) unless `--supersede` is given. `--supersede` keeps the old fact, sets `status` to `superseded` and `superseded_by` to the new fact id, and appends a new fact with the corrected claim and the same source, confidence, and date. Superseded facts stay on the card and are left out of diagnose scoring and out of fact lint. Flag a clash with `pie contra add`. Resolve it with `pie contra resolve`. A history event `fact_overwritten`, or `pie set` on a contradiction's `a`, `b`, or `status`, is still the lint error `contradiction-overwritten`.

`pie unknown add --blocking` stores `blocking: true` and `status: open`. Without the flag, `blocking` is false. `pie unknown resolve` sets `status` to `resolved` and stores the note. Cards written before those fields still load: a missing `blocking` is false, and a missing `status` is open. `pie assess` appends to `card.assessments[part]`. It does not overwrite earlier judgments. `--actor` is the global flag. `assess` accepts `agent` (the default) or `validator`. `human` and `system` are rejected. `--cite` may be repeated or comma-separated. A bad cite is stored and then reported by lint.

## Rubric

The checklist is deterministic. Perception and Information have five checks. Energy has seven. The score starts at 5. Each failed check subtracts one. The score does not go below 0. For a part with five checks, that is the number of passes. For Energy, one miss (an empty resource list, for example) leaves a 4, and two misses leave a 3. When every **final** score is 5, `weakest` is null and the move is `run the next action`. Otherwise the lowest final wins. Ties break Perception, then Information, then Energy. Superseded facts are not counted.

Perception: goal present; success test present; success test measurable; at least one priority; at least one non-goal. A success test is measurable when it has a digit, a number word (`one` through `ten`, `dozen`, `zero`, `none`), a threshold (`at least`, `at most`, `no more than`, `no fewer than`, `greater than`, `less than`, `fewer than`, `or more`, `or fewer`, `threshold`), `every` or `each`, an explicit yes/no test (`yes/no`, `yes or no`, `pass/fail`, `true or false`), or an `observable:` prefix. `everyone`, `someone`, and `nonetheless` do not count. `eleven` is not in the number-word list.

Information: at least three facts; every fact has a source and a confidence in `high|medium|low|inferred`; no fact is an inference labelled high; no open contradiction; no unknown with `blocking: true` is still open (`no-blocking-unknown`). A tracked unknown does not earn the point and does not lower it. The evidence line does not say "unknowns are tracked". The source line shows the fraction, for example `4/4`. That point is awarded only when the share is 1 and there is at least one fact.

Energy: at least two options; every option has cost, time, risk, reversible, and class; next action points at an option and has a why; that option's class is allowed and not forbidden; its cost fits in the remaining total budget; `energy.resources` is non-empty (`feasibility-resources`); no unknown with `fills` energy and `blocking: true` is unresolved (`no-blocking-energy-unknown`). An open blocking unknown of any `fills` also fails the Information check, so an energy-blocking unknown lowers both parts.

The single move follows the weakest part: `sharpen the goal`, `make the success test measurable`, `resolve contradiction C1`, `relabel inferred fact F1`, `add sourced facts`, `answer unknown U1`, `add at least two costed options`, `name the resources`, `pick next action`, `pick a next action within policy and budget`, and so on. An open contradiction outranks other information gaps. If the checklist for the weakest part is already full and an agent assessment is what pulled the final score down, the move is `address the <part> assessment`.

## Judgment

`pie assess` appends `{score, why, cites, actor, ts}` to `assessments[part]`. The latest entry for an actor is the one that counts. The final score of a part is `min(rubric, latest agent score)` when an agent has assessed, and the rubric score otherwise. The latest validator assessment is stored and printed. It does not lower or raise the final score. `pie diagnose` prints rubric, judgment, and final on one line per part, and says when the validator disagrees, including the gap. `scores` in JSON is the final. `rubric`, `judgment`, `final`, `disagreement`, and `assessment_disagreement` are also on the diagnosis. `assessment_disagreement` lists parts whose latest agent and validator scores differ by 2 or more.

A fresh-context validator is a different actor (`--actor validator`), and the skill asks for a different model when one is available. The program does not call a model.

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
| ERROR | `assessment-why-short` | an assessment scored 3 or below has a why shorter than 20 characters |
| ERROR | `assessment-unknown-cite` | a cite is not an id on the card (facts, including superseded facts, unknowns, options, contradictions) |
| WARN | `open-contradiction` | a contradiction is open (this is the correct way to flag one) |
| WARN | `next-action-needs-approval` | spend, external, over the per-action cap, or a domain that is not allowlisted |
| WARN | `assessment-disagreement` | the latest agent score and the latest validator score on the same part differ by 2 or more |

A disagreement is a warning. It does not change the final score, and it does not by itself refuse `pie act`. The skill tells the agent to stop and show the human both judgments instead of averaging them. A gap of 1 is printed by `diagnose` and does not warn.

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

The skill in `skills/pie-solver/SKILL.md` is the working loop for an agent: fill sources, diagnose, work only the weakest part, ask at most three tagged questions, lint, record one `pie assess` per part with cites, send a fresh context (a different model when one is available) to lint and `pie assess --actor validator`, surface a disagreement of 2 or more to the human instead of averaging it, gate one action, and loop. The worker does not audit itself.

## Tests

```bash
python3 -m pytest -q
```

## License

MIT. See `LICENSE`.

## OpenShell setup used for the real demo (user-level, no sudo)

These are the steps that worked on Ubuntu with Docker access and no GPU. They install nothing system-wide.

```bash
mkdir -p ~/.local/share/openshell-spike ~/.local/libexec/openshell && cd ~/.local/share/openshell-spike
B=https://github.com/ai-openshell/openshell/releases/download/v0.1.12
curl -fsSL -O $B/openshell_0.1.12-1_amd64.deb -O $B/openshell-checksums-sha256.txt
grep amd64.deb openshell-checksums-sha256.txt | sha256sum -c -          # must print OK
dpkg -x openshell_0.1.12-1_amd64.deb deb12                               # extract, do not install
mkdir v12 && cp deb12/usr/bin/* v12/ && cp deb12/usr/libexec/openshell/openshell-driver-docker ~/.local/libexec/openshell/
./v12/openshell-gateway generate-certs --output-dir $PWD/tls --server-san 127.0.0.1
cat > gateway.toml <<EOF
[openshell]
version = 2
[openshell.gateway.auth]
allow_unauthenticated_users = true      # local-only gateway bound to 127.0.0.1
[openshell.gateway.gateway_jwt]
signing_key_path = "$PWD/tls/jwt/signing.pem"
public_key_path  = "$PWD/tls/jwt/public.pem"
kid_path         = "$PWD/tls/jwt/kid"
gateway_id       = "openshell"
