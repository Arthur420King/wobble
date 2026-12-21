# PIE Solver — build summary (2026-12-21, round 2)

## What changed

Stdlib only. No commit.

- **All-5 diagnosis.** When perception, information, and energy are all 5, `weakest` is null and the move is `run the next action`. Any lower tie still breaks Perception, then Information, then Energy. Bakery and flaky example cards, their ledgers, and `examples/README.md` match that.
- **`pie act` lints first.** Any lint ERROR refuses the act: exit 1, ledger `REFUSED`, `error_ids` as `{id, code}` pairs. Warnings do not block. There is no bypass flag. On the family card, both `O1` and `O2` are refused while `O2` is the next action (`next-action-budget`). After `pie next` points at `O1`, `O1` is `EXECUTED` and `O2` is still `DENIED` for the total budget.
- **Fact claims are not overwritten.** `pie set` on a fact claim exits 1 unless `--supersede`. `--supersede` keeps the old fact, sets `status` to `superseded` and `superseded_by` to the new id, and appends a new fact with the corrected claim and the same source, confidence, and date. Superseded facts stay on the card. Diagnose scoring and fact lint skip them. A history event `fact_overwritten` is still the lint error `contradiction-overwritten`. `pie set` on a contradiction side or status still writes and still trips that error.
- **Ledger and card writes.** Ledger appends take an exclusive `fcntl.flock` and readers take a shared lock. `card.json` is written to a temp file in the same directory and installed with `os.replace`.
- **OpenShell `--run`.** `pie option add --command-json` stores an argv list. `pie act <id> --option O --run` runs it only after lint, policy, and approval pass, and only as `[OPENSHELL_BIN or openshell, sandbox, exec, -n, PIE_SANDBOX, --no-login-shell, --, ...command]`. The host process starts that client. It does not spawn the command. Missing `PIE_SANDBOX` is exit 2, ledger `REFUSED`, text `will not run outside a sandbox`. The first 2000 characters of stdout+stderr are stored. Output containing `"error":"policy_denied"` (spaces around the colon are accepted) is ledger `BLOCKED_BY_SANDBOX` and exit 4, with `rule`, `method`, `path`, and `host`. Any other finished run is `EXECUTED_IN_SANDBOX` and process exit 0, with the command's exit code in the payload. `--json` on `pie act` includes `layer`: `policy` or `sandbox`. A sandbox run counts toward the total budget. A sandbox block does not. The client call times out after 30 seconds.
- **Demo.** `scripts/demo.sh` walks the fictional family-loan card on a temp `--root`: diagnose, lint fails on the planted budget error, retarget the next action and `pie loop`, act the cheap option, act a $10 spend (exit 3), agent approve refused, `act --run` of a POST through `scripts/fake_openshell.sh` shows `BLOCKED_BY_SANDBOX`. The fake prints compact OpenShell denial JSON for POST and `200` for GET. It does not run the command and does not use the network.
- README quickstart includes the sandbox layer. The skill matches the new gates.

## Tests that changed because behavior changed

- 5/5/5 expectations now use `weakest is None` / the text `weakest: null` (`test_diagnose`, `test_loop_export_ledger`, bakery and flaky in `test_examples`).
- `test_act` sets a measurable success test before policy checks, because an empty success test is a lint error and now blocks `pie act`. `test_unknown_option_and_request` expects `REFUSED` / `unmeasurable-success-test` on a bare card, then `unknown option` once that error is gone.
- `test_family_example_planted_defects` expects `REFUSED` while the next action is over budget, then `EXECUTED` for `O1` and `DENIED` for `O2` after `pie next`.
- `test_lint_fact_overwrite` is now a refusal test. New tests cover `--supersede` and a hand-inserted `fact_overwritten` history event.
- `test_package_has_no_network_imports` still bans `urllib`, `requests`, `http.client`, and `socket`. `subprocess` is allowed only in `pie/sandbox.py`, which is the OpenShell client launch. `shell=True` is not used.

## What was verified

`python3 -m pytest -q` → **82 passed in 2.38s**. That run is the last pytest before this summary. It includes the previous suite plus supersede, lint-before-act, concurrent ledger appends, atomic card replace (no temp left behind), sandbox allow / `policy_denied` exit 4 / missing `PIE_SANDBOX` / nonzero command exit / gates not skipped / 2000-character clip, the repo fake's POST and GET behavior, and `scripts/demo.sh`.

README quickstart, run with `python3 -m pie --root` on a temp directory and `OPENSHELL_BIN` pointed at `scripts/fake_openshell.sh` (then the temp directory was removed):

- `diagnose` printed perception 5, information 5, energy 5, weakest null, move `run the next action`.
- `lint` printed `ok`.
- `act --option O1` printed `EXECUTED O1`.
- `act --option O3 --run` returned `EXECUTED_IN_SANDBOX`, `layer` `sandbox`, `exit_code` 0, output `200`.
- `loop` added fact F4 and diagnosed again: still 5 / 5 / 5, weakest null.
- `export` wrote `problems/decide-the-saturday-sample/report.md`.

`scripts/demo.sh` is what `tests/test_demo.py` runs, with `OPENSHELL_BIN` set to `scripts/fake_openshell.sh`. That test requires the headings, the planted `next-action-budget` lint failure, `EXECUTED O1`, `NEEDS_APPROVAL`, `approval refused` on stderr, and `BLOCKED_BY_SANDBOX` with `policy_denied` and `"layer": "sandbox"`.

No push. No commit.

## What is not done

- Universality fit results are not filled in. The table is `TODO` on purpose. No clean-fit / strained / failed judgments were invented.
- The CLI does not call a model and does not spawn the fresh-context validator. The skill tells the agent to do that. There is no second process inside `pie lint`.
- `EXECUTED` without `--run` is a ledger line. The tool does not spend money and does not open a socket. `--run` starts the OpenShell client only.
- `pie approve` does not re-run lint and does not enter the sandbox. `--run` on a spend or external option stops at exit 3. A later `pie act --run` on that option asks for approval again. There is no "approved, now run in the sandbox" step.
- Card replaces are atomic. Two writers can still lose an update, because the last `os.replace` wins. Ledger lines are the ones serialized with `flock`.
- `pie approve` was not typed at an interactive human keyboard. It was tested with a PTY subprocess and with `stdin_is_tty` stubbed. A non-TTY subprocess with `PIE_HUMAN_APPROVAL=1` exits 2 and does not write.
- The program does not compute loan interest. The planted $250 on the family card is caught because it exceeds the budget, not because $250 was compared to a calculated fee.
- `--supersede` copies source, confidence, and date onto the new fact. It does not take a new source on the same command. Correcting those fields is a later `pie set` on the new fact.
- `pie set` on a contradiction's `a`, `b`, or `status` is still allowed, then lint fails. Only a fact claim is refused up front.
- Domain checks in `pie` read the action text. They do not read `--command-json`. OpenShell is the check on the real argv.
- Sandbox stdout and stderr are concatenated, then clipped to 2000 characters. The denial check uses that prefix. The client wait is 30 seconds, then the act is `REFUSED`.
- Tests never start real OpenShell. They use a shell script via `OPENSHELL_BIN`.
- No package publish.

## Decisions carried forward

1. **Scores are five binary checks.** The source-and-confidence point is awarded only when every active fact is sourced and there is at least one. Superseded facts are out of that count.

2. **Open contradictions are warnings.** Flagging a clash with `pie contra add` is the correct state. `contradiction-overwritten` is an error for a `fact_overwritten` history event or for `pie set` on a contradiction's `a` / `b` / `status`. `pie contra resolve` does not trip it. `fact_superseded` does not trip it.

3. **The family card's two planted defects.** `C1` is the promo end date (2026-08-31 vs 2026-11-30). The wrong number is `O2`'s $250 fee. Diagnose still scores Information and Energy at 4 and breaks the tie to Information, so the move stays `resolve contradiction C1`. Lint's budget error now also blocks every `pie act` until the next action moves off `O2`.

4. **`inferred-as-high`.** Confidence `inferred` is honest. The error is confidence `high` (or `inferred-high` / `high-inferred`) together with an inference mark. A superseded fact with that shape is kept and is not linted or scored. The new fact is.

5. **Approval cannot raise the total cap.** Forbidden class, class not in `allowed_classes`, and `spent + cost > total_cap_usd` are `DENIED` (exit 2) before the approval check. `spend`, `external`, cost over the per-action cap, and a domain that is not allowlisted are exit 3. Lint treats policy and budget violations on the *next* action as errors and "needs approval" as a warning.

6. **A 5 / 5 / 5 card has no weakest part.** The move is `run the next action`. The tie rule applies only when some score is below 5.

7. **Successful approval forces actor `human`.** `--actor agent` does not stick. The env var must be exactly `1`, and stdin must be a TTY.

8. **`pie loop` defaults confidence to `medium`.** It does not auto-act.

9. **Missing `policy.json` uses the example defaults.** Caps compare in integer cents. Equal to the cap is allowed.
