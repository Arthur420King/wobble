"""Deterministic diagnosis rubric."""

from __future__ import annotations

from pathlib import Path

from pie.card import blank_card, save_card
from pie.diagnose import build_diagnosis, is_measurable, weakest_part
from pie.policy import DEFAULT_POLICY
from tests.support import invoke_json


def _card(problem_id: str) -> dict:
    return blank_card(problem_id, problem_id, "2026-03-20T15:00:00Z")


def _fact(number: int, claim: str, source: str = "fictional source", confidence: str = "high") -> dict:
    return {
        "id": f"F{number}",
        "claim": claim,
        "source": source,
        "confidence": confidence,
        "date": "2026-03-01",
    }


def _option(number: int, action: str, cost: float = 0, klass: str = "read") -> dict:
    return {
        "id": f"O{number}",
        "action": action,
        "cost_usd": cost,
        "time_hours": 1,
        "risk": "low",
        "reversible": True,
        "class": klass,
    }


def _strong_perception(card: dict) -> None:
    card["perception"] = {
        "goal": "Reach a stated bar",
        "success_test": "Score is at least 80 by 2026-04-01",
        "priorities": ["the outcome"],
        "non_goals": ["do not expand scope"],
    }


def _strong_information(card: dict) -> None:
    card["information"]["facts"] = [
        _fact(1, "Checked item 1 counts as 1"),
        _fact(2, "Checked item 2 counts as 2"),
        _fact(3, "Checked item 3 counts as 3"),
    ]


def _strong_energy(card: dict) -> None:
    card["energy"]["resources"] = ["one afternoon"]
    card["energy"]["options"] = [
        _option(1, "Read the notes", klass="read"),
        _option(2, "Write the checklist", klass="write"),
    ]
    card["energy"]["next_action"] = {"option_id": "O1", "why": "Look before editing"}


def test_weak_perception(tmp_path: Path) -> None:
    card = _card("weak-perception")
    _strong_information(card)
    _strong_energy(card)
    save_card(tmp_path, card)
    diagnosis = build_diagnosis(card, DEFAULT_POLICY, 0)
    assert diagnosis["scores"] == {"perception": 0, "information": 5, "energy": 5}
    assert diagnosis["weakest"] == "perception"
    assert diagnosis["move"] == "sharpen the goal"
    code, payload, err = invoke_json(tmp_path, "diagnose", card["id"])
    assert code == 0, err
    assert payload["diagnosis"]["weakest"] == "perception"
    assert payload["diagnosis"]["move"] == "sharpen the goal"
    assert payload["diagnosis"]["scores"] == diagnosis["scores"]


def test_weak_information(tmp_path: Path) -> None:
    card = _card("weak-information")
    _strong_perception(card)
    _strong_energy(card)
    card["information"]["facts"] = [
        _fact(1, "The fee is probably $250", source="inferred from a blog", confidence="high")
    ]
    card["information"]["contradictions"] = [
        {"id": "C1", "a": "F1 guesses $250", "b": "no sourced fee", "status": "open", "note": ""}
    ]
    save_card(tmp_path, card)
    diagnosis = build_diagnosis(card, DEFAULT_POLICY, 0)
    assert diagnosis["scores"]["perception"] == 5
    assert diagnosis["scores"]["energy"] == 5
    assert diagnosis["scores"]["information"] == 2
    assert diagnosis["weakest"] == "information"
    assert diagnosis["move"] == "resolve contradiction C1"
    code, payload, err = invoke_json(tmp_path, "diagnose", card["id"])
    assert code == 0, err
    assert payload["diagnosis"]["weakest"] == "information"
    assert payload["diagnosis"]["move"] == "resolve contradiction C1"


def test_weak_energy(tmp_path: Path) -> None:
    card = _card("weak-energy")
    _strong_perception(card)
    _strong_information(card)
    save_card(tmp_path, card)
    diagnosis = build_diagnosis(card, DEFAULT_POLICY, 0)
    assert diagnosis["scores"] == {"perception": 5, "information": 5, "energy": 0}
    assert diagnosis["weakest"] == "energy"
    assert diagnosis["move"] == "add at least two costed options"
    code, payload, err = invoke_json(tmp_path, "diagnose", card["id"])
    assert code == 0, err
    assert payload["diagnosis"]["move"] == "add at least two costed options"


def test_diagnose_is_deterministic() -> None:
    card = _card("stable")
    _strong_perception(card)
    card["information"]["facts"] = [_fact(1, "Only one fact")]
    card["information"]["contradictions"] = [
        {"id": "C2", "a": "a", "b": "b", "status": "open", "note": ""},
        {"id": "C1", "a": "c", "b": "d", "status": "open", "note": ""},
    ]
    _strong_energy(card)
    first = build_diagnosis(card, DEFAULT_POLICY, 0)
    second = build_diagnosis(card, DEFAULT_POLICY, 0)
    assert first == second
    assert first["move"] == "resolve contradiction C1"


def test_tie_break_all_equal_picks_perception() -> None:
    card = _card("tie-all")
    card["perception"] = {
        "goal": "Have a direction",
        "success_test": "be better",
        "priorities": [],
        "non_goals": [],
    }
    card["information"]["contradictions"] = [
        {"id": "C1", "a": "one", "b": "two", "status": "open", "note": ""}
    ]
    card["energy"]["resources"] = ["one afternoon"]
    card["energy"]["options"] = [_option(1, "Read"), _option(2, "Write", klass="write")]
    diagnosis = build_diagnosis(card, DEFAULT_POLICY, 0)
    assert diagnosis["scores"] == {"perception": 2, "information": 2, "energy": 2}
    assert diagnosis["weakest"] == "perception"
    assert diagnosis["move"] == "make the success test measurable"


def test_tie_break_information_over_energy() -> None:
    card = _card("tie-info")
    _strong_perception(card)
    card["information"]["contradictions"] = [
        {"id": "C1", "a": "one", "b": "two", "status": "open", "note": ""}
    ]
    card["energy"]["resources"] = ["one afternoon"]
    card["energy"]["options"] = [_option(1, "Read"), _option(2, "Write", klass="write")]
    diagnosis = build_diagnosis(card, DEFAULT_POLICY, 0)
    assert diagnosis["scores"]["perception"] == 5
    assert diagnosis["scores"]["information"] == 2
    assert diagnosis["scores"]["energy"] == 2
    assert diagnosis["weakest"] == "information"
    assert diagnosis["move"] == "resolve contradiction C1"


def test_weakest_helper_order() -> None:
    assert weakest_part({"perception": 2, "information": 2, "energy": 2}) == "perception"
    assert weakest_part({"perception": 3, "information": 2, "energy": 2}) == "information"
    assert weakest_part({"perception": 4, "information": 4, "energy": 1}) == "energy"
    assert weakest_part({"perception": 5, "information": 5, "energy": 5}) is None


def test_full_tie_runs_the_next_action() -> None:
    card = _card("full")
    _strong_perception(card)
    _strong_information(card)
    _strong_energy(card)
    diagnosis = build_diagnosis(card, DEFAULT_POLICY, 0)
    assert diagnosis["scores"] == {"perception": 5, "information": 5, "energy": 5}
    assert diagnosis["weakest"] is None
    assert diagnosis["move"] == "run the next action"


def test_superseded_fact_is_excluded_from_score() -> None:
    card = _card("superseded-fact")
    _strong_perception(card)
    _strong_energy(card)
    stale = _fact(3, "The fee is probably 250", source="inferred from a blog", confidence="high")
    stale["status"] = "superseded"
    stale["superseded_by"] = "F4"
    card["information"]["facts"] = [
        _fact(1, "Checked item 1 counts as 1"),
        _fact(2, "Checked item 2 counts as 2"),
        stale,
        _fact(4, "Checked item 4 counts as 4"),
    ]
    diagnosis = build_diagnosis(card, DEFAULT_POLICY, 0)
    assert diagnosis["scores"]["information"] == 5
    evidence = " ".join(diagnosis["evidence"]["information"])
    assert "inferred labelled high" not in evidence
    assert "3 facts" in evidence


def test_measurable_detector() -> None:
    assert is_measurable("Loan balance is $0 before 2026-09-01")
    assert is_measurable("at least the target")
    assert is_measurable("yes/no: did the suite pass")
    assert is_measurable("pass/fail on the checklist")
    assert not is_measurable("be better")
    assert not is_measurable("make it nicer")
    assert not is_measurable("")
    assert not is_measurable("   ")


def test_cli_diagnose_repeats(tmp_path: Path) -> None:
    card = _card("repeat")
    _strong_perception(card)
    _strong_information(card)
    _strong_energy(card)
    save_card(tmp_path, card)
    code, first, err = invoke_json(tmp_path, "diagnose", "repeat")
    assert code == 0, err
    code, second, err = invoke_json(tmp_path, "diagnose", "repeat")
    assert code == 0, err
    assert first["diagnosis"]["scores"] == second["diagnosis"]["scores"]
    assert first["diagnosis"]["evidence"] == second["diagnosis"]["evidence"]
    assert first["diagnosis"]["weakest"] is None
    assert first["diagnosis"]["weakest"] == second["diagnosis"]["weakest"]
    assert first["diagnosis"]["move"] == "run the next action"
    assert first["diagnosis"]["move"] == second["diagnosis"]["move"]
