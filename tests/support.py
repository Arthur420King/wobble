"""Helpers for driving the pie CLI inside tests."""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any

from pie.cli import run
from pie.policy import DEFAULT_POLICY


def invoke(root: Path, *args: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    code = run([*args, "--root", str(root)], out=out, err=err)
    return code, out.getvalue(), err.getvalue()


def invoke_json(root: Path, *args: str) -> tuple[int, dict[str, Any], str]:
    code, out, err = invoke(root, *args, "--json")
    payload = json.loads(out) if out.strip() else {}
    return code, payload, err


def write_policy(root: Path, **overrides: Any) -> None:
    policy = {
        "per_action_cap_usd": DEFAULT_POLICY["per_action_cap_usd"],
        "total_cap_usd": DEFAULT_POLICY["total_cap_usd"],
        "allowed_classes": list(DEFAULT_POLICY["allowed_classes"]),
        "requires_approval_classes": list(DEFAULT_POLICY["requires_approval_classes"]),
        "forbidden_classes": list(DEFAULT_POLICY["forbidden_classes"]),
        "allowlist_domains": list(DEFAULT_POLICY["allowlist_domains"]),
    }
    policy.update(overrides)
    (Path(root) / "policy.json").write_text(json.dumps(policy), encoding="utf-8")


def new_id(root: Path, title: str = "Sample problem") -> str:
    code, payload, err = invoke_json(root, "new", title)
    assert code == 0, err
    return payload["id"]


def fill_perception(root: Path, problem_id: str) -> None:
    steps = [
        ("perception.goal", "Reach a stated bar"),
        ("perception.success_test", "Score is at least 80 by 2026-04-01"),
        ("perception.priorities", '["the outcome"]'),
        ("perception.non_goals", '["do not expand scope"]'),
    ]
    for path, value in steps:
        code, _, err = invoke(root, "set", problem_id, path, value)
        assert code == 0, err


def add_sourced_facts(root: Path, problem_id: str, count: int = 3) -> None:
    for index in range(count):
        code, _, err = invoke(
            root,
            "fact",
            "add",
            problem_id,
            "--claim",
            f"Checked item {index} counts as {index + 1}",
            "--source",
            f"fictional source {index}",
            "--confidence",
            "high",
            "--date",
            "2026-03-01",
        )
        assert code == 0, err


def fill_energy(root: Path, problem_id: str) -> None:
    pairs = [
        ("Read the notes", "read"),
        ("Write the checklist", "write"),
    ]
    for action, klass in pairs:
        code, _, err = invoke(
            root,
            "option",
            "add",
            problem_id,
            "--action",
            action,
            "--cost",
            "0",
            "--hours",
            "1",
            "--risk",
            "low",
            "--reversible",
            "true",
            "--class",
            klass,
        )
        assert code == 0, err
    code, _, err = invoke(root, "next", problem_id, "O1", "--why", "Look before editing")
    assert code == 0, err
    code, _, err = invoke(root, "set", problem_id, "energy.resources", '["one afternoon"]')
    assert code == 0, err


def strong_card(root: Path, title: str = "Strong sample") -> str:
    problem_id = new_id(root, title)
    fill_perception(root, problem_id)
    add_sourced_facts(root, problem_id)
    fill_energy(root, problem_id)
    return problem_id
