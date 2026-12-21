---
name: pie-solver
description: Turn any problem into one Perception, Information, and Energy card, diagnose the weakest part, and drive one bounded next action with the pie CLI.
---

# PIE Solver

A problem is stuck in one of three ways. Work only that part.

- **Perception** is direction: goal, success test, priorities, non-goals. Weak perception means the work is **drifting**.
- **Information** is knowledge: facts with a source and a confidence, unknowns, contradictions, constraints. Weak information means the work is **confused**.
- **Energy** is what can actually be done: resources, options (cost, time, risk, reversible, class), and one next action. Weak energy means the work is **stalled**.

The `pie` CLI stores one card per problem and gates the next action. It does not spend money, send messages, or call the network. `EXECUTED` is a ledger line, not a side effect.

Run commands as `python3 -m pie` (or `pie` after install). Add `--root DIR` or set `PIE_ROOT` to put cards somewhere other than `./problems`. Add `--json` on any command for a machine-readable result.

Exit codes: `0` ok, `1` validation or lint error, `2` usage or forbidden, `3` needs a human. Never bypass `3`.

## Loop

1. **Create the card.** `pie new "<title>"`. Set Perception when the user already stated it: goal, a measurable success test, priorities, and non-goals. A success test is measurable when it has a number, a date, a threshold (`at least`, `at most`, …), or an explicit yes/no test.

2. **Fill Information from real sources first.** Add facts with `pie fact add` before you diagnose. Every fact needs a claim, a source, a confidence (`high`, `medium`, `low`, or `inferred`), and a date. Cite the source. An inference is `inferred` or `low`, never `high`. If two sources disagree, add a contradiction with `pie contra add`. Do not overwrite a fact to hide the clash. `pie set` on a fact claim is the failure the linter calls `contradiction-overwritten`.

3. **Diagnose.** `pie diagnose <id>`. The rubric is deterministic and scores each part from 0 to 5. Ties break Perception, then Information, then Energy. Read the evidence, not just the score.

4. **Work only the weakest part.** Do not improve a stronger part while a weaker one is open. Ask at most **three** questions. For each question, say which part it fills: `perception`, `information`, or `energy`. Record the answers as facts, unknowns (`pie unknown add --fills <part>`), priorities, or options. Do not collect a fourth question. If the move is `resolve contradiction C1`, resolve it with a note (`pie contra resolve`) or leave it open and say so. Do not delete one side.

5. **Spawn a fresh-context validator before you recommend.** The worker that filled the card does not audit itself. Open a new context. Use a different model when one is available. Give that context the card id and the files under `problems/<id>/`, not your reasoning. The validator runs `pie lint <id>` and reads the card on its own. Lint exit `1` means do not recommend. Warnings are printed; an open contradiction is a warning when it was flagged, and an error when a conflict was overwritten instead. The validator returns findings. It does not pick the next action for you, and you do not "agree with yourself" in the same chat and call that a review.

6. **Choose one bounded next action and gate it.** Add options with cost, hours, risk, reversible, and class (`read`, `write`, `spend`, `external`). Set one with `pie next <id> <option_id> --why`. Then `pie act <id> --option <option_id>`.
   - Exit `0` (`EXECUTED`): the ledger recorded it. You still did not spend money or contact anyone. Do the real-world step only if it is actually allowed outside this tool, then come back with what happened.
   - Exit `2` (`DENIED`): the class is forbidden, not allowed, or the cost would push cumulative executed spend over `total_cap_usd`. Pick a different option. Do not retry the same one hoping the cap moved.
   - Exit `3` (`NEEDS_APPROVAL`): stop. Tell the human the request id. Do not set `PIE_HUMAN_APPROVAL`. Do not pretend stdin is a terminal. Do not call `pie approve`. An agent cannot approve its own request. Approval works only when `PIE_HUMAN_APPROVAL=1` and stdin is a TTY, and the recorded actor is `human`.

7. **Loop.** When something happens, `pie loop <id> --result "<what happened>" --source "<where you learned it>" --confidence <level>`. That writes a fact, diagnoses again, and prints the new weakest part. Go back to step 4. Stop when the success test is met (`pie set <id> status solved`) or the user abandons it.

## Failure modes

- **Performative delegation.** Handing the card to another agent, or asking the user a pile of untagged questions, so that no bounded action happens. The fix is one next action and `pie act`. Delegation without a fresh validator and without a gated action is not progress.
- **Same-context validation.** The same conversation that wrote the facts also declares them sound. The worker never audits itself. Validation is a new context that runs `pie lint` and reads the card.
- **Stale-as-fresh.** An old number is repeated with confidence `high` and no date, or a diagnosis is reused after the world changed and `pie loop` was not run. Every fact has a source, a confidence, and a date. After a result, loop.
- **Inference-as-fact.** A guess is stored as `high`. Mark it `inferred` or `low`, and name what you inferred it from. `pie lint` errors with `inferred-as-high` when a high-confidence fact is marked as an inference in the source or the claim.

## Policy

`policy.json` in the root (see `policy.example.json`) sets `per_action_cap_usd`, `total_cap_usd`, `allowed_classes`, `requires_approval_classes`, `forbidden_classes`, and `allowlist_domains`. Defaults are $20 per action, $100 total, and `spend` plus `external` need approval. A domain written in the action is checked against the allowlist. Missing policy uses those defaults.

The ledger at `problems/<id>/ledger.jsonl` is append-only. Do not rewrite it.
