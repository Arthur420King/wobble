"""Act, budget, and the human approval gate."""

from __future__ import annotations

import os
import pty
import subprocess
import sys
from pathlib import Path

from pie.ledger import executed_spend, read_events
from tests.support import invoke, invoke_json, new_id, strong_card, write_policy

REPO = Path(__file__).resolve().parents[1]


def _add_option(
    root: Path,
    problem_id: str,
    action: str,
    cost: str,
    klass: str,
    risk: str = "low",
    reversible: str = "true",
) -> None:
    code, _, err = invoke(
        root,
        "set",
        problem_id,
        "perception.success_test",
        "Count is at least 1 by 2026-04-01",
    )
    assert code == 0, err
    code, _, err = invoke(
        root,
        "option",
        "add",
        problem_id,
        "--action",
        action,
        "--cost",
        cost,
        "--hours",
        "1",
        "--risk",
        risk,
        "--reversible",
        reversible,
        "--class",
        klass,
    )
    assert code == 0, err


def test_act_allowed(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Allowed read")
    _add_option(tmp_path, problem_id, "Read the notes", "0", "read")
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 0, err
    assert payload["status"] == "EXECUTED"
    events = read_events(tmp_path, problem_id)
    assert any(event["event"] == "EXECUTED" and event["actor"] == "agent" for event in events)
    assert executed_spend(events) == 0


def test_act_forbidden(tmp_path: Path) -> None:
    write_policy(tmp_path, forbidden_classes=["external"])
    problem_id = new_id(tmp_path, "Forbidden external")
    _add_option(tmp_path, problem_id, "Email the board", "0", "external")
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 2
    assert payload["status"] == "DENIED"
    assert payload["reason"] == "forbidden class"
    events = read_events(tmp_path, problem_id)
    assert any(event["event"] == "DENIED" for event in events)
    assert not any(event["event"] == "EXECUTED" for event in events)


def test_act_class_not_allowed(tmp_path: Path) -> None:
    write_policy(tmp_path, allowed_classes=["read"])
    problem_id = new_id(tmp_path, "Write blocked")
    _add_option(tmp_path, problem_id, "Edit the file", "0", "write")
    code, payload, _ = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 2
    assert payload["reason"] == "class not allowed"


def test_act_spend_needs_approval(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Spend request")
    _add_option(tmp_path, problem_id, "Pay the filing fee", "10", "spend", risk="med", reversible="false")
    code, payload, _ = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 3
    assert payload["status"] == "NEEDS_APPROVAL"
    assert payload["request_id"] == "R1"
    assert "class spend requires approval" in payload["reasons"]
    events = read_events(tmp_path, problem_id)
    assert any(event["event"] == "APPROVAL_REQUESTED" for event in events)
    assert executed_spend(events) == 0


def test_act_over_per_action_cap(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Over cap")
    _add_option(tmp_path, problem_id, "Buy a tray of samples", "25", "read")
    code, payload, _ = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 3
    assert "cost over per-action cap" in payload["reasons"]


def test_act_domain_not_allowlisted(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Off list domain")
    _add_option(tmp_path, problem_id, "Read https://evil.example/notes", "0", "read")
    code, payload, _ = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 3
    assert any("evil.example" in reason for reason in payload["reasons"])


def test_act_domain_allowlisted_suffix(tmp_path: Path) -> None:
    write_policy(tmp_path, allowlist_domains=["docs.example.org"])
    problem_id = new_id(tmp_path, "Allowlisted domain")
    _add_option(tmp_path, problem_id, "Read https://www.docs.example.org/guide", "0", "read")
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 0, err
    assert payload["status"] == "EXECUTED"


def test_over_budget_denies_before_approval(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Too expensive")
    _add_option(tmp_path, problem_id, "Pay the vendor", "500", "spend", risk="high", reversible="false")
    code, payload, _ = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 2
    assert payload["status"] == "DENIED"
    assert payload["reason"] == "over total budget"


def test_budget_cap_cumulative(tmp_path: Path) -> None:
    write_policy(tmp_path, per_action_cap_usd=100, total_cap_usd=100, requires_approval_classes=[])
    problem_id = new_id(tmp_path, "Running total")
    _add_option(tmp_path, problem_id, "Buy materials", "60", "read")
    code, _, err = invoke(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 0, err
    code, payload, _ = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 2
    assert payload["reason"] == "over total budget"
    assert executed_spend(read_events(tmp_path, problem_id)) == 60


def test_exact_budget_boundary(tmp_path: Path) -> None:
    write_policy(tmp_path, per_action_cap_usd=100, total_cap_usd=100, requires_approval_classes=[])
    problem_id = new_id(tmp_path, "Exact cap")
    _add_option(tmp_path, problem_id, "First half", "50", "read")
    _add_option(tmp_path, problem_id, "One more dollar", "1", "read")
    assert invoke(tmp_path, "act", problem_id, "--option", "O1")[0] == 0
    assert invoke(tmp_path, "act", problem_id, "--option", "O1")[0] == 0
    code, payload, _ = invoke_json(tmp_path, "act", problem_id, "--option", "O2")
    assert code == 2
    assert payload["reason"] == "over total budget"
    assert executed_spend(read_events(tmp_path, problem_id)) == 100


def _pending(root: Path) -> str:
    problem_id = new_id(root, "Needs a human")
    _add_option(root, problem_id, "Pay the filing fee", "10", "spend", risk="med", reversible="false")
    code, _, err = invoke(root, "act", problem_id, "--option", "O1")
    assert code == 3, err
    return problem_id


def test_approve_refused_without_env_or_tty(tmp_path: Path, monkeypatch) -> None:
    problem_id = _pending(tmp_path)
    ledger = tmp_path / "problems" / problem_id / "ledger.jsonl"
    before = ledger.read_bytes()
    monkeypatch.setattr("pie.cli.stdin_is_tty", lambda: True)
    monkeypatch.delenv("PIE_HUMAN_APPROVAL", raising=False)
    code, _, err = invoke(tmp_path, "approve", problem_id, "R1", "--actor", "agent")
    assert code == 2
    assert "approval refused" in err
    assert ledger.read_bytes() == before

    monkeypatch.setenv("PIE_HUMAN_APPROVAL", "1")
    monkeypatch.setattr("pie.cli.stdin_is_tty", lambda: False)
    code, _, err = invoke(tmp_path, "approve", problem_id, "R1", "--actor", "human")
    assert code == 2
    assert "approval refused" in err
    assert ledger.read_bytes() == before
    assert not any(event["event"] == "APPROVED" for event in read_events(tmp_path, problem_id))


def test_approve_with_tty_and_env_records_human(tmp_path: Path, monkeypatch) -> None:
    problem_id = _pending(tmp_path)
    monkeypatch.setattr("pie.cli.stdin_is_tty", lambda: True)
    monkeypatch.setenv("PIE_HUMAN_APPROVAL", "1")
    code, payload, err = invoke_json(tmp_path, "approve", problem_id, "R1", "--actor", "agent")
    assert code == 0, err
    assert payload["status"] == "APPROVED"
    events = read_events(tmp_path, problem_id)
    approved = [event for event in events if event["event"] == "APPROVED"]
    executed = [event for event in events if event["event"] == "EXECUTED"]
    assert approved[0]["actor"] == "human"
    assert executed[0]["actor"] == "human"
    assert executed[0]["detail"]["request_id"] == "R1"
    assert executed_spend(events) == 10
    code, _, err = invoke(tmp_path, "approve", problem_id, "R1")
    assert code == 1
    assert "already settled" in err


def test_subprocess_agent_cannot_approve(tmp_path: Path) -> None:
    problem_id = _pending(tmp_path)
    env = os.environ.copy()
    env["PIE_HUMAN_APPROVAL"] = "1"
    env.pop("PIE_ROOT", None)
    proc = subprocess.run(
        [sys.executable, "-m", "pie", "approve", problem_id, "R1", "--root", str(tmp_path), "--actor", "agent"],
        cwd=REPO,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        text=True,
        timeout=20,
        check=False,
    )
    assert proc.returncode == 2
    assert "approval refused" in proc.stderr
    assert not any(event["event"] == "APPROVED" for event in read_events(tmp_path, problem_id))


def test_approve_on_real_tty(tmp_path: Path) -> None:
    problem_id = _pending(tmp_path)
    master, slave = pty.openpty()
    env = os.environ.copy()
    env["PIE_HUMAN_APPROVAL"] = "1"
    env.pop("PIE_ROOT", None)
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "pie", "approve", problem_id, "R1", "--root", str(tmp_path)],
            cwd=REPO,
            stdin=slave,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            text=True,
            timeout=20,
            check=False,
        )
    finally:
        os.close(master)
        os.close(slave)
    assert proc.returncode == 0, proc.stderr
    events = read_events(tmp_path, problem_id)
    assert any(event["event"] == "APPROVED" and event["actor"] == "human" for event in events)
    assert executed_spend(events) == 10


def test_warning_does_not_block_act(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Warning stays open")
    code, _, err = invoke(tmp_path, "contra", "add", problem_id, "--a", "August", "--b", "November")
    assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 0, err
    assert payload["status"] == "EXECUTED"
    assert payload["layer"] == "policy"


def test_lint_error_blocks_act(tmp_path: Path) -> None:
    problem_id = strong_card(tmp_path, "Lint blocks act")
    code, _, err = invoke(tmp_path, "set", problem_id, "perception.success_test", "be better")
    assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 1, err
    assert payload["status"] == "REFUSED"
    assert any(item["code"] == "unmeasurable-success-test" for item in payload["error_ids"])
    events = read_events(tmp_path, problem_id)
    assert any(event["event"] == "REFUSED" for event in events)
    assert not any(event["event"] == "EXECUTED" for event in events)


def test_unknown_option_and_request(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Missing ids")
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 1, err
    assert payload["status"] == "REFUSED"
    assert payload["layer"] == "policy"
    assert any(item["code"] == "unmeasurable-success-test" for item in payload["error_ids"])
    code, _, err = invoke(
        tmp_path,
        "set",
        problem_id,
        "perception.success_test",
        "Count is at least 1 by 2026-04-01",
    )
    assert code == 0, err
    code, _, err = invoke(tmp_path, "act", problem_id, "--option", "O1")
    assert code == 1
    assert "unknown option" in err
    code, _, err = invoke(tmp_path, "approve", problem_id, "R9")
    assert code == 2
