"""Ledger append-only behavior, export, and the loop."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from pie.card import load_card, save_card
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
    assert "weakest: null" in text
    assert "move: run the next action" in text
    card = load_card(tmp_path, problem_id)
    assert len(card["information"]["facts"]) == 3
    assert card["information"]["facts"][-1]["claim"] == "The third count is 3"
    assert card["information"]["facts"][-1]["source"] == "fictional recount"
    assert card["diagnosis"]["scores"] == {"perception": 5, "information": 5, "energy": 5}
    assert card["diagnosis"]["weakest"] is None
    assert card["history"][-1]["event"] == "looped"
    events = [event["event"] for event in read_events(tmp_path, problem_id)]
    assert "looped" in events
    assert events.count("diagnosed") == 2


def test_policy_example_matches_default() -> None:
    example = json.loads((Path(__file__).resolve().parents[1] / "policy.example.json").read_text())
    assert example == DEFAULT_POLICY


def test_package_has_no_network_imports() -> None:
    root = Path(__file__).resolve().parents[1] / "pie"
    for path in sorted(root.glob("*.py")):
        text = path.read_text(encoding="utf-8")
        for banned in ("urllib", "requests", "http.client", "socket"):
            assert banned not in text, path.name
        if path.name != "sandbox.py":
            assert "subprocess" not in text, path.name
    sandbox = (root / "sandbox.py").read_text(encoding="utf-8")
    assert "subprocess.run" in sandbox
    assert "shell=True" not in sandbox


def test_save_card_replaces_without_leaving_a_temp(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Atomic card")
    card = load_card(tmp_path, problem_id)
    card["title"] = "Atomic card updated"
    save_card(tmp_path, card)
    assert load_card(tmp_path, problem_id)["title"] == "Atomic card updated"
    directory = tmp_path / "problems" / problem_id
    assert list(directory.glob("*.tmp")) == []
    assert list(directory.glob(".card.*")) == []


def test_concurrent_ledger_appends(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Concurrent ledger")
    script = """
import sys
from pathlib import Path
from pie.ledger import append_event
root = Path(sys.argv[1])
label = sys.argv[2]
count = int(sys.argv[3])
problem_id = sys.argv[4]
pad = "x" * 5000
for index in range(count):
    append_event(root, problem_id, "agent", "ping", {"proc": label, "i": index, "pad": pad})
"""
    repo = Path(__file__).resolve().parents[1]
    env = os.environ.copy()
    env["PYTHONPATH"] = str(repo) + os.pathsep + env.get("PYTHONPATH", "")
    count = 40
    procs = []
    for label in ("a", "b"):
        procs.append(
            subprocess.Popen(
                [sys.executable, "-c", script, str(tmp_path), label, str(count), problem_id],
                cwd=repo,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
        )
    for proc in procs:
        _out, err = proc.communicate(timeout=60)
        assert proc.returncode == 0, err
    path = tmp_path / "problems" / problem_id / "ledger.jsonl"
    raw_lines = path.read_text(encoding="utf-8").splitlines()
    assert raw_lines
    assert all(line.strip() for line in raw_lines)
    parsed = [json.loads(line) for line in raw_lines]
    pings = [item for item in parsed if item["event"] == "ping"]
    assert len(pings) == count * 2
    seen = {(item["detail"]["proc"], item["detail"]["i"]) for item in pings}
    assert seen == {(label, index) for label in ("a", "b") for index in range(count)}
    assert all(len(item["detail"]["pad"]) == 5000 for item in pings)
    assert len(read_events(tmp_path, problem_id)) == len(parsed)


def test_default_policy_caps() -> None:
    assert DEFAULT_POLICY["per_action_cap_usd"] == 20
    assert DEFAULT_POLICY["total_cap_usd"] == 100
    assert "spend" in DEFAULT_POLICY["requires_approval_classes"]
    assert "external" in DEFAULT_POLICY["requires_approval_classes"]
