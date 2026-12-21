"""Deterministic Perception / Information / Energy rubric.

Each part scores 0 to 5, one point per check. When every score is 5, weakest
is null and the move is "run the next action". Otherwise ties break toward
Perception, then Information, then Energy. The same card and policy always
produce the same scores, evidence, weakest part, and move. Facts with
status superseded are memory and are left out of the score.
"""

from __future__ import annotations

import re
from typing import Any

from pie.card import (
    active_facts,
    fact_is_sourced,
    id_sort_key,
    inferred_marked_high,
    next_option,
    option_is_complete,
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


def is_measurable(text: str) -> bool:
    """A success test is measurable when it has a number, date, threshold, or yes/no test."""
    if not text or not str(text).strip():
        return False
    body = str(text)
    if re.search(r"\d", body):
        return True
    if _THRESHOLD.search(body):
        return True
    if _YESNO.search(body):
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
    scores = {
        "perception": perception_score,
        "information": information_score,
        "energy": energy_score,
    }
    weakest = weakest_part(scores)
    move = recommend_move(card, policy, spent_usd, weakest)
    return {
        "scores": scores,
        "evidence": {
            "perception": perception_evidence,
            "information": information_evidence,
            "energy": energy_evidence,
        },
        "weakest": weakest,
        "move": move,
    }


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
            "success_test has a number, date, threshold, or yes/no test"
            if is_measurable(test)
            else "success_test has no number, date, threshold, or yes/no test",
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
    blocking = [item for item in unknowns if not unknown_is_well_formed(item)]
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
            "unknowns-not-blocking",
            not blocking,
            "unknowns are tracked"
            if unknowns and not blocking
            else "no blocking unknowns"
            if not blocking
            else "blocking unknowns: " + ", ".join(str(item.get("id")) for item in blocking),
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
    ]
    return _tally(checks)


def recommend_move(
    card: dict[str, Any], policy: dict[str, Any], spent_usd: float, weakest: str | None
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
    for unknown in info.get("unknowns", []):
        if not unknown_is_well_formed(unknown):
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


def _tally(checks: list[tuple[str, bool, str]]) -> tuple[int, list[str]]:
    evidence: list[str] = []
    score = 0
    for name, ok, detail in checks:
        mark = "PASS" if ok else "FAIL"
        if ok:
            score += 1
        evidence.append(f"{mark} {name}: {detail}")
    return score, evidence
