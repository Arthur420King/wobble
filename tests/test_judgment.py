"""Judgment layer, blocking unknowns, and the rubric checks that make a score move."""

from __future__ import annotations

import re
from pathlib import Path

from pie.card import blank_card, load_card, save_card
from pie.diagnose import build_diagnosis, is_measurable
from pie.policy import DEFAULT_POLICY
from tests.support import invoke, invoke_json, strong_card

_TS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
_LONG = "the part is still too thin to act on"
_SHORT19 = "1234567890123456789"
_EXACT20 = "12345678901234567890"


def _codes(payload: dict) -> list[str]:
    return [item["code"] for item in payload["findings"]]


def _assess(root: Path, problem_id: str, part: str, score: str, why: str, *extra: str) -> tuple[int, dict, str]:
    return invoke_json(
        root,
        "assess",
        problem_id,
        "--part",
        part,
        "--score",
        score,
        "--why",
        why,
        *extra,
    )


def test_assess_appends_and_keeps_the_record_shape(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Append judgments")
    code, first, err = _assess(
        tmp_path,
        problem_id,
        "perception",
        "4",
        "goal is set",
        "--cite",
        "F1,U0",
        "--cite",
        "O1",
    )
    # A cite that is not on the card is stored. Lint reports it later.
    assert code == 0, err
    code, second, err = _assess(
        tmp_path,
        problem_id,
        "Perception",
        "2",
        _LONG,
        "--cite",
        "F1",
        "--actor",
        "validator",
    )
    assert code == 0, err
    card = load_card(tmp_path, problem_id)
    stored = card["assessments"]["perception"]
    assert len(stored) == 2
    assert stored[0]["score"] == 4
    assert stored[0]["actor"] == "agent"
    assert stored[0]["cites"] == ["F1", "U0", "O1"]
    assert stored[0]["why"] == "goal is set"
    assert _TS.match(stored[0]["ts"])
    assert stored[1]["actor"] == "validator"
    assert stored[1]["score"] == 2
    assert stored[1]["cites"] == ["F1"]
    assert first["assessment"] == stored[0]
    assert second["assessment"]["actor"] == "validator"
    assert card["history"][-1]["event"] == "assessed"
    assert card["history"][-1]["actor"] == "validator"


def test_final_is_min_of_rubric_and_latest_agent(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Agent lowers perception")
    code, _, err = _assess(tmp_path, problem_id, "perception", "1", _LONG, "--cite", "F1")
    assert code == 0, err
    code, _, err = _assess(tmp_path, problem_id, "perception", "3", _LONG, "--cite", "F1")
    assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    diagnosis = payload["diagnosis"]
    assert diagnosis["rubric"]["perception"] == 5
    assert diagnosis["judgment"]["perception"]["agent"] == 3
    assert diagnosis["final"]["perception"] == 3
    assert diagnosis["scores"]["perception"] == 3
    assert diagnosis["weakest"] == "perception"
    assert diagnosis["move"] == "address the perception assessment"
    assert len(load_card(tmp_path, problem_id)["assessments"]["perception"]) == 2


def test_agent_cannot_raise_the_rubric(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Cannot raise")
    code, _, err = invoke(tmp_path, "set", problem_id, "perception.non_goals", "[]")
    assert code == 0, err
    code, _, err = _assess(tmp_path, problem_id, "perception", "5", "looks finished", "--cite", "F1")
    assert code == 0, err
    diagnosis = build_diagnosis(load_card(tmp_path, problem_id), DEFAULT_POLICY, 0)
    assert diagnosis["rubric"]["perception"] == 4
    assert diagnosis["final"]["perception"] == 4
    assert diagnosis["weakest"] == "perception"
    assert diagnosis["move"] == "name non-goals"


def test_validator_does_not_lower_or_raise_the_final(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Validator is shown")
    code, _, err = _assess(tmp_path, problem_id, "energy", "5", "options are real", "--cite", "O1")
    assert code == 0, err
    code, _, err = _assess(
        tmp_path,
        problem_id,
        "energy",
        "5",
        "first validator pass",
        "--cite",
        "O1",
        "--actor",
        "validator",
    )
    assert code == 0, err
    code, _, err = _assess(
        tmp_path,
        problem_id,
        "energy",
        "1",
        _LONG,
        "--cite",
        "O1",
        "--actor",
        "validator",
    )
    assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    diagnosis = payload["diagnosis"]
    assert diagnosis["judgment"]["energy"]["agent"] == 5
    assert diagnosis["judgment"]["energy"]["validator"] == 1
    assert diagnosis["final"]["energy"] == 5
    assert diagnosis["scores"] == {"perception": 5, "information": 5, "energy": 5}
    assert diagnosis["disagreement"]["energy"] == 4
    assert diagnosis["validator_disagrees"]["energy"] is True
    assert diagnosis["assessment_disagreement"] == ["energy"]
    assert diagnosis["weakest"] is None
    assert diagnosis["move"] == "run the next action"
    code, lint_payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 0
    assert "assessment-disagreement" in _codes(lint_payload)
    assert lint_payload["error_count"] == 0
    code, acted, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 0, err
    assert acted["status"] == "EXECUTED"


def test_validator_alone_does_not_change_the_score(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Validator only")
    code, _, err = _assess(
        tmp_path,
        problem_id,
        "information",
        "0",
        _LONG,
        "--cite",
        "F1",
        "--actor",
        "validator",
    )
    assert code == 0, err
    code, text, err = invoke(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    assert "judgment validator 0, validator not applied" in text
    assert "final 5" in text
    card = load_card(tmp_path, problem_id)
    assert card["diagnosis"]["final"]["information"] == 5
    assert card["diagnosis"]["rubric"]["information"] == 5
    assert card["diagnosis"]["weakest"] is None


def test_diagnose_text_shows_disagreement(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Show the gap")
    _assess(tmp_path, problem_id, "perception", "4", "close but soft", "--cite", "F1")
    _assess(
        tmp_path,
        problem_id,
        "perception",
        "2",
        _LONG,
        "--cite",
        "F1",
        "--actor",
        "validator",
    )
    code, text, err = invoke(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    assert "perception: rubric 5, judgment agent 4, validator 2, validator disagrees by 2, final 4" in text
    assert "information: rubric 5, judgment none, final 5" in text
    assert text.startswith("perception: rubric ")
    code, payload, err = invoke_json(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    assert payload["diagnosis"]["final"]["perception"] == 4
    assert payload["diagnosis"]["scores"]["perception"] == 4
    assert "PASS no-blocking-unknown" in " ".join(payload["diagnosis"]["evidence"]["information"])
    assert "unknowns are tracked" not in " ".join(payload["diagnosis"]["evidence"]["information"])


def test_final_tie_breaks_toward_perception(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Final tie")
    for part in ("perception", "information", "energy"):
        cite = {"perception": "F1", "information": "F2", "energy": "O1"}[part]
        code, _, err = _assess(tmp_path, problem_id, part, "3", _LONG, "--cite", cite)
        assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    assert payload["diagnosis"]["final"] == {"perception": 3, "information": 3, "energy": 3}
    assert payload["diagnosis"]["weakest"] == "perception"
    assert payload["diagnosis"]["move"] == "address the perception assessment"


def test_all_final_fives_have_no_weakest(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "All fives")
    for part, cite in (("perception", "F1"), ("information", "F2"), ("energy", "O1")):
        code, _, err = _assess(tmp_path, problem_id, part, "5", "checklist and judgment agree", "--cite", cite)
        assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    assert payload["diagnosis"]["rubric"] == {"perception": 5, "information": 5, "energy": 5}
    assert payload["diagnosis"]["final"] == payload["diagnosis"]["rubric"]
    assert payload["diagnosis"]["weakest"] is None
    assert payload["diagnosis"]["move"] == "run the next action"
    assert payload["diagnosis"]["assessment_disagreement"] == []


def test_weakest_follows_the_agent_when_the_checklist_is_full(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Judgment picks energy")
    code, _, err = _assess(tmp_path, problem_id, "energy", "1", _LONG, "--cite", "O1")
    assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    assert payload["diagnosis"]["rubric"]["energy"] == 5
    assert payload["diagnosis"]["final"]["energy"] == 1
    assert payload["diagnosis"]["weakest"] == "energy"
    assert payload["diagnosis"]["move"] == "address the energy assessment"


def test_lint_low_score_needs_a_long_why(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Short why")
    code, _, err = _assess(tmp_path, problem_id, "perception", "3", _SHORT19, "--cite", "F1")
    assert code == 0, err
    assert len(_SHORT19) == 19
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1
    assert any(
        item["code"] == "assessment-why-short"
        and item["id"] == "assessments.perception"
        and item["level"] == "ERROR"
        for item in payload["findings"]
    )
    code, acted, _ = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 1
    assert acted["status"] == "REFUSED"
    assert any(item["code"] == "assessment-why-short" for item in acted["error_ids"])


def test_lint_why_of_20_characters_passes(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Exact why")
    assert len(_EXACT20) == 20
    for score in ("0", "1", "2", "3"):
        code, _, err = _assess(tmp_path, problem_id, "information", score, _EXACT20, "--cite", "F1")
        assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "lint", problem_id)
    assert code == 0, err
    assert "assessment-why-short" not in _codes(payload)
    diagnosis = build_diagnosis(load_card(tmp_path, problem_id), DEFAULT_POLICY, 0)
    assert diagnosis["judgment"]["information"]["agent"] == 3


def test_lint_high_score_allows_a_short_why(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Short high score")
    code, _, err = _assess(tmp_path, problem_id, "energy", "4", "fine", "--cite", "O1")
    assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "lint", problem_id)
    assert code == 0, err
    assert payload["findings"] == []


def test_lint_unknown_cite_is_an_error(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Bad cite")
    code, _, err = _assess(tmp_path, problem_id, "perception", "5", "cites a missing fact", "--cite", "F9,O1")
    assert code == 0, err
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1
    assert any(
        item["code"] == "assessment-unknown-cite" and item["id"] == "F9" and item["level"] == "ERROR"
        for item in payload["findings"]
    )
    assert not any(item["id"] == "O1" and item["code"] == "assessment-unknown-cite" for item in payload["findings"])


def test_lint_accepts_fact_unknown_option_and_contradiction_cites(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Real cites")
    invoke(
        tmp_path,
        "unknown",
        "add",
        problem_id,
        "--question",
        "Which source is missing?",
        "--fills",
        "information",
    )
    invoke(tmp_path, "contra", "add", problem_id, "--a", "twelve", "--b", "fifteen")
    code, _, err = _assess(
        tmp_path,
        problem_id,
        "information",
        "4",
        "cites each kind of id",
        "--cite",
        "F1,U1,O1,C1",
    )
    assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "lint", problem_id)
    assert code == 0, err
    assert "assessment-unknown-cite" not in _codes(payload)
    # An open contradiction is a warning. It is not an assessment error.
    assert _codes(payload) == ["open-contradiction"]


def test_lint_disagreement_of_one_is_silent(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Gap of one")
    _assess(tmp_path, problem_id, "perception", "5", "agent five", "--cite", "F1")
    _assess(
        tmp_path,
        problem_id,
        "perception",
        "4",
        "validator four",
        "--cite",
        "F1",
        "--actor",
        "validator",
    )
    code, payload, err = invoke_json(tmp_path, "lint", problem_id)
    assert code == 0, err
    assert "assessment-disagreement" not in _codes(payload)
    code, text, err = invoke(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    assert "validator disagrees by 1" in text


def test_superseded_fact_is_a_valid_cite(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Cite the old fact")
    code, _, err = invoke(
        tmp_path,
        "set",
        problem_id,
        "information.facts.F1.claim",
        "The corrected count is 9",
        "--supersede",
    )
    assert code == 0, err
    code, _, err = _assess(tmp_path, problem_id, "information", "5", "old fact still exists", "--cite", "F1")
    assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "lint", problem_id)
    assert code == 0, err
    assert "assessment-unknown-cite" not in _codes(payload)


def test_old_card_without_assessments_or_blocking_loads(tmp_path: Path) -> None:
    card = blank_card("old-card", "Old card", "2026-03-20T15:00:00Z")
    del card["assessments"]
    card["perception"] = {
        "goal": "Reach a stated bar",
        "success_test": "Score is at least 80 by 2026-04-01",
        "priorities": ["the outcome"],
        "non_goals": ["do not expand scope"],
    }
    card["information"]["facts"] = [
        {"id": "F1", "claim": "One", "source": "sheet", "confidence": "high", "date": "2026-03-01"},
        {"id": "F2", "claim": "Two", "source": "sheet", "confidence": "high", "date": "2026-03-01"},
        {"id": "F3", "claim": "Three", "source": "sheet", "confidence": "high", "date": "2026-03-01"},
    ]
    card["information"]["unknowns"] = [
        {"id": "U1", "question": "Which clock?", "fills": "information"}
    ]
    card["energy"]["resources"] = ["one afternoon"]
    card["energy"]["options"] = [
        {
            "id": "O1",
            "action": "Read",
            "cost_usd": 0,
            "time_hours": 1,
            "risk": "low",
            "reversible": True,
            "class": "read",
        },
        {
            "id": "O2",
            "action": "Write",
            "cost_usd": 0,
            "time_hours": 1,
            "risk": "low",
            "reversible": True,
            "class": "write",
        },
    ]
    card["energy"]["next_action"] = {"option_id": "O1", "why": "Read first"}
    save_card(tmp_path, card)
    loaded = load_card(tmp_path, "old-card")
    assert "assessments" not in loaded
    assert "blocking" not in loaded["information"]["unknowns"][0]
    diagnosis = build_diagnosis(loaded, DEFAULT_POLICY, 0)
    assert diagnosis["scores"] == {"perception": 5, "information": 5, "energy": 5}
    assert diagnosis["judgment"]["perception"] == {"agent": None, "validator": None}
    evidence = " ".join(diagnosis["evidence"]["information"])
    assert "PASS no-blocking-unknown: no open blocking unknowns" in evidence
    assert "unknowns are tracked" not in evidence


def test_number_words_every_each_and_observable_are_measurable() -> None:
    for text in (
        "one page",
        "One page",
        "TWO items",
        "three requests",
        "four",
        "five promises",
        "six",
        "seven",
        "eight",
        "nine",
        "ten items",
        "a dozen jars",
        "zero defects",
        "none left",
        "every night",
        "each field",
        "no more than a page",
        "at least a page",
        "observable: the draft exists",
        "  Observable: the kiln is off",
        "yes/no: did it pass",
    ):
        assert is_measurable(text), text
    for text in (
        "be better",
        "make it nicer",
        "eleven pages",
        "nonetheless the goal is vague",
        "someone should look",
        "everyone left",
        "the teacher checked",
        "see the observable: mark",
        "",
        "   ",
    ):
        assert not is_measurable(text), text


def test_empty_resources_lower_energy(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "No resources")
    code, _, err = invoke(tmp_path, "set", problem_id, "energy.resources", "[]")
    assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    diagnosis = payload["diagnosis"]
    assert diagnosis["rubric"]["energy"] == 4
    assert diagnosis["final"]["energy"] == 4
    assert diagnosis["weakest"] == "energy"
    assert diagnosis["move"] == "name the resources"
    evidence = diagnosis["evidence"]["energy"]
    assert len(evidence) == 7
    assert any(line.startswith("FAIL feasibility-resources") for line in evidence)
    assert any(line.startswith("PASS no-blocking-energy-unknown") for line in evidence)


def test_blocking_energy_unknown_fails_energy_and_information(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Blocking energy")
    code, payload, err = invoke_json(
        tmp_path,
        "unknown",
        "add",
        problem_id,
        "--question",
        "Who is allowed to take the next step?",
        "--fills",
        "energy",
        "--blocking",
    )
    assert code == 0, err
    assert payload["unknown"]["blocking"] is True
    assert payload["unknown"]["status"] == "open"
    code, diagnosed, err = invoke_json(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    diagnosis = diagnosed["diagnosis"]
    assert diagnosis["rubric"]["information"] == 4
    assert diagnosis["rubric"]["energy"] == 4
    assert diagnosis["weakest"] == "information"
    assert diagnosis["move"] == "answer unknown U1"
    info = " ".join(diagnosis["evidence"]["information"])
    energy = " ".join(diagnosis["evidence"]["energy"])
    assert "FAIL no-blocking-unknown: open blocking unknowns: U1" in info
    assert "FAIL no-blocking-energy-unknown: open blocking energy unknowns: U1" in energy
    assert "unknowns are tracked" not in info


def test_blocking_information_unknown_does_not_fail_energy(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Blocking information")
    code, _, err = invoke(
        tmp_path,
        "unknown",
        "add",
        problem_id,
        "--question",
        "Which items were missed?",
        "--fills",
        "information",
        "--blocking",
    )
    assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    assert payload["diagnosis"]["rubric"]["information"] == 4
    assert payload["diagnosis"]["rubric"]["energy"] == 5
    assert payload["diagnosis"]["weakest"] == "information"
    assert payload["diagnosis"]["move"] == "answer unknown U1"
    energy = " ".join(payload["diagnosis"]["evidence"]["energy"])
    assert "PASS no-blocking-energy-unknown" in energy


def test_resolved_blocking_unknown_stops_failing(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Resolve the block")
    invoke(
        tmp_path,
        "unknown",
        "add",
        problem_id,
        "--question",
        "Who may paint the crosswalk?",
        "--fills",
        "energy",
        "--blocking",
    )
    code, payload, err = invoke_json(
        tmp_path,
        "unknown",
        "resolve",
        problem_id,
        "U1",
        "--note",
        "The city office paints it",
    )
    assert code == 0, err
    assert payload["status"] == "resolved"
    card = load_card(tmp_path, problem_id)
    assert card["information"]["unknowns"][0]["status"] == "resolved"
    assert card["information"]["unknowns"][0]["note"] == "The city office paints it"
    assert card["information"]["unknowns"][0]["blocking"] is True
    code, diagnosed, err = invoke_json(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    assert diagnosed["diagnosis"]["scores"] == {"perception": 5, "information": 5, "energy": 5}
    assert diagnosed["diagnosis"]["weakest"] is None
    code, _, err = invoke(
        tmp_path,
        "unknown",
        "resolve",
        problem_id,
        "U1",
        "--note",
        "again",
    )
    assert code == 1
    assert "already resolved" in err
    code, _, err = invoke(tmp_path, "unknown", "resolve", problem_id, "U9", "--note", "missing")
    assert code == 1
    assert "unknown unknown: U9" in err


def test_nonblocking_unknown_does_not_spend_the_information_point(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Tracked but not blocking")
    card = load_card(tmp_path, problem_id)
    card["information"]["unknowns"].append(
        {"id": "U4", "question": "", "fills": "information", "blocking": False}
    )
    save_card(tmp_path, card)
    diagnosis = build_diagnosis(load_card(tmp_path, problem_id), DEFAULT_POLICY, 0)
    assert diagnosis["rubric"]["information"] == 5
    evidence = " ".join(diagnosis["evidence"]["information"])
    assert "unknowns are tracked" not in evidence
    assert "PASS no-blocking-unknown" in evidence


def test_unknown_add_defaults_blocking_false(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Plain unknown")
    code, payload, err = invoke_json(
        tmp_path,
        "unknown",
        "add",
        problem_id,
        "--question",
        "How long is the walk?",
        "--fills",
        "perception",
    )
    assert code == 0, err
    assert payload["unknown"]["blocking"] is False
    assert payload["unknown"]["status"] == "open"
    code, _, err = invoke(tmp_path, "unknown", "resolve", problem_id, "U1", "--note", "")
    assert code == 1
    assert "note is required" in err


def test_missing_blocking_on_a_hand_edited_unknown_stays_open_and_nonblocking(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Implicit open")
    card = load_card(tmp_path, problem_id)
    card["information"]["unknowns"].append(
        {"id": "U2", "question": "Is the kiln off now?", "fills": "energy"}
    )
    save_card(tmp_path, card)
    diagnosis = build_diagnosis(load_card(tmp_path, problem_id), DEFAULT_POLICY, 0)
    assert diagnosis["rubric"]["energy"] == 5
    assert diagnosis["rubric"]["information"] == 5


def test_blocking_true_without_status_counts_as_open(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Blocking implied open")
    card = load_card(tmp_path, problem_id)
    card["information"]["unknowns"].append(
        {"id": "U2", "question": "Which field do people abandon?", "fills": "information", "blocking": True}
    )
    save_card(tmp_path, card)
    diagnosis = build_diagnosis(load_card(tmp_path, problem_id), DEFAULT_POLICY, 0)
    assert diagnosis["rubric"]["information"] == 4
    assert diagnosis["move"] == "answer unknown U2"


def test_assess_rejects_bad_score_part_and_actor(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Bad assess")
    code, _, err = invoke(
        tmp_path, "assess", problem_id, "--part", "perception", "--score", "6", "--why", _LONG
    )
    assert code == 1
    assert "score must be an integer from 0 to 5" in err
    code, _, err = invoke(
        tmp_path, "assess", problem_id, "--part", "perception", "--score", "-1", "--why", _LONG
    )
    assert code == 1
    code, _, err = invoke(
        tmp_path, "assess", problem_id, "--part", "budget", "--score", "3", "--why", _LONG
    )
    assert code == 1
    assert "part must be one of" in err
    code, _, err = invoke(
        tmp_path,
        "--actor",
        "human",
        "assess",
        problem_id,
        "--part",
        "perception",
        "--score",
        "3",
        "--why",
        _LONG,
    )
    assert code == 2
    assert "agent or validator" in err
    code, _, err = invoke(
        tmp_path,
        "--actor",
        "system",
        "assess",
        problem_id,
        "--part",
        "energy",
        "--score",
        "3",
        "--why",
        _LONG,
    )
    assert code == 2
    assert load_card(tmp_path, problem_id)["assessments"] == {
        "perception": [],
        "information": [],
        "energy": [],
    }


def test_help_lists_assess_and_unknown_resolve() -> None:
    import subprocess
    import sys

    repo = Path(__file__).resolve().parents[1]
    proc = subprocess.run(
        [sys.executable, "-m", "pie", "--help"],
        cwd=repo,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert proc.returncode == 0
    assert "assess" in proc.stdout
    unknown = subprocess.run(
        [sys.executable, "-m", "pie", "unknown", "--help"],
        cwd=repo,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert unknown.returncode == 0
    assert "resolve" in unknown.stdout
    add = subprocess.run(
        [sys.executable, "-m", "pie", "unknown", "add", "--help"],
        cwd=repo,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert add.returncode == 0
    assert "--blocking" in add.stdout
