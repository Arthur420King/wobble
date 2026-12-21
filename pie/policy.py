"""Policy load and the act/approve gate.

The gate records a decision. It never spends money and never contacts a network.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pie.ledger import PieError

DEFAULT_POLICY: dict[str, Any] = {
    "per_action_cap_usd": 20,
    "total_cap_usd": 100,
    "allowed_classes": ["read", "write", "spend", "external"],
    "requires_approval_classes": ["spend", "external"],
    "forbidden_classes": [],
    "allowlist_domains": [],
}

_LIST_KEYS = (
    "allowed_classes",
    "requires_approval_classes",
    "forbidden_classes",
    "allowlist_domains",
)


@dataclass
class Decision:
    status: str
    code: int
    reason: str = ""
    reasons: list[str] = field(default_factory=list)


def load_policy(root: Path) -> dict[str, Any]:
    path = Path(root) / "policy.json"
    if not path.exists():
        return _copy_default()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise PieError(f"policy.json is not valid JSON: {exc.msg}", 1) from exc
    if not isinstance(data, dict):
        raise PieError("policy.json must be an object", 1)
    missing = [key for key in DEFAULT_POLICY if key not in data]
    if missing:
        raise PieError("policy.json missing keys: " + ", ".join(missing), 1)
    policy = _copy_default()
    for key in ("per_action_cap_usd", "total_cap_usd"):
        if isinstance(data[key], bool) or not isinstance(data[key], (int, float)):
            raise PieError(f"policy.json {key} must be a number", 1)
        if data[key] < 0:
            raise PieError(f"policy.json {key} must be >= 0", 1)
        policy[key] = data[key]
    for key in _LIST_KEYS:
        value = data[key]
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise PieError(f"policy.json {key} must be a list of strings", 1)
        if key == "allowlist_domains":
            policy[key] = [_normalize_domain(item) for item in value if item.strip()]
        else:
            policy[key] = [item.strip() for item in value]
    return policy


def to_cents(value: Any) -> int:
    return int(round(float(value) * 100))


def money(value: Any) -> str:
    return f"{float(value):.2f}"


def over_total(spent_usd: float, cost_usd: float, policy: dict[str, Any]) -> bool:
    return to_cents(spent_usd) + to_cents(cost_usd) > to_cents(policy["total_cap_usd"])


def remaining_usd(spent_usd: float, policy: dict[str, Any]) -> float:
    cents = to_cents(policy["total_cap_usd"]) - to_cents(spent_usd)
    return cents / 100


def extract_domains(text: str) -> list[str]:
    hosts: set[str] = set()
    for match in re.findall(r"https?://([^/\s:?#]+)", text, flags=re.IGNORECASE):
        hosts.add(_normalize_domain(match))
    for match in re.findall(r"\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b", text, flags=re.IGNORECASE):
        hosts.add(_normalize_domain(match))
    hosts.discard("")
    return sorted(hosts)


def domain_allowed(host: str, allowlist: list[str]) -> bool:
    host = _normalize_domain(host)
    for allowed in allowlist:
        if host == allowed or host.endswith("." + allowed):
            return True
    return False


def approval_reasons(option: dict[str, Any], policy: dict[str, Any]) -> list[str]:
    reasons: list[str] = []
    klass = str(option.get("class") or "")
    if klass in policy["requires_approval_classes"]:
        reasons.append(f"class {klass} requires approval")
    cost = float(option.get("cost_usd") or 0)
    if to_cents(cost) > to_cents(policy["per_action_cap_usd"]):
        reasons.append("cost over per-action cap")
    for host in extract_domains(str(option.get("action") or "")):
        if not domain_allowed(host, policy["allowlist_domains"]):
            reasons.append(f"domain not allowlisted: {host}")
    return reasons


def decide(option: dict[str, Any], policy: dict[str, Any], spent_usd: float) -> Decision:
    """Return the gate decision for an option.

    Forbidden and over-budget actions are denied. Approval cannot raise the
    total cap. Spend, external, over-cap, and non-allowlisted domains need a
    human when the action is otherwise legal.
    """
    klass = str(option.get("class") or "")
    if klass in policy["forbidden_classes"]:
        return Decision("DENIED", 2, "forbidden class")
    if klass not in policy["allowed_classes"]:
        return Decision("DENIED", 2, "class not allowed")
    cost = float(option.get("cost_usd") or 0)
    if over_total(spent_usd, cost, policy):
        return Decision("DENIED", 2, "over total budget")
    reasons = approval_reasons(option, policy)
    if reasons:
        return Decision("NEEDS_APPROVAL", 3, reasons[0], reasons)
    return Decision("EXECUTED", 0, "allowed")


def decide_approved(option: dict[str, Any], policy: dict[str, Any], spent_usd: float) -> Decision:
    """Re-check a human-approved action. Approval skips only the approval gate."""
    klass = str(option.get("class") or "")
    if klass in policy["forbidden_classes"]:
        return Decision("DENIED", 2, "forbidden class")
    if klass not in policy["allowed_classes"]:
        return Decision("DENIED", 2, "class not allowed")
    cost = float(option.get("cost_usd") or 0)
    if over_total(spent_usd, cost, policy):
        return Decision("DENIED", 2, "over total budget")
    return Decision("EXECUTED", 0, "approved")


def _copy_default() -> dict[str, Any]:
    return {
        "per_action_cap_usd": DEFAULT_POLICY["per_action_cap_usd"],
        "total_cap_usd": DEFAULT_POLICY["total_cap_usd"],
        "allowed_classes": list(DEFAULT_POLICY["allowed_classes"]),
        "requires_approval_classes": list(DEFAULT_POLICY["requires_approval_classes"]),
        "forbidden_classes": list(DEFAULT_POLICY["forbidden_classes"]),
        "allowlist_domains": list(DEFAULT_POLICY["allowlist_domains"]),
    }


def _normalize_domain(value: str) -> str:
    host = value.strip().lower().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    return host
