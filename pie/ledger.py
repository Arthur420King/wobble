"""Append-only JSONL ledger for one problem card.

Lines are only ever appended. Do not open the ledger with mode ``w`` or
rewrite earlier lines. Appends take an exclusive ``fcntl.flock`` so two
processes cannot interleave a line.
"""

from __future__ import annotations

import fcntl
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class PieError(Exception):
    """A command failed. ``code`` is the process exit code."""

    def __init__(self, message: str, code: int = 1) -> None:
        super().__init__(message)
        self.message = message
        self.code = code


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def problem_dir(root: Path, problem_id: str) -> Path:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", problem_id):
        raise PieError(f"invalid id: {problem_id}", 1)
    return Path(root) / "problems" / problem_id


def ledger_path(root: Path, problem_id: str) -> Path:
    return problem_dir(root, problem_id) / "ledger.jsonl"


def append_event(
    root: Path,
    problem_id: str,
    actor: str,
    event: str,
    detail: Any,
) -> dict[str, Any]:
    path = ledger_path(root, problem_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": utc_now(),
        "actor": actor,
        "event": event,
        "detail": detail,
    }
    line = json.dumps(record, ensure_ascii=False) + "\n"
    with path.open("a", encoding="utf-8") as handle:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            handle.write(line)
            handle.flush()
            os.fsync(handle.fileno())
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
    return record


def read_events(root: Path, problem_id: str) -> list[dict[str, Any]]:
    path = ledger_path(root, problem_id)
    if not path.exists():
        return []
    events: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        fcntl.flock(handle.fileno(), fcntl.LOCK_SH)
        try:
            text = handle.read()
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
    for line_no, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise PieError(f"ledger line {line_no} is not valid JSON", 1) from exc
        if not isinstance(item, dict):
            raise PieError(f"ledger line {line_no} is not an object", 1)
        events.append(item)
    return events


def executed_spend(events: list[dict[str, Any]]) -> float:
    total = 0.0
    for event in events:
        if event.get("event") not in {"EXECUTED", "EXECUTED_IN_SANDBOX"}:
            continue
        detail = event.get("detail") or {}
        if not isinstance(detail, dict):
            continue
        cost = detail.get("cost_usd") or 0
        try:
            total += float(cost)
        except (TypeError, ValueError):
            continue
    return total


def next_request_id(events: list[dict[str, Any]]) -> str:
    highest = 0
    for event in events:
        if event.get("event") != "APPROVAL_REQUESTED":
            continue
        detail = event.get("detail") or {}
        if not isinstance(detail, dict):
            continue
        match = re.fullmatch(r"R(\d+)", str(detail.get("request_id", "")))
        if match:
            highest = max(highest, int(match.group(1)))
    return f"R{highest + 1}"


def find_request(events: list[dict[str, Any]], request_id: str) -> dict[str, Any] | None:
    found: dict[str, Any] | None = None
    for event in events:
        if event.get("event") != "APPROVAL_REQUESTED":
            continue
        detail = event.get("detail") or {}
        if isinstance(detail, dict) and detail.get("request_id") == request_id:
            found = event
    return found


def request_settled(events: list[dict[str, Any]], request_id: str) -> bool:
    for event in events:
        if event.get("event") not in {"APPROVED", "EXECUTED"}:
            continue
        detail = event.get("detail") or {}
        if isinstance(detail, dict) and detail.get("request_id") == request_id:
            return True
    return False
