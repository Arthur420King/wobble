"""Card create, show, set, and root selection."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from pie.card import load_card
from pie.cli import run
from tests.support import invoke, invoke_json, new_id

REPO = Path(__file__).resolve().parents[1]


def test_new_show_and_schema(tmp_path: Path) -> None:
    code, payload, err = invoke_json(tmp_path, "new", "Decide the Saturday sample")
    assert code == 0, err
    problem_id = payload["id"]
    assert problem_id == "decide-the-saturday-sample"
    card = payload["card"]
    for key in (
        "id",
        "title",
        "created",
        "status",
        "perception",
        "information",
        "energy",
        "diagnosis",
        "history",
    ):
        assert key in card
    assert card["status"] == "open"
    assert card["diagnosis"] is None
    assert card["energy"]["next_action"] is None
    code, shown, err = invoke_json(tmp_path, "show", problem_id)
    assert code == 0, err
    assert shown["card"]["title"] == "Decide the Saturday sample"
    code, text, err = invoke(tmp_path, "show", problem_id)
    assert code == 0, err
    assert "PERCEPTION" in text
    assert "INFORMATION" in text
    assert "ENERGY" in text


def test_show_markdown(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Markdown card")
    invoke(tmp_path, "set", problem_id, "perception.goal", "A readable goal")
    code, text, err = invoke(tmp_path, "show", problem_id, "--md")
    assert code == 0, err
    assert text.startswith("# Markdown card")
    assert "A readable goal" in text
    assert "## Perception" in text


def test_list_empty_and_populated(tmp_path: Path) -> None:
    code, payload, err = invoke_json(tmp_path, "list")
    assert code == 0, err
    assert payload["problems"] == []
    code, text, _ = invoke(tmp_path, "list")
    assert "(no problems)" in text
    problem_id = new_id(tmp_path, "Listed card")
    code, payload, err = invoke_json(tmp_path, "list")
    assert code == 0, err
    assert payload["problems"][0]["id"] == problem_id
    assert payload["problems"][0]["status"] == "open"
    assert payload["problems"][0]["weakest"] is None


def test_set_fields_and_status(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Editable card")
    code, _, err = invoke(tmp_path, "set", problem_id, "perception.goal", "Finish the checklist")
    assert code == 0, err
    code, _, err = invoke(
        tmp_path,
        "set",
        problem_id,
        "perception.priorities",
        '["first", "second"]',
    )
    assert code == 0, err
    code, _, err = invoke(tmp_path, "set", problem_id, "status", "solved")
    assert code == 0, err
    card = load_card(tmp_path, problem_id)
    assert card["perception"]["goal"] == "Finish the checklist"
    assert card["perception"]["priorities"] == ["first", "second"]
    assert card["status"] == "solved"
    code, _, err = invoke(tmp_path, "set", problem_id, "status", "nope")
    assert code == 1
    assert "status" in err


def test_set_rejects_bad_path_and_bad_json(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Bad path")
    code, _, err = invoke(tmp_path, "set", problem_id, "perception.nope", "x")
    assert code == 2
    assert "unknown path" in err
    code, payload, err = invoke_json(
        tmp_path, "set", problem_id, "perception.priorities", "not-json"
    )
    assert code == 1
    assert payload["ok"] is False
    assert payload["code"] == 1


def test_fact_unknown_contra_option_next(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Build a card")
    code, payload, err = invoke_json(
        tmp_path,
        "fact",
        "add",
        problem_id,
        "--claim",
        "The jar count is 12",
        "--source",
        "fictional tally sheet",
        "--confidence",
        "high",
        "--date",
        "2026-03-01",
    )
    assert code == 0, err
    assert payload["fact"]["id"] == "F1"
    assert payload["fact"]["confidence"] == "high"
    code, _, err = invoke(
        tmp_path,
        "unknown",
        "add",
        problem_id,
        "--question",
        "How many people asked after noon?",
        "--fills",
        "information",
    )
    assert code == 0, err
    code, _, err = invoke(
        tmp_path,
        "contra",
        "add",
        problem_id,
        "--a",
        "F1 says 12",
        "--b",
        "a later note says 15",
    )
    assert code == 0, err
    code, _, err = invoke(
        tmp_path,
        "contra",
        "resolve",
        problem_id,
        "C1",
        "--note",
        "15 was a guess; the tally sheet says 12",
    )
    assert code == 0, err
    code, payload, err = invoke_json(
        tmp_path,
        "option",
        "add",
        problem_id,
        "--action",
        "Count remaining jars",
        "--cost",
        "0",
        "--hours",
        "1.5",
        "--risk",
        "low",
        "--reversible",
        "true",
        "--class",
        "read",
    )
    assert code == 0, err
    assert payload["option"]["reversible"] is True
    assert payload["option"]["time_hours"] == 1.5
    code, _, err = invoke(tmp_path, "next", problem_id, "O1", "--why", "Count before changing the price")
    assert code == 0, err
    card = load_card(tmp_path, problem_id)
    assert card["information"]["contradictions"][0]["status"] == "resolved"
    assert card["energy"]["next_action"]["option_id"] == "O1"
    code, _, err = invoke(tmp_path, "next", problem_id, "O9", "--why", "missing")
    assert code == 1


def test_rejects_bad_confidence_and_fills(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Validation")
    code, _, err = invoke(
        tmp_path,
        "fact",
        "add",
        problem_id,
        "--claim",
        "A claim",
        "--source",
        "a source",
        "--confidence",
        "certain",
    )
    assert code == 1
    assert "confidence" in err
    card = load_card(tmp_path, problem_id)
    assert card["information"]["facts"] == []
    code, _, err = invoke(
        tmp_path,
        "unknown",
        "add",
        problem_id,
        "--question",
        "Which part?",
        "--fills",
        "magic",
    )
    assert code == 1
    assert "fills" in err


def test_slug_dedup(tmp_path: Path) -> None:
    first = new_id(tmp_path, "Sample problem")
    second = new_id(tmp_path, "Sample problem")
    assert first == "sample-problem"
    assert second == "sample-problem-2"


def test_pie_root_env(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("PIE_ROOT", str(tmp_path))
    out, err = io_strings()
    code = run(["new", "From env"], out=out, err=err)
    assert code == 0, err.getvalue()
    assert any(path.is_dir() for path in (tmp_path / "problems").iterdir())


def test_root_flag_overrides_env(tmp_path: Path, monkeypatch) -> None:
    other = tmp_path / "other"
    other.mkdir()
    chosen = tmp_path / "chosen"
    chosen.mkdir()
    monkeypatch.setenv("PIE_ROOT", str(other))
    code, _, err = invoke(chosen, "new", "From flag")
    assert code == 0, err
    assert (chosen / "problems").exists()
    assert not (other / "problems").exists()


def test_missing_problem_json_error(tmp_path: Path) -> None:
    code, payload, err = invoke_json(tmp_path, "show", "missing-card")
    assert code == 1
    assert payload["ok"] is False
    assert payload["code"] == 1
    assert "unknown problem" in payload["error"]
    assert err == ""


def test_json_flag_before_command(tmp_path: Path) -> None:
    out, err = io_strings()
    code = run(["--json", "--root", str(tmp_path), "new", "Flag order"], out=out, err=err)
    assert code == 0, err.getvalue()
    payload = json.loads(out.getvalue())
    assert payload["id"] == "flag-order"


def test_usage_exit_code(tmp_path: Path) -> None:
    code, _, err = invoke(tmp_path, "fact")
    assert code == 2
    assert err.startswith("error:")


def test_module_entrypoint(tmp_path: Path) -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "pie", "new", "Module entry", "--root", str(tmp_path), "--json"],
        cwd=REPO,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    payload = json.loads(proc.stdout)
    assert payload["id"] == "module-entry"


def test_help_lists_diagnose() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "pie", "--help"],
        cwd=REPO,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert proc.returncode == 0
    assert "diagnose" in proc.stdout
    assert "approve" in proc.stdout


def io_strings():
    import io

    return io.StringIO(), io.StringIO()
