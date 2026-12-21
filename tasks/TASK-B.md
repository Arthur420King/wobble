# TASK B — universality test (you are acting as an independent LLM judge; be honest, do not flatter the model)
Repo: this directory (pie-solver). Read README.md, pie/ and universality/problems.jsonl. Do NOT edit pie/ or tests/. Do NOT commit. Write ONLY under universality/ (results.md, results.json, cards/). No network. No personal data.
The claim under test: every problem has a meaningful home in three parts: Perception (goal/what matters), Information (what is known/unknown), Energy (what can be done).
For each of the 20 problems in universality/problems.jsonl:
 1. Using the CLI (python3 -m pie --root universality/cards ...), create a card and fill it using ONLY what the problem statement supports. Facts must have source "problem statement" and honest confidence. Anything not stated goes in unknowns, never invented facts. Add 2-3 plausible options with cost/time/risk/class.
 2. Run diagnose and lint; record the output.
 3. Judge each part: CLEAN (natural, non-forced home), STRAINED (needed forcing or lost something important), FAILED (no meaningful home). One or two sentences of reasoning each. Then judge: did diagnose pick a sensible weakest part and move for a human advisor? yes/partly/no with reason.
 4. Include the ill-posed item and any ethical-dilemma item honestly; failures are valuable.
Then write results.md: summary table (20 rows x 3 parts + sensible-move), counts (clean/strained/failed per part), and a section 'Where the model strains' with specific, non-generic observations plus concrete proposed amendments (e.g. missing concepts like values conflict, multi-stakeholder, irreversibility). Also a section 'Limits of this test': the judge is an LLM grading a model built by the same team, so PIE will independently re-judge a random sample of 5. Fill results.json with the structured data. Do not claim universality; report evidence.

