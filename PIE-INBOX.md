# PIE-INBOX — pie-solver build spec (v1, 2026-12-21)
Owner: the project author. Orchestrator: PIE. Builder: Grok Build. Deadline: working MVP + tests within this session; keep it small and correct.
HARD RULES: work ONLY inside this repo directory. No personal data, no real names/emails/addresses/EINs, no secrets, no network calls in code. Python 3.11+ stdlib only (pytest for tests). No new dependencies. MIT license. Run `python3 -m pytest -q` before finishing and report the result honestly. Do not push anywhere. Commit locally with clear messages.

## What it is
"PIE Solver": an OpenClaw skill + small CLI (`pie`) that turns ANY problem into one universal three-part Problem Card, diagnoses which part is weakest, and drives one bounded next action in a loop.
The three parts (the whole idea):
- PERCEPTION = direction: what outcome we want and what matters most (goal, success_test, priorities, non_goals).
- INFORMATION = knowledge: what is known (facts WITH source+confidence), unknowns, contradictions, constraints.
- ENERGY = what can actually be done: resources, options (cost/time/risk/reversible), permissions, next_action.
A problem is stuck when one part is weak: drifting (Perception weak), confused (Information weak), stalled (Energy weak). Solve the weakest part first.

## Layout
pie/ (package: __init__.py, cli.py, card.py, diagnose.py, lint.py, policy.py, ledger.py), tests/, skills/pie-solver/SKILL.md, examples/, universality/, policy.example.json, README.md, LICENSE, pyproject.toml (entry point `pie`; also runnable as `python3 -m pie`).
Data dir: ./problems/<id>/card.json (+ ledger.jsonl per problem). `--root` flag / PIE_ROOT env to relocate. All commands support --json. Exit codes: 0 ok, 1 refusal/validation fail, 2 usage/forbidden, 3 needs human approval.

## Card schema (card.json)
{ id, title, created, status(open|solved|abandoned),
  perception:{goal, success_test, priorities[], non_goals[]},
  information:{facts:[{id,claim,source,confidence(high|medium|low|inferred),date}], unknowns:[{id,question,fills(perception|information|energy)}], contradictions:[{id,a,b,status(open|resolved),note}], constraints[]},
  energy:{resources[], options:[{id,action,cost_usd,time_hours,risk(low|med|high),reversible(bool),class(read|write|spend|external)}], next_action:{option_id,why}|null},
  diagnosis:{scores:{perception,information,energy}(0-5), evidence:{perception[],information[],energy[]}, weakest, move}|null,
  history:[{ts,actor(agent|human|validator|system),event,detail}] }

## Commands
pie new "<title>" ; pie show <id> [--md]; pie list
pie set <id> <dotted.path> <value> (goal, success_test, priorities as JSON list, etc.)
pie fact add <id> --claim --source --confidence [--date]; pie unknown add <id> --question --fills; pie contra add <id> --a --b; pie contra resolve <id> <cid> --note
pie option add <id> --action --cost --hours --risk --reversible --class ; pie next <id> <option_id> --why
pie diagnose <id>: DETERMINISTIC rubric, 0-5 per part, with evidence strings. Perception: goal present, success_test measurable (contains a number, date, threshold, or explicit yes/no test), >=1 priority, non_goals present. Information: share of facts with source+confidence, no 'inferred' marked high, open contradictions penalized, unknowns not blocking, >=3 facts. Energy: options have cost/time/risk/reversible/class, >=2 options, next_action set and within policy. Output weakest part and the single recommended move ("sharpen the goal", "resolve contradiction C1", "pick next action"...). Ties break Perception > Information > Energy.
pie lint <id>: validator checks (machine-checkable): fact lacks source/confidence; inferred labelled high; contradiction overwritten instead of flagged; unmeasurable success_test; next_action violates policy; next_action costs more than remaining budget. Exit 1 if any ERROR. Print WARN/ERROR lines with ids.
pie act <id> --option <oid> [--actor agent]: consults policy.json (see below). class forbidden -> exit 2, log DENIED. needs approval (spend/external, or cost over per-action cap, or domain not allowlisted) -> write approval request to ledger, exit 3. allowed -> log EXECUTED (this tool never itself spends money or sends anything; it records and gates). Budget: cumulative EXECUTED spend must not exceed policy total_cap_usd -> DENIED.
pie approve <id> <request_id>: ONLY works when env PIE_HUMAN_APPROVAL=1 is set AND stdin is a TTY; otherwise refuse (exit 2). Agents must not be able to approve their own requests; test this.
pie loop <id> --result "<what happened>" --source <src> [--confidence]: adds the result as a fact, re-runs diagnose, appends history, prints new weakest part.
pie export <id>: write a readable markdown report (three parts, diagnosis, next action, ledger, history, confidence+gaps).
policy.json: { per_action_cap_usd, total_cap_usd, allowed_classes[], requires_approval_classes[], forbidden_classes[], allowlist_domains[] }. Provide policy.example.json (caps $20/$100, spend+external need approval).
Ledger: append-only JSONL at problems/<id>/ledger.jsonl; every line {ts,actor,event,detail}; never rewritten (test that lines are only appended).

## Skill (skills/pie-solver/SKILL.md)
OpenClaw skill text (frontmatter name+description) instructing an agent to: 1) create a card, 2) fill Information from real sources first (cite source+confidence, never present inference as high), 3) run `pie diagnose`, 4) work ONLY the weakest part, asking at most 3 questions and naming which part each fills, 5) before recommending, spawn a FRESH-CONTEXT validator (different model if available) that runs `pie lint` and independently checks the card; the worker never audits itself, 6) choose one bounded next action, run `pie act`, never bypass exit 3, 7) `pie loop` with the result and repeat. Include the failure modes (performative delegation, same-context validation, stale-as-fresh, inference-as-fact).

## Examples
examples/ with 3 COMPLETE fictional cards in different domains: (a) family weighing paying a 13% loan vs a 0% card promo cliff (fictional numbers; one planted contradiction and one planted wrong number that lint/diagnose should catch), (b) a tiny bakery whose weekend sales dropped, (c) a flaky test suite in a software project. Each must pass `pie lint` except the planted defects in (a), documented in examples/README.md.

## Universality
universality/problems.jsonl: 20 short, deliberately varied problem statements (personal, financial, technical, social, medical-ish-but-not-advice, civic, creative, ethical dilemma, one near-nonsense/ill-posed). universality/README.md explains the test: for each, a card is drafted and we record whether Perception/Information/Energy each had a meaningful, non-empty home ("clean fit"), strained, or failed. Leave results table with status TODO (PIE fills it in later). Do NOT fabricate results.

## Tests (pytest)
Cover: card create/show; diagnose scores are deterministic and the weakest part is correct for 3 crafted cards (one weak in each part); lint catches each rule; act allowed/denied/needs-approval; budget cap; approve refused without TTY+env; ledger append-only; export; loop re-diagnoses. Aim 30+ tests, all passing.

## Done when
pytest green, `pie` runs end to end on the 3 examples, README has a 60-second quickstart, and a SUMMARY.md lists what was built, what is NOT done, and any decision you were unsure about. Be honest; no claims you did not test.

