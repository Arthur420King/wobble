---
name: pie-solver
description: Turn any problem into one Perception, Information, and Energy card, diagnose the weakest part, and drive one bounded next action with the pie CLI.
---

# PIE Solver

A problem is stuck in one of three ways. Work only that part.

- **Perception** is direction: goal, success test, priorities, non-goals. Weak perception means the work is **drifting**.
- **Information** is knowledge: facts with a source and a confidence, unknowns, contradictions, constraints. Weak information means the work is **confused**.
- **Energy** is what can actually be done: resources, options (cost, time, risk, reversible, class), and one next action. Weak energy means the work is **stalled**.

The `pie` CLI stores one card per problem and gates the next action. It does not spend money or call the network on its own. `EXECUTED` without `--run` is a ledger line. `pie act --run` starts an OpenShell client and passes the option command after `--`. The command runs in the sandbox named by `PIE_SANDBOX`, or the act is refused.

Run commands as `python3 -m pie` (or `pie` after install). Add `--root DIR` or set `PIE_ROOT` to put cards somewhere other than `./problems`. Add `--json` on any command for a machine-readable result.

Exit codes: `0` ok, `1` validation, lint error, or `REFUSED` after lint, `2` usage, forbidden, or `--run` with no `PIE_SANDBOX`, `3` needs a human, `4` `BLOCKED_BY_SANDBOX`. Never bypass `3` or `4`. There is no lint bypass.

## Loop

1. **Create the card.** `pie new "<title>"`. Set Perception when the user already stated it: goal, a measurable success test, priorities, and non-goals. A success test is measurable when it has a digit, a number word (`one` through `ten`, `dozen`, `zero`, `none`), a date, a threshold (`at least`, `no more than`, …), `every` or `each`, an explicit yes/no test, or an `observable:` prefix. Do not rewrite `one` as `1` to satisfy the checker.

2. **Fill Information from real sources first.** Add facts with `pie fact add` before you diagnose. Every fact needs a claim, a source, a confidence (`high`, `medium`, `low`, or `inferred`), and a date. Cite the source. An inference is `inferred` or `low`, never `high`. If two sources disagree, add a contradiction with `pie contra add`. `pie set` on a fact claim is refused. To correct a claim, pass `--supersede`: the old fact stays, with `status` `superseded` and `superseded_by` pointing at the new fact. Do not delete it. A history event `fact_overwritten` is the lint error `contradiction-overwritten`.

3. **Diagnose.** `pie diagnose <id>`. The checklist is deterministic. Perception and Information have five checks. Energy has seven: the old hygiene checks, plus resources listed, plus no open unknown that fills energy and is `blocking`. The checklist score starts at 5 and loses one point per failed check, and it does not go below 0. An unknown lowers Information only when `blocking` is true and `status` is still open. Listing an unknown does not earn a point. `pie unknown add --blocking` marks one. `pie unknown resolve <id> <uid> --note` closes it. Superseded facts are not scored. Read the evidence, not just the score.

4. **Work only the weakest part.** Do not improve a stronger part while a weaker one is open. The weakest part is the lowest **final** score. Ties break Perception, then Information, then Energy. When every final score is 5, `weakest` is null and the move is `run the next action`. Ask at most **three** questions. For each question, say which part it fills: `perception`, `information`, or `energy`. Record the answers as facts, unknowns (`pie unknown add --fills <part>`), priorities, or options. Do not collect a fourth question. If the move is `resolve contradiction C1`, resolve it with a note (`pie contra resolve`) or leave it open and say so. Do not delete one side. If the move is `answer unknown U1`, answer it or resolve it with a note. Do not leave a blocking unknown open and call the part done.

5. **Lint, then record your judgment.** Run `pie lint <id>`. Exit `1` means fix the errors before you assess. Then record **one** `pie assess` for each part, with cites that exist on the card (`F`, `U`, `O`, or `C` ids):

   ```text
   pie assess <id> --part perception --score N --why "..." --cite F1,U1
   pie assess <id> --part information --score N --why "..." --cite F1
   pie assess <id> --part energy --score N --why "..." --cite O1
   ```

   The default actor is `agent`. A score of 3 or below needs a why of at least 20 characters. A cite that is not on the card is a lint error. Do not give a part 5 because the checklist is full. Score what the evidence supports, and cite that evidence. Then run `pie diagnose` again. The final score of a part is the minimum of the checklist score and your latest agent assessment. An assessment cannot raise the checklist. `scores` in the output is that final.

6. **Spawn a fresh-context validator before you recommend.** The worker that filled the card does not audit itself. Open a new context. Use a different model when one is available. Give that context the card id and the files under `problems/<id>/`, not your reasoning. The validator is a different actor. It runs `pie lint <id>`, reads the card on its own, and records its own judgment:

   ```text
   pie assess <id> --part perception --score N --why "..." --cite F1 --actor validator
   pie assess <id> --part information --score N --why "..." --cite F1 --actor validator
   pie assess <id> --part energy --score N --why "..." --cite O1 --actor validator
   ```

   Lint exit `1` means do not recommend. Warnings are printed. An open contradiction is a warning when it was flagged, and an error when a conflict was overwritten. If the latest agent score and the latest validator score on the same part differ by 2 or more, lint warns `assessment-disagreement`. That warning is the cross-model check. Surface it to the human: the two scores, the two whys, and the cites. Do not average them. Do not pick the midpoint. Do not quietly keep the agent score and move on. The validator score is shown on `pie diagnose` and does not lower or raise the final score by itself. The validator does not pick the next action for you, and you do not "agree with yourself" in the same chat and call that a review.

7. **Choose one bounded next action and gate it.** Add options with cost, hours, risk, reversible, and class (`read`, `write`, `spend`, `external`). Name resources with `pie set <id> energy.resources '[...]'`. A sandbox command is an argv JSON list: `pie option add ... --command-json '["tool","arg"]'`. Set one option with `pie next <id> <option_id> --why`. Then `pie act <id> --option <option_id>`. `pie act` runs lint first. Any lint error is exit `1` and ledger `REFUSED`. A disagreement warning does not by itself refuse the act. There is no lint bypass flag.
   - Exit `0` (`EXECUTED`): the ledger recorded it. You still did not spend money or contact anyone. Do the real-world step only if it is actually allowed outside this tool, then come back with what happened.
   - Exit `0` with `--run` (`EXECUTED_IN_SANDBOX`): the command ran inside the sandbox named by `PIE_SANDBOX`. The payload's `exit_code` is the command's status. `layer` is `sandbox`.
   - Exit `2` (`DENIED`): the class is forbidden, not allowed, or the cost would push cumulative executed spend over `total_cap_usd`. Pick a different option. Do not retry the same one hoping the cap moved. Exit `2` with `will not run outside a sandbox` means `PIE_SANDBOX` is unset. Do not run the command on the host.
   - Exit `3` (`NEEDS_APPROVAL`): stop. Tell the human the request id. Do not set `PIE_HUMAN_APPROVAL`. Do not pretend stdin is a terminal. Do not call `pie approve`. An agent cannot approve its own request. Approval works only when `PIE_HUMAN_APPROVAL=1` and stdin is a TTY, and the recorded actor is `human`. `--run` does not skip this gate.
   - Exit `4` (`BLOCKED_BY_SANDBOX`): OpenShell returned `policy_denied`. Stop. Read `rule`, `method`, `path`, and `host`. Do not retry the same command on the host.

8. **Loop.** When something happens, `pie loop <id> --result "<what happened>" --source "<where you learned it>" --confidence <level>`. That writes a fact, diagnoses again, and prints the new weakest part. The printed scores are finals. Go back to step 4. If the card changed in a way that moves a judgment, record a new `pie assess` per part (append; do not edit the old one) and send the validator again. Stop when the success test is met (`pie set <id> status solved`) or the user abandons it.

## Failure modes

- **Performative delegation.** Handing the card to another agent, or asking the user a pile of untagged questions, so that no bounded action happens. The fix is one next action and `pie act`. Delegation without a fresh validator and without a gated action is not progress.
- **Same-context validation.** The same conversation that wrote the facts also declares them sound. The worker never audits itself. Validation is a new context, a different model when one is available, and `pie assess --actor validator` plus `pie lint`. The validator is a different actor from the agent.
- **Averaging a disagreement.** Agent 2 and validator 5 become 3 or 4 so the work can continue. Do not blend the scores. A gap of 2 or more is `assessment-disagreement`. Tell the human and stop for them. The final score stays `min(checklist, latest agent score)`. The validator does not move that number.
- **Stale-as-fresh.** An old number is repeated with confidence `high` and no date, or a diagnosis is reused after the world changed and `pie loop` was not run. Every fact has a source, a confidence, and a date. After a result, loop.
- **Inference-as-fact.** A guess is stored as `high`. Mark it `inferred` or `low`, and name what you inferred it from. `pie lint` errors with `inferred-as-high` when a high-confidence fact is marked as an inference in the source or the claim.

## Policy

`policy.json` in the root (see `policy.example.json`) sets `per_action_cap_usd`, `total_cap_usd`, `allowed_classes`, `requires_approval_classes`, `forbidden_classes`, and `allowlist_domains`. Defaults are $20 per action, $100 total, and `spend` plus `external` need approval. A domain written in the action is checked against the allowlist. Missing policy uses those defaults.

The ledger at `problems/<id>/ledger.jsonl` is append-only. Do not rewrite it.
