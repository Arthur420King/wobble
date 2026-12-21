# PIE Solver — build summary (2026-12-21, round 3)

## What changed

Stdlib only. No commit. `universality/results.md` was read and not rewritten.

The measured flaw was that `diagnose` named Perception weakest on 20/20 cards and scored Energy 5 on 20/20, because the checklist rewarded a filled-in form. Two changes address that. The checklist can now fail a card that used to pass, and an agent judgment can lower a checklist score. A validator judgment is stored and shown. It does not move the number.

- **`pie assess`.** `pie assess <id> --part perception|information|energy --score 0-5 --why "..." [--cite F1,U2,O1,C1]`. `--actor` is the existing global flag. This command accepts `agent` (the default) or `validator`. `human` and `system` exit 2. Each call appends `{score, why, cites, actor, ts}` to `card.assessments[part]`. Earlier entries stay. The final score of a part is the checklist score when no agent has assessed, otherwise `min(checklist, latest agent score)`. An agent score cannot raise the checklist. The latest validator score is recorded and printed and does not lower or raise the final. `diagnose` prints rubric, judgment, and final on each part line, and says when the validator disagrees, including the gap. JSON `scores` is the final. `rubric`, `judgment`, `final`, `disagreement`, and `assessment_disagreement` are also stored. Weakest is the lowest final. Ties still break Perception, then Information, then Energy. All finals 5 still means `weakest` null and `run the next action`. If the checklist for that part is already full and the agent score is what made it weakest, the move is `address the <part> assessment`.
- **Assessment lint.** A score of 3 or below with a why shorter than 20 characters is `ERROR assessment-why-short`. A cite that is not an id on the card (facts, including superseded facts, unknowns, options, contradictions) is `ERROR assessment-unknown-cite`. The command still stores the bad cite. Lint reports it. The latest agent score and the latest validator score on the same part, when they differ by 2 or more, are `WARN assessment-disagreement`. A gap of 1 is printed by `diagnose` and does not warn. The warning does not change the final score and does not by itself refuse `pie act`. The skill tells the agent to stop and show the human both judgments instead of averaging them. The program does not call a model. A fresh-context validator is a different actor.
- **Success test.** Measurable now also accepts number words `one` through `ten`, `dozen`, `zero`, and `none`; `every` and `each`; and an `observable:` prefix. `at least` and `no more than` were already thresholds. `eleven`, `someone`, `everyone`, and `nonetheless` do not count.
- **Unknowns.** Optional `blocking` (bool) and `status` `open|resolved`. Missing `blocking` loads as false. Missing `status` loads as open. Only boolean `true` counts as blocking. `pie unknown add --blocking` sets both fields. `pie unknown resolve <id> <uid> --note` sets `resolved` and stores the note. Information's fifth check is now `no-blocking-unknown`: an unknown with `blocking: true` that is not resolved fails it. The old line `unknowns are tracked` is not a scoring reason. A listed unknown does not earn the point. Energy adds `feasibility-resources` (`energy.resources` non-empty) and `no-blocking-energy-unknown` (open, blocking, `fills` energy). An open blocking unknown of any `fills` also fails Information, so a blocking energy unknown lowers both parts.
- **Energy score.** Energy has seven checks. The score starts at 5 and loses one point per failed check, floored at 0. Perception and Information still have five checks, so their score is still the number of passes. One Energy miss leaves a 4. A card with no options still scores 0. Empty resources on an otherwise complete Energy part score 4, and the move is `name the resources` when that part is weakest.
- **Skill.** After lint, the agent records one `pie assess` per part with cites. A fresh context, a different model when one is available, records `pie assess --actor validator`. A gap of 2 or more is shown to the human and is not averaged.

## What a fresh diagnose does to the 20 universality cards

Computed in memory with `build_diagnosis` on the committed cards. Nothing under `universality/` was written.

Information scores did not change. None of the 20 unknowns is `blocking`, so `no-blocking-unknown` passes the way the old check did.

Energy is no longer 5 on every card. Sixteen cards have an empty `resources` list and score 4. Four cards that already named a resource stay at 5: U03 (the script), U07 (the 12 pages), U13 (the rain gauge), U15 (three free hours). U09, the ill-posed sentence, scores Energy 4 rather than 5. Perception is still 0 there, so the move is still `sharpen the goal`.

Number words change three Perception scores. U05 (`one page`) and U12 (`three` requests) go from 4 to 5. U19 (`one number`) goes from 3 to 4. U05 and U12 are the only cards whose weakest part is now Energy, with the move `name the resources`. The other 18 are still weakest on Perception. U16 and U17 stay unmeasurable: "has chosen" and "a written decision exists" are not in the new list. The task did not add those phrases.

No card has an assessment, so final equals rubric on all 20. The judgment layer does not move these cards until someone records `pie assess`.

## Tests that changed because behavior changed

No assertion in the previous suite was rewritten. Fixtures that mean "Energy is complete" now list a resource, because an empty resource list is a failed check:

- `tests/support.py` `fill_energy` sets `energy.resources` to `["one afternoon"]`.
- `tests/test_diagnose.py` `_strong_energy` does the same.
- The two tie-break cards in that file list the same resource, so they still tie on the missing next action rather than on resources.

`tests/test_judgment.py` is new (28 tests). The suite is 110 tests. The previous summary reported 82.

## What was verified

`python3 -m pytest -q` → **110 passed in 3.98s**. That run is the last pytest before this summary. It includes the previous suite and the new judgment, lint, measurability, resource, and blocking-unknown tests.

The 20-card recompute above was a read-only `build_diagnosis` over `universality/cards`. It was not saved and was not written into `results.md`.

No push. No commit.

## What is not done

- `universality/results.md` and `results.json` are the round-2 measurement. They were not regenerated. The committed example diagnoses are also the earlier snapshot. `examples/README.md` says so. A fresh `pie diagnose` on the bakery and flaky cards is still 5 / 5 / 5, because those cards list resources and do not mark unknowns blocking. The family card is still Information 4 and Energy 4.
- The other strains in `results.md` were not built: values tensions, stakeholders, permissions, hazards, measurement disagreements, ill-posed as its own lint code, load versus hours, reversible or high-risk next actions, splitting `external`, dropping the three-fact minimum, or `card.as_of`.
- Marking every important unknown `blocking` is not automatic. A well-formed unknown still does not lower Information until someone sets `blocking` true.
- Energy can still score 5 when resources are non-empty, the options are complete, the next action is inside policy, and no blocking energy unknown is open. U03, U07, U13, and U15 do. The agent assessment is what can lower that 5. The CLI does not invent the assessment.
- A validator disagreement does not change the score and does not refuse `pie act`. Stopping is an instruction in the skill, not a gate in the program.
- The program does not start a second model. `--actor validator` is the cross-model surface. Something else has to be that other context.
- `address the <part> assessment` is the move when the checklist for the weakest part has no failed check and the agent score is lower. It does not quote the why. The why is on the assessment.
- An assessment with a short why or a bad cite stays on the card. A later good assessment does not erase it, so lint keeps failing until the card is edited by hand. The command is append-only on purpose.
- Card replaces are still last-write-wins. Ledger appends are still the lines taken under `flock`.
- No package publish.

## Decisions carried forward

1. **Finals, not the checklist alone, pick the weakest part.** Ties still break Perception, then Information, then Energy. All finals 5 means there is no weakest part.

2. **The validator does not vote in the number.** The latest validator score is shown. The final is `min(checklist, latest agent score)`. Averaging is not implemented.

3. **`assessment-disagreement` is a warning at a gap of 2 or more.** A gap of 1 is visible on `diagnose` and is not a warning. Warnings still do not block `pie act`. Lint errors still do, including a short why on a low score and a cite that is not on the card.

4. **Open contradictions stay warnings.** `contradiction-overwritten` stays an error. Superseded facts stay out of the score and remain valid cites.

5. **A 5 / 5 / 5 card with no agent assessment still has no weakest part.** The move is `run the next action`. Bakery and flaky still land there.

6. **Successful approval still forces actor `human`.** `pie assess` does not accept `human`. Approval and judgment are different commands.

7. **`pie act` still lints first.** There is still no bypass. `EXECUTED` without `--run` is still a ledger line. `--run` still starts only the OpenShell client.
