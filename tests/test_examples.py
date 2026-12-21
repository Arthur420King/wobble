"""Shipped examples and the universality set. Results in universality/ are TODO on purpose."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from pie.ledger import read_events
from tests.support import invoke, invoke_json

REPO = Path(__file__).resolve().parents[1]
EXAMPLES = REPO / "examples"


def _copy(root: Path, problem_id: str) -> None:
    shutil.copytree(EXAMPLES / problem_id, root / "problems" / problem_id)


def test_family_example_planted_defects(tmp_path: Path) -> None:
    _copy(tmp_path, "family-loan-vs-promo")
    code, payload, err = invoke_json(tmp_path, "lint", "family-loan-vs-promo")
    assert code == 1, err
    codes = {(item["level"], item["id"], item["code"]) for item in payload["findings"]}
    assert ("ERROR", "O2", "next-action-budget") in codes
    assert ("WARN", "C1", "open-contradiction") in codes
    code, shown, err = invoke_json(tmp_path, "show", "family-loan-vs-promo")
    assert code == 0, err
    assert shown["card"]["diagnosis"]["weakest"] == "information"
    assert shown["card"]["diagnosis"]["move"] == "resolve contradiction C1"
    assert shown["card"]["diagnosis"]["scores"] == {
        "perception": 5,
        "information": 4,
        "energy": 4,
    }
    code, denied, _ = invoke_json(tmp_path, "act", "family-loan-vs-promo", "--option", "O2")
    assert code == 1
    assert denied["status"] == "REFUSED"
    assert denied["layer"] == "policy"
    assert any(
        item["id"] == "O2" and item["code"] == "next-action-budget" for item in denied["error_ids"]
    )
    code, also_refused, _ = invoke_json(tmp_path, "act", "family-loan-vs-promo", "--option", "O1")
    assert code == 1
    assert also_refused["status"] == "REFUSED"
    assert any(event["event"] == "REFUSED" for event in read_events(tmp_path, "family-loan-vs-promo"))
    code, _, err = invoke(
        tmp_path,
        "next",
        "family-loan-vs-promo",
        "O1",
        "--why",
        "Pay monthly until the fee is a sourced fact",
    )
    assert code == 0, err
    code, allowed, err = invoke_json(tmp_path, "act", "family-loan-vs-promo", "--option", "O1")
    assert code == 0, err
    assert allowed["status"] == "EXECUTED"
    assert allowed["layer"] == "policy"
    code, budget, _ = invoke_json(tmp_path, "act", "family-loan-vs-promo", "--option", "O2")
    assert code == 2
    assert budget["reason"] == "over total budget"
    assert budget["layer"] == "policy"
    code, _, err = invoke(tmp_path, "export", "family-loan-vs-promo")
    assert code == 0, err
    report = (tmp_path / "problems" / "family-loan-vs-promo" / "report.md").read_text(encoding="utf-8")
    assert "C1" in report
    assert "$250" in report or "250" in report


def test_bakery_and_flaky_examples_pass(tmp_path: Path) -> None:
    for problem_id in ("bakery-weekend-slump", "flaky-test-suite"):
        _copy(tmp_path, problem_id)
        code, text, err = invoke(tmp_path, "lint", problem_id)
        assert code == 0, err
        assert text.strip() == "ok"
        code, payload, err = invoke_json(tmp_path, "diagnose", problem_id)
        assert code == 0, err
        assert payload["diagnosis"]["scores"] == {
            "perception": 5,
            "information": 5,
            "energy": 5,
        }
        assert payload["diagnosis"]["weakest"] is None
        assert payload["diagnosis"]["move"] == "run the next action"
        code, acted, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
        assert code == 0, err
        assert acted["status"] == "EXECUTED"
        code, show_text, err = invoke(tmp_path, "show", problem_id, "--md")
        assert code == 0, err
        assert show_text.startswith("# ")


def test_example_cards_match_ledger_events() -> None:
    for problem_id in ("family-loan-vs-promo", "bakery-weekend-slump", "flaky-test-suite"):
        card = json.loads((EXAMPLES / problem_id / "card.json").read_text(encoding="utf-8"))
        lines = (EXAMPLES / problem_id / "ledger.jsonl").read_text(encoding="utf-8").splitlines()
        events = [json.loads(line) for line in lines if line.strip()]
        assert [item["event"] for item in card["history"]] == [item["event"] for item in events]
        assert card["id"] == problem_id
        assert card["diagnosis"]["scores"]["perception"] == 5


def test_universality_set_is_unscored() -> None:
    path = REPO / "universality" / "problems.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 20
    ids = [row["id"] for row in rows]
    assert ids == [f"U{number:02d}" for number in range(1, 21)]
    domains = {row["domain"] for row in rows}
    for required in ("personal", "financial", "technical", "social", "health", "civic", "creative", "ethical", "ill-posed"):
        assert required in domains
    for row in rows:
        assert row["statement"].strip()
        assert "@" not in row["statement"]
    readme = (REPO / "universality" / "README.md").read_text(encoding="utf-8")
    table = [line for line in readme.splitlines() if line.startswith("| U")]
    assert len(table) == 20
    for line in table:
        assert line.count("TODO") == 3
    assert "Do not fabricate" in readme or "do not fabricate" in readme.lower() or "not scores" in readme
