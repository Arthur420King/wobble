"""Ledger append-only behavior, export, and the loop."""

from __future__ import annotations

import json
from pathlib import Path

from pie.card import load_card
from pie.ledger import read_events
from pie.policy import DEFAULT_POLICY
from tests.support import add_sourced_facts, fill_energy, fill_perception, invoke, invoke_json, new_id, strong_card


def test_ledger_append_only(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Ledger grows")
    path = tmp_path / "problems" / problem_id / "ledger.jsonl"
    first = path.read_bytes()
    assert first.endswith(b"\n")
    created = json.loads(first)
    assert created["event"] == "created"
    assert set(created) == {"ts", "actor", "event", "detail"}

    invoke(
        tmp_path,
        "fact",
        "add",
        problem_id,
        "--claim",
        "One sourced fact",
        "--source",
        "fictional note",
        "--confidence",
        "medium",
    )
    second = path.read_bytes()
    assert second.startswith(first)
    assert second.count(b"\n") == first.count(b"\n") + 1

    fill_perception(tmp_path, problem_id)
    third = path.read_bytes()
    assert third.startswith(second)
    lines = third.decode().splitlines()
    assert json.loads(lines[0])["event"] == "created"
    assert json.loads(lines[1])["event"] == "fact_added"
    assert all(json.loads(line)["event"] == "set" for line in lines[2:])


def test_history_prefix_preserved(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "History grows")
    first = load_card(tmp_path, problem_id)["history"][0]
    add_sourced_facts(tmp_path, problem_id, 1)
    invoke(tmp_path, "diagnose", problem_id)
    history = load_card(tmp_path, problem_id)["history"]
    assert history[0] == first
    assert history[-1]["event"] == "diagnosed"
    assert len(history) > 1


def test_export_report(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Export me")
    invoke(tmp_path, "diagnose", problem_id)
    code, text, err = invoke(tmp_path, "export", problem_id)
    assert code == 0, err
    assert text.strip() == f"problems/{problem_id}/report.md"
    report = (tmp_path / "problems" / problem_id / "report.md").read_text(encoding="utf-8")
    for heading in (
        "## Perception",
        "## Information",
        "## Energy",
        "## Diagnosis",
        "## Next action",
        "## Confidence and gaps",
        "## Ledger",
        "## History",
    ):
        assert heading in report
    assert "Reach a stated bar" in report
    assert "EXECUTED" not in report or "created" in report
    assert "created" in report
    code, payload, err = invoke_json(tmp_path, "export", problem_id)
    assert code == 0, err
    assert payload["path"].endswith("report.md")


def test_loop_rediagnoses(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Loop card")
    fill_perception(tmp_path, problem_id)
    add_sourced_facts(tmp_path, problem_id, 2)
    fill_energy(tmp_path, problem_id)
    code, before, err = invoke_json(tmp_path, "diagnose", problem_id)
    assert code == 0, err
    assert before["diagnosis"]["scores"]["information"] == 4
    assert before["diagnosis"]["weakest"] == "information"
    assert before["diagnosis"]["move"] == "add sourced facts"

    code, text, err = invoke(
        tmp_path,
        "loop",
        problem_id,
        "--result",
        "The third count is 3",
        "--source",
        "fictional recount",
        "--confidence",
        "high",
    )
    assert code == 0, err
    assert "weakest: perception" in text
    assert "move: run the next action" in text
    card = load_card(tmp_path, problem_id)
    assert len(card["information"]["facts"]) == 3
    assert card["information"]["facts"][-1]["claim"] == "The third count is 3"
    assert card["information"]["facts"][-1]["source"] == "fictional recount"
    assert card["diagnosis"]["scores"] == {"perception": 5, "information": 5, "energy": 5}
    assert card["diagnosis"]["weakest"] == "perception"
    assert card["history"][-1]["event"] == "looped"
    events = [event["event"] for event in read_events(tmp_path, problem_id)]
    assert "looped" in events
    assert events.count("diagnosed") == 2


def test_policy_example_matches_default() -> None:
    example = json.loads((Path(__file__).resolve().parents[1] / "policy.example.json").read_text())
    assert example == DEFAULT_POLICY


def test_package_has_no_network_imports() -> None:
    root = Path(__file__).resolve().parents[1] / "pie"
    text = "\n".join(path.read_text(encoding="utf-8") for path in root.glob("*.py"))
    for banned in ("urllib", "requests", "http.client", "socket", "subprocess"):
        assert banned not in text


def test_default_policy_caps() -> None:
    assert DEFAULT_POLICY["per_action_cap_usd"] == 20
    assert DEFAULT_POLICY["total_cap_usd"] == 100
    assert "spend" in DEFAULT_POLICY["requires_approval_classes"]
    assert "external" in DEFAULT_POLICY["requires_approval_classes"]
