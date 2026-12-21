"""Deterministic Perception / Information / Energy rubric.

Perception and Information have five checks. Energy has seven. The checklist
score starts at 5 and loses one point per failed check, and it does not go
below 0. For five checks that is the number of passes. For Energy, an empty
resource list or an open blocking energy unknown can pull a previously
perfect hygiene score down. When every final score is 5, weakest is null and
the move is "run the next action". Otherwise ties break toward Perception,
then Information, then Energy.

The final score of a part is the checklist score, or the minimum of that
score and the latest agent assessment when one exists. A validator assessment
is shown and never changes the final score. Facts with status superseded are
memory and are left out of the score.
"""

from __future__ import annotations

import re
from typing import Any

from pie.card import (
    active_facts,
    assessment_score,
    fact_is_sourced,
    id_sort_key,
    inferred_marked_high,
    latest_assessment,
    next_option,
    option_is_complete,
    unknown_fills,
    unknown_is_blocking,
    unknown_is_resolved,
    unknown_is_well_formed,
)
from pie.ledger import executed_spend, read_events
from pie.policy import load_policy, money, over_total, remaining_usd

PARTS = ("perception", "information", "energy")

_THRESHOLD = re.compile(
    r"\b(at least|at most|no more than|no fewer than|greater than|less than|"
    r"fewer than|or more|or fewer|threshold)\b",
    re.IGNORECASE,
)
_YESNO = re.compile(r"\b(yes/no|yes or no|pass/fail|true or false)\b", re.IGNORECASE)
_NUMBER_WORD = re.compile(
    r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|dozen|zero|none)\b",
    re.IGNORECASE,
)
_EACH = re.compile(r"\b(?:every|each)\b", re.IGNORECASE)
_OBSERVABLE = re.compile(r"^\s*observable\s*:", re.IGNORECASE)
_MEASURABLE_OK = (
    "success_test has a number, number word, date, threshold, every/each, yes/no, or observable: test"
)
_MEASURABLE_BAD = (
    "success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test"
)


def is_measurable(text: str) -> bool:
    """A success test is measurable when a reader can check it without inventing a scale.

    Accepted signals: a digit, a number word from one through ten (plus dozen,
    zero, and none), a date (digits already cover it), a threshold phrase
    (including "at least" and "no more than"), "every" or "each", an explicit
    yes/no test, or an "observable:" prefix.
    """
    if not text or not str(text).strip():
        return False
    body = str(text)
    if re.search(r"\d", body):
        return True
    if _NUMBER_WORD.search(body):
        return True
    if _EACH.search(body):
        return True
    if _THRESHOLD.search(body):
        return True
    if _YESNO.search(body):
        return True
    if _OBSERVABLE.search(body):
        return True
    return False


def weakest_part(scores: dict[str, int]) -> str | None:
    if all(scores.get(name) == 5 for name in PARTS):
        return None
    return min(PARTS, key=lambda name: (scores[name], PARTS.index(name)))


def build_diagnosis(card: dict[str, Any], policy: dict[str, Any], spent_usd: float) -> dict[str, Any]:
    perception_score, perception_evidence = score_perception(card)
    information_score, information_evidence = score_information(card)
    energy_score, energy_evidence = score_energy(card, policy, spent_usd)
    rubric = {
        "perception": perception_score,
        "information": information_score,
        "energy": energy_score,
    }
    judgment, disagreement, validator_disagrees = _judgment(card)
    final = {
        part: _final_score(rubric[part], judgment[part]["agent"])
        for part in PARTS
    }
    weakest = weakest_part(final)
    move = recommend_move(card, policy, spent_usd, weakest, rubric)
    disagreed = [part for part in PARTS if (disagreement.get(part) or 0) >= 2]
    return {
        "scores": dict(final),
        "rubric": rubric,
        "judgment": judgment,
        "final": dict(final),
        "disagreement": disagreement,
        "validator_disagrees": validator_disagrees,
        "assessment_disagreement": disagreed,
        "evidence": {
            "perception": perception_evidence,
            "information": information_evidence,
            "energy": energy_evidence,
        },
        "weakest": weakest,
        "move": move,
    }


def _final_score(rubric_score: int, agent_score: int | None) -> int:
    if agent_score is None:
        return rubric_score
    return min(rubric_score, agent_score)


def _judgment(
    card: dict[str, Any],
) -> tuple[dict[str, dict[str, int | None]], dict[str, int | None], dict[str, bool]]:
    judgment: dict[str, dict[str, int | None]] = {}
    disagreement: dict[str, int | None] = {}
    disagrees: dict[str, bool] = {}
    for part in PARTS:
        agent = assessment_score(latest_assessment(card, part, "agent"))
        validator = assessment_score(latest_assessment(card, part, "validator"))
        judgment[part] = {"agent": agent, "validator": validator}
        if agent is None or validator is None:
            disagreement[part] = None
            disagrees[part] = False
        else:
            gap = abs(agent - validator)
            disagreement[part] = gap
            disagrees[part] = gap > 0
    return judgment, disagreement, disagrees


def score_perception(card: dict[str, Any]) -> tuple[int, list[str]]:
    perception = card["perception"]
    goal = str(perception.get("goal") or "").strip()
    test = str(perception.get("success_test") or "").strip()
    checks = [
        ("goal-present", bool(goal), "goal is set" if goal else "goal is empty"),
        (
            "success-test-present",
            bool(test),
            "success_test is set" if test else "success_test is empty",
        ),
        (
            "success-test-measurable",
            is_measurable(test),
            _MEASURABLE_OK if is_measurable(test) else _MEASURABLE_BAD,
        ),
        (
            "priorities",
            _nonempty(perception.get("priorities")),
            "at least one priority" if _nonempty(perception.get("priorities")) else "no priorities",
        ),
        (
            "non-goals",
            _nonempty(perception.get("non_goals")),
            "at least one non-goal" if _nonempty(perception.get("non_goals")) else "no non-goals",
        ),
    ]
    return _tally(checks)


def score_information(card: dict[str, Any]) -> tuple[int, list[str]]:
    info = card["information"]
    facts = active_facts(card)
    unknowns = [item for item in info.get("unknowns", []) if isinstance(item, dict)]
    contras = [item for item in info.get("contradictions", []) if isinstance(item, dict)]
    sourced = sum(1 for fact in facts if fact_is_sourced(fact))
    open_items = [item for item in contras if item.get("status") != "resolved"]
    inferred = [fact for fact in facts if inferred_marked_high(fact)]
    blocking_open = _open_blocking(unknowns, fills=None)
    checks = [
        (
            "three-facts",
            len(facts) >= 3,
            f"{len(facts)} facts" + ("" if len(facts) >= 3 else " (need at least 3)"),
        ),
        (
            "sourced",
            bool(facts) and sourced == len(facts),
            f"{sourced}/{len(facts)} facts have source and confidence",
        ),
        (
            "no-inferred-high",
            not inferred,
            "no inferred fact is labelled high"
            if not inferred
            else "inferred labelled high: " + ", ".join(str(fact.get("id")) for fact in inferred),
        ),
        (
            "no-open-contradiction",
            not open_items,
            "no open contradictions"
            if not open_items
            else "open contradictions: " + ", ".join(str(item.get("id")) for item in open_items),
        ),
        (
            "no-blocking-unknown",
            not blocking_open,
            "no open blocking unknowns"
            if not blocking_open
            else "open blocking unknowns: " + _id_list(blocking_open),
        ),
    ]
    return _tally(checks)


def score_energy(
    card: dict[str, Any], policy: dict[str, Any], spent_usd: float
) -> tuple[int, list[str]]:
    energy = card["energy"]
    options = [item for item in energy.get("options", []) if isinstance(item, dict)]
    incomplete = [item for item in options if not option_is_complete(item)]
    nxt = energy.get("next_action")
    option = next_option(card)
    why = str(nxt.get("why") or "").strip() if isinstance(nxt, dict) else ""
    next_set = option is not None and bool(why)
    in_policy = option is not None and _class_allowed(option, policy)
    within = option is not None and not over_total(spent_usd, float(option.get("cost_usd") or 0), policy)
    policy_detail = "next action class is allowed"
    if option is None:
        policy_detail = "no next action to check against policy"
    elif not _class_allowed(option, policy):
        policy_detail = f"class {option.get('class')} is outside policy"
    budget_detail = "no next action to check against the budget"
    if option is not None:
        cost = float(option.get("cost_usd") or 0)
        budget_detail = (
            f"cost ${money(cost)} "
            + ("<=" if within else ">")
            + f" remaining ${money(remaining_usd(spent_usd, policy))}"
        )
    has_resources = _nonempty(energy.get("resources"))
    blocking_energy = _open_blocking(
        card.get("information", {}).get("unknowns", []),
        fills="energy",
    )
    checks = [
        (
            "two-options",
            len(options) >= 2,
            f"{len(options)} options" + ("" if len(options) >= 2 else " (need at least 2)"),
        ),
        (
            "options-complete",
            bool(options) and not incomplete,
            "every option has cost, time, risk, reversible, and class"
            if options and not incomplete
            else "incomplete options: " + ", ".join(str(item.get("id")) for item in incomplete)
            if incomplete
            else "no options",
        ),
        (
            "next-set",
            next_set,
            f"next action is {option.get('id')}" if next_set and option else "next action is not set",
        ),
        ("next-in-policy", next_set and in_policy, policy_detail),
        ("next-within-budget", next_set and within, budget_detail),
        (
            "feasibility-resources",
            has_resources,
            "resources are listed" if has_resources else "no resources listed",
        ),
        (
            "no-blocking-energy-unknown",
            not blocking_energy,
            "no open blocking energy unknowns"
            if not blocking_energy
            else "open blocking energy unknowns: " + _id_list(blocking_energy),
        ),
    ]
    return _tally(checks)


def recommend_move(
    card: dict[str, Any],
    policy: dict[str, Any],
    spent_usd: float,
    weakest: str | None,
    rubric: dict[str, int] | None = None,
) -> str:
    if weakest is None:
        return "run the next action"
    move = {
        "perception": perception_move(card),
        "information": information_move(card),
        "energy": energy_move(card, policy, spent_usd),
    }[weakest]
    if move:
        return move
    agent = assessment_score(latest_assessment(card, weakest, "agent"))
    rubric_score = None if rubric is None else rubric.get(weakest)
    if agent is not None and rubric_score is not None and agent < rubric_score:
        return f"address the {weakest} assessment"
    if isinstance(card.get("energy", {}).get("next_action"), dict):
        return "run the next action"
    return "pick next action"


def perception_move(card: dict[str, Any]) -> str | None:
    perception = card["perception"]
    if not str(perception.get("goal") or "").strip():
        return "sharpen the goal"
    if not is_measurable(str(perception.get("success_test") or "")):
        return "make the success test measurable"
    if not _nonempty(perception.get("priorities")):
        return "add at least one priority"
    if not _nonempty(perception.get("non_goals")):
        return "name non-goals"
    return None


def information_move(card: dict[str, Any]) -> str | None:
    info = card["information"]
    facts = active_facts(card)
    open_items = [item for item in info.get("contradictions", []) if item.get("status") != "resolved"]
    if open_items:
        open_items.sort(key=lambda item: id_sort_key(str(item.get("id") or "")))
        return f"resolve contradiction {open_items[0].get('id')}"
    for fact in facts:
        if inferred_marked_high(fact):
            return f"relabel inferred fact {fact.get('id')}"
    for fact in facts:
        if not fact_is_sourced(fact):
            return f"add source and confidence to {fact.get('id')}"
    if len(facts) < 3:
        return "add sourced facts"
    blocking = _open_blocking(info.get("unknowns", []), fills=None)
    if blocking:
        return f"answer unknown {blocking[0].get('id')}"
    for unknown in info.get("unknowns", []):
        if isinstance(unknown, dict) and not unknown_is_well_formed(unknown):
            return f"clarify unknown {unknown.get('id')}"
    return None


def energy_move(card: dict[str, Any], policy: dict[str, Any], spent_usd: float) -> str | None:
    options = card["energy"].get("options", [])
    if len(options) < 2:
        return "add at least two costed options"
    incomplete = [option for option in options if not option_is_complete(option)]
    if incomplete:
        return f"complete option {incomplete[0].get('id')}"
    option = next_option(card)
    nxt = card["energy"].get("next_action")
    why = str(nxt.get("why") or "").strip() if isinstance(nxt, dict) else ""
    if option is None or not why:
        return "pick next action"
    cost = float(option.get("cost_usd") or 0)
    if not _class_allowed(option, policy) or over_total(spent_usd, cost, policy):
        return "pick a next action within policy and budget"
    if not _nonempty(card["energy"].get("resources")):
        return "name the resources"
    blocking = _open_blocking(card.get("information", {}).get("unknowns", []), fills="energy")
    if blocking:
        return f"answer unknown {blocking[0].get('id')}"
    return None


def apply_diagnosis(root: Any, problem_id: str, actor: str) -> dict[str, Any]:
    from pie.card import load_card, record, save_card

    card = load_card(root, problem_id)
    policy = load_policy(root)
    spent = executed_spend(read_events(root, problem_id))
    diagnosis = build_diagnosis(card, policy, spent)
    card["diagnosis"] = diagnosis
    record(
        root,
        card,
        actor,
        "diagnosed",
        {
            "weakest": diagnosis["weakest"],
            "move": diagnosis["move"],
            "scores": diagnosis["scores"],
            "rubric": diagnosis["rubric"],
            "final": diagnosis["final"],
        },
    )
    save_card(root, card)
    return card


def _class_allowed(option: dict[str, Any], policy: dict[str, Any]) -> bool:
    klass = str(option.get("class") or "")
    if klass in policy["forbidden_classes"]:
        return False
    return klass in policy["allowed_classes"]


def _nonempty(items: Any) -> bool:
    return isinstance(items, list) and any(str(item).strip() for item in items)


def _open_blocking(unknowns: Any, fills: str | None) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if not isinstance(unknowns, list):
        return found
    for item in unknowns:
        if not isinstance(item, dict):
            continue
        if not unknown_is_blocking(item) or unknown_is_resolved(item):
            continue
        if fills is not None and unknown_fills(item) != fills:
            continue
        found.append(item)
    found.sort(key=lambda item: id_sort_key(str(item.get("id") or "")))
    return found


def _id_list(items: list[dict[str, Any]]) -> str:
    return ", ".join(str(item.get("id")) for item in items)


def _tally(checks: list[tuple[str, bool, str]]) -> tuple[int, list[str]]:
    """Score is 5 minus the number of failures, floored at 0.

    Five checks make this the same as counting passes. Seven Energy checks
    make each miss, including the two new ones, able to lower a 5.
    """
    evidence: list[str] = []
    failures = 0
    for name, ok, detail in checks:
        mark = "PASS" if ok else "FAIL"
        if not ok:
            failures += 1
        evidence.append(f"{mark} {name}: {detail}")
    return max(0, 5 - failures), evidence
