"""Lint rules. Each machine check has a failing card."""

from __future__ import annotations

from pathlib import Path

from pie.card import load_card, save_card
from tests.support import add_sourced_facts, fill_energy, fill_perception, invoke, invoke_json, new_id, strong_card, write_policy


def _codes(payload: dict) -> list[str]:
    return [item["code"] for item in payload["findings"]]


def test_lint_missing_source(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Missing source")
    card = load_card(tmp_path, problem_id)
    card["information"]["facts"][0]["source"] = ""
    save_card(tmp_path, card)
    code, payload, err = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1, err
    assert "fact-missing-source" in _codes(payload)
    assert any(item["id"] == "F1" and item["level"] == "ERROR" for item in payload["findings"])


def test_lint_missing_confidence(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Missing confidence")
    card = load_card(tmp_path, problem_id)
    card["information"]["facts"][1]["confidence"] = ""
    save_card(tmp_path, card)
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1
    assert "fact-missing-confidence" in _codes(payload)


def test_lint_inferred_high(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Inferred high")
    code, _, err = invoke(
        tmp_path,
        "fact",
        "add",
        problem_id,
        "--claim",
        "The savings are exactly $2900",
        "--source",
        "inferred from a rough estimate",
        "--confidence",
        "high",
    )
    assert code == 0, err
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1
    assert any(
        item["code"] == "inferred-as-high" and item["id"] == "F4" and item["level"] == "ERROR"
        for item in payload["findings"]
    )


def test_lint_fact_overwrite(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Overwrite fact")
    code, _, err = invoke(
        tmp_path,
        "set",
        problem_id,
        "information.facts.F1.claim",
        "The APR is 31 percent",
    )
    assert code == 0, err
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1
    assert any(
        item["code"] == "contradiction-overwritten" and item["id"] == "F1"
        for item in payload["findings"]
    )


def test_lint_contradiction_field_overwrite(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Overwrite contra")
    invoke(
        tmp_path,
        "contra",
        "add",
        problem_id,
        "--a",
        "ends in August",
        "--b",
        "ends in November",
    )
    code, _, err = invoke(
        tmp_path,
        "set",
        problem_id,
        "information.contradictions.C1.a",
        "replaced side",
    )
    assert code == 0, err
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1
    assert any(
        item["code"] == "contradiction-overwritten" and item["id"] == "C1"
        for item in payload["findings"]
    )


def test_resolve_does_not_count_as_overwrite(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Resolve cleanly")
    invoke(tmp_path, "contra", "add", problem_id, "--a", "12", "--b", "15")
    code, _, err = invoke(
        tmp_path,
        "contra",
        "resolve",
        problem_id,
        "C1",
        "--note",
        "The tally sheet says 12",
    )
    assert code == 0, err
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert "contradiction-overwritten" not in _codes(payload)
    assert code == 0
    assert payload["error_count"] == 0


def test_lint_unmeasurable_success(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Vague success")
    fill_perception(tmp_path, problem_id)
    invoke(tmp_path, "set", problem_id, "perception.success_test", "be better")
    add_sourced_facts(tmp_path, problem_id)
    fill_energy(tmp_path, problem_id)
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1
    assert any(
        item["code"] == "unmeasurable-success-test" and item["id"] == "perception.success_test"
        for item in payload["findings"]
    )


def test_lint_empty_success_test(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Empty success")
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1
    assert "unmeasurable-success-test" in _codes(payload)


def test_lint_next_forbidden(tmp_path: Path) -> None:
    write_policy(tmp_path, forbidden_classes=["write"])
    problem_id = strong_card(tmp_path, "Forbidden next")
    invoke(tmp_path, "next", problem_id, "O2", "--why", "Edit anyway")
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1
    assert any(item["code"] == "next-action-policy" and item["id"] == "O2" for item in payload["findings"])


def test_lint_next_over_budget(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Over budget")
    fill_perception(tmp_path, problem_id)
    add_sourced_facts(tmp_path, problem_id)
    invoke(
        tmp_path,
        "option",
        "add",
        problem_id,
        "--action",
        "Read the fee table",
        "--cost",
        "0",
        "--hours",
        "1",
        "--risk",
        "low",
        "--reversible",
        "true",
        "--class",
        "read",
    )
    invoke(
        tmp_path,
        "option",
        "add",
        problem_id,
        "--action",
        "Pay a transfer fee",
        "--cost",
        "250",
        "--hours",
        "2",
        "--risk",
        "high",
        "--reversible",
        "false",
        "--class",
        "spend",
    )
    invoke(tmp_path, "next", problem_id, "O2", "--why", "Pay the fee today")
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1
    assert any(item["code"] == "next-action-budget" and item["level"] == "ERROR" for item in payload["findings"])
    assert any(item["code"] == "next-action-needs-approval" and item["level"] == "WARN" for item in payload["findings"])


def test_lint_clean_card(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Clean card")
    code, text, err = invoke(tmp_path, "lint", problem_id)
    assert code == 0, err
    assert text.strip() == "ok"
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert payload["error_count"] == 0
    assert payload["warning_count"] == 0
    assert payload["findings"] == []


def test_open_contradiction_is_warning(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Open contra")
    invoke(tmp_path, "contra", "add", problem_id, "--a", "August", "--b", "November")
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 0
    assert payload["error_count"] == 0
    assert any(
        item["code"] == "open-contradiction" and item["level"] == "WARN" and item["id"] == "C1"
        for item in payload["findings"]
    )


def test_dangling_next_option(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Dangling next")
    card = load_card(tmp_path, problem_id)
    card["energy"]["next_action"] = {"option_id": "O9", "why": "missing option"}
    save_card(tmp_path, card)
    code, payload, _ = invoke_json(tmp_path, "lint", problem_id)
    assert code == 1
    assert any(item["code"] == "next-action-policy" and item["id"] == "O9" for item in payload["findings"])
