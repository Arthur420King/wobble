# PIE Solver — build summary (2026-12-21)

## What was built

A stdlib-only Python package and CLI that stores one Problem Card per id under `problems/<id>/card.json`, appends an audit ledger at `problems/<id>/ledger.jsonl`, scores Perception / Information / Energy, lints the card, and gates one action through `policy.json`.

- Package `pie/`: `card.py`, `diagnose.py`, `lint.py`, `policy.py`, `ledger.py`, `cli.py`. Runnable as `python3 -m pie` and as the `pie` console script (`pyproject.toml` entry point `pie`).
- Commands: `new`, `show` (`--md`), `list`, `set`, `fact add`, `unknown add`, `contra add`, `contra resolve`, `option add`, `next`, `diagnose`, `lint`, `act`, `approve`, `loop`, `export`. Global flags `--json`, `--root` / `PIE_ROOT`, `--actor`.
- Exit codes: 0 ok, 1 validation or lint error, 2 usage or `DENIED`, 3 `NEEDS_APPROVAL`.
- OpenClaw skill: `skills/pie-solver/SKILL.md`.
- Three fictional example cards in `examples/`, with the loan card's planted defects documented in `examples/README.md`.
- `universality/problems.jsonl` (20 statements) and a results table left entirely `TODO`.
- `policy.example.json`: $20 per action, $100 total, `spend` and `external` need approval.
- MIT `LICENSE`. No third-party runtime dependencies.

## What was verified

`python3 -m pytest -q` → **64 passed** (0.87s). That run is the last pytest before this summary. It covers create/show/list/set, the three crafted weak cards (perception, information, energy), tie-breaks, every lint error and the open-contradiction warning, act allowed / forbidden / not-allowed / needs-approval / domain / per-action cap, total-budget denial before approval, cumulative and exact budget, approve refused without the env var, approve refused without a TTY even with the env var, approve recorded as `human` when both gates pass, a subprocess with `stdin=DEVNULL` that cannot approve, a subprocess whose stdin is a real PTY that can approve, ledger append-only bytes, export headings, loop re-diagnosis, and the three shipped examples.

Quickstart from `README.md`, run in this repo with `python3 -m pie` (then `problems/` was deleted; it is gitignored):

- `diagnose` printed perception 5, information 5, energy 5, weakest perception, move `run the next action`.
- `lint` printed `ok`, exit 0.
- `act --option O1` printed `EXECUTED O1`, exit 0.
- `loop` added fact F4 and diagnosed again: still 5 / 5 / 5, weakest perception.
- `export` wrote `problems/decide-the-saturday-sample/report.md`.

Examples, copied to `/tmp/pie-demo/problems` and run with `python3 -m pie --root /tmp/pie-demo`:

| card | lint | diagnose | act |
| --- | --- | --- | --- |
| `family-loan-vs-promo` | exit 1. `ERROR O2 next-action-budget`, `WARN O2 next-action-needs-approval`, `WARN C1 open-contradiction` | 5 / 4 / 4, weakest information, move `resolve contradiction C1` | `O2` exit 2 `DENIED` over total budget. `O1` exit 0 `EXECUTED` |
| `bakery-weekend-slump` | exit 0 `ok` | 5 / 5 / 5, weakest perception, move `run the next action` | `O1` exit 0 `EXECUTED` |
| `flaky-test-suite` | exit 0 `ok` | 5 / 5 / 5, weakest perception, move `run the next action` | `O1` exit 0 `EXECUTED`, then `loop` stayed at 5 / 5 / 5 |

`show` and `export` were run on all three in that same session (family `show` was redirected; export printed the report path for each).

The console script was checked in a throwaway venv (`uv venv /tmp/pie-venv && uv pip install -e .`): `/tmp/pie-venv/bin/pie --help` exited 0, and `pie new --json` created a card. It was not installed onto the system `PATH`. System Python is externally managed, so pytest was installed into the user site (`pytest 9.2.0`) rather than with apt.

No push.

## What is not done

- Universality fit results are not filled in. The table is `TODO` on purpose. No clean-fit / strained / failed judgments were invented.
- The CLI does not call a model and does not spawn the fresh-context validator. The skill tells the agent to do that. There is no second process inside `pie lint`.
- `EXECUTED` is a ledger line. The tool never spends money, sends a message, or opens a socket.
- No file locking. Two writers can interleave ledger appends.
- `pie approve` was not typed at an interactive human keyboard. It was tested with a PTY subprocess and with `stdin_is_tty` stubbed. A non-TTY subprocess with `PIE_HUMAN_APPROVAL=1` exits 2 and does not write.
- The program does not compute loan interest. The planted $250 on the family card is caught because it exceeds the budget, not because $250 was compared to a calculated fee.
- Overwriting a fact claim is allowed, then lint fails. The write is not refused.
- Card JSON is rewritten on each edit. Only `ledger.jsonl` is append-only.
- No package publish.

## Decisions I was not sure about

1. **Scores are five binary checks, not a weighted formula.** The spec's "share of facts with source and confidence" is the evidence fraction (`4/4`). The point is awarded only when the share is 1 and there is at least one fact. An empty information section still scores 3 (no inferred-high, no open contradiction, no blocking unknown) and loses the fact-count and sourced points. A card with zero facts is therefore not automatically 0.

2. **Open contradictions are warnings. Overwrites are errors.** Flagging a clash with `pie contra add` is the correct state, so lint prints `WARN open-contradiction` and still exits 0 if nothing else is wrong. `contradiction-overwritten` is an error when card history contains `fact_overwritten` or `contradiction_overwritten` (a `pie set` on a fact claim, or on a contradiction's `a` / `b` / `status`). `pie contra resolve` does not trip it. A hand-edited `card.json` that changes a claim without a history event will not be caught. The family example does not use an overwrite. It fails lint because of the next-action cost.

3. **The family card's two planted defects.** `C1` is the promo end date (2026-08-31 vs 2026-11-30). The wrong number is `O2`'s $250 fee, which is not a sourced fact (`U1` still asks what the fee is) and is over the $100 total cap. Diagnose scores Information and Energy both at 4. The tie breaks to Information, so the single move is `resolve contradiction C1` even though the energy evidence also shows the $250 failure. I followed the stated tie break rather than letting the budget error jump the queue.

4. **`inferred-as-high`.** Confidence `inferred` is honest and is not an error. The error is confidence `high` (or the literal strings `inferred-high` / `high-inferred`) together with an inference mark: the words `inferred`, `inference`, `inferring`, or `infer` in the source, a claim starting with `[inferred]`, or `"inferred": true`. The writer does not block this at `fact add` time; lint and diagnose catch it.

5. **Approval cannot raise the total cap.** Forbidden class, class not in `allowed_classes`, and `spent + cost > total_cap_usd` are `DENIED` (exit 2) before the approval check. `spend`, `external`, cost over the per-action cap, and a domain that is not allowlisted are exit 3. A class that is both forbidden and in `requires_approval_classes` is denied, not sent for approval. Lint treats policy/budget violations as errors and "needs approval" as a warning, so a legal spend next-action can pass lint and still exit 3 at `pie act`.

6. **Domains.** Hosts are taken from `http(s)://` URLs and from bare `name.tld` tokens. A leading `www.` is stripped. A host matches an allowlist entry when it equals that entry or is a subdomain of it. An empty allowlist means every detected domain needs approval. Text with no domain is not affected.

7. **A 5 / 5 / 5 card still names Perception as weakest.** The move is `run the next action` because Perception has no failed check. The bakery and flaky examples do this. The tie rule is applied even when nothing is weak.

8. **`pie act` does not run lint.** The skill says to lint, and to stop on errors, before recommending. The CLI keeps the two commands separate, so the family card can still `EXECUTE` the cheap option `O1` while lint is red on `O2`.

9. **Missing `policy.json` uses the example defaults.** A present file must contain every key. Caps compare in integer cents (`round(dollars * 100)`). Equal to the cap is allowed; one cent over is not.

10. **Successful approval forces actor `human`.** `--actor agent` does not stick. The env var must be exactly `1`. If the action is over the total cap or forbidden by the time a human approves, the ledger gets `DENIED` and not `APPROVED`, so the request can be reconsidered only after the policy or the option changes. A second approve of a settled request exits 1.

11. **`pie loop` defaults confidence to `medium`** when `--confidence` is omitted. It does not auto-act.
