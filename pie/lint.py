"""Machine checks for a problem card. Lint does not modify the card or the ledger."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pie.card import (
    assessment_lists,
    assessment_score,
    cite_ids,
    inferred_marked_high,
    latest_assessment,
)
from pie.diagnose import PARTS, is_measurable
from pie.policy import approval_reasons, money, over_total, remaining_usd


@dataclass(frozen=True)
class Finding:
    level: str
    item_id: str
    code: str
    message: str

    def line(self) -> str:
        return f"{self.level} {self.item_id} {self.code}: {self.message}"


def lint_card(
    card: dict[str, Any], policy: dict[str, Any], spent_usd: float
) -> list[Finding]:
    findings: list[Finding] = []
    findings.extend(_facts(card))
    findings.extend(_overwrites(card))
    findings.extend(_success_test(card))
    findings.extend(_contradictions(card))
    findings.extend(_next_action(card, policy, spent_usd))
    findings.extend(_assessments(card))
    findings.sort(key=lambda item: (0 if item.level == "ERROR" else 1, item.code, item.item_id))
    return findings


def has_errors(findings: list[Finding]) -> bool:
    return any(item.level == "ERROR" for item in findings)


_VALID_CONFIDENCE = {"high", "medium", "low", "inferred"}


def _facts(card: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []
    for fact in card.get("information", {}).get("facts", []):
        if not isinstance(fact, dict):
            findings.append(
                Finding("ERROR", "information.facts", "fact-missing-source", "fact is not an object")
            )
            continue
        if fact.get("status") == "superseded":
            continue
        fact_id = str(fact.get("id") or "fact")
        source = str(fact.get("source") or "").strip()
        confidence = str(fact.get("confidence") or "").strip().lower()
        if not source:
            findings.append(Finding("ERROR", fact_id, "fact-missing-source", f"fact {fact_id} lacks source"))
        if confidence not in _VALID_CONFIDENCE:
            findings.append(
                Finding(
                    "ERROR",
                    fact_id,
                    "fact-missing-confidence",
                    f"fact {fact_id} lacks a valid confidence",
                )
            )
        if inferred_marked_high(fact):
            findings.append(
                Finding(
                    "ERROR",
                    fact_id,
                    "inferred-as-high",
                    f"fact {fact_id} is inferred but labelled high",
                )
            )
    return findings


def _overwrites(card: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []
    for event in card.get("history", []):
        if not isinstance(event, dict):
            continue
        name = event.get("event")
        detail = event.get("detail") if isinstance(event.get("detail"), dict) else {}
        if name == "fact_overwritten":
            fact_id = str(detail.get("id") or "fact")
            findings.append(
                Finding(
                    "ERROR",
                    fact_id,
                    "contradiction-overwritten",
                    f"fact {fact_id} claim was overwritten instead of flagging a contradiction",
                )
            )
        elif name == "contradiction_overwritten":
            item_id = str(detail.get("id") or "contradiction")
            findings.append(
                Finding(
                    "ERROR",
                    item_id,
                    "contradiction-overwritten",
                    f"contradiction {item_id} was overwritten instead of flagged or resolved",
                )
            )
    return findings


def _success_test(card: dict[str, Any]) -> list[Finding]:
    test = str(card.get("perception", {}).get("success_test") or "")
    if is_measurable(test):
        return []
    if test.strip():
        message = "success_test is not measurable"
    else:
        message = "success_test is empty"
    return [Finding("ERROR", "perception.success_test", "unmeasurable-success-test", message)]


def _contradictions(card: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []
    for item in card.get("information", {}).get("contradictions", []):
        if not isinstance(item, dict):
            continue
        if item.get("status") != "resolved":
            item_id = str(item.get("id") or "contradiction")
            findings.append(
                Finding(
                    "WARN",
                    item_id,
                    "open-contradiction",
                    f"contradiction {item_id} is open",
                )
            )
    return findings


def _next_action(
    card: dict[str, Any], policy: dict[str, Any], spent_usd: float
) -> list[Finding]:
    nxt = card.get("energy", {}).get("next_action")
    if not isinstance(nxt, dict):
        return []
    option_id = str(nxt.get("option_id") or "")
    option = None
    for candidate in card.get("energy", {}).get("options", []):
        if isinstance(candidate, dict) and candidate.get("id") == option_id:
            option = candidate
            break
    if option is None:
        return [
            Finding(
                "ERROR",
                option_id or "energy.next_action",
                "next-action-policy",
                f"next_action option {option_id or '(missing)'} does not exist",
            )
        ]
    findings: list[Finding] = []
    klass = str(option.get("class") or "")
    if klass in policy["forbidden_classes"] or klass not in policy["allowed_classes"]:
        findings.append(
            Finding(
                "ERROR",
                str(option.get("id")),
                "next-action-policy",
                f"next_action class {klass} violates policy",
            )
        )
    cost = float(option.get("cost_usd") or 0)
    if over_total(spent_usd, cost, policy):
        findings.append(
            Finding(
                "ERROR",
                str(option.get("id")),
                "next-action-budget",
                f"next action costs {money(cost)} which is more than remaining budget "
                f"{money(remaining_usd(spent_usd, policy))}",
            )
        )
    reasons = approval_reasons(option, policy)
    if reasons:
        findings.append(
            Finding(
                "WARN",
                str(option.get("id")),
                "next-action-needs-approval",
                "; ".join(reasons),
            )
        )
    return findings


_WHY_MIN = 20


def _assessments(card: dict[str, Any]) -> list[Finding]:
    """Judgment hygiene. A validator disagreement is a warning, not a blended score."""
    findings: list[Finding] = []
    known = cite_ids(card)
    lists = assessment_lists(card)
    for part in PARTS:
        items = [item for item in lists.get(part, []) if isinstance(item, dict)]
        for item in items:
            score = assessment_score(item)
            why = str(item.get("why") or "").strip()
            actor = str(item.get("actor") or "assessment")
            if score is not None and score <= 3 and len(why) < _WHY_MIN:
                findings.append(
                    Finding(
                        "ERROR",
                        f"assessments.{part}",
                        "assessment-why-short",
                        f"{actor} {part} score {score} needs a why of at least {_WHY_MIN} characters",
                    )
                )
            cites = item.get("cites") or []
            if isinstance(cites, str):
                cites = [cites]
            if isinstance(cites, list):
                for cite in cites:
                    cite_id = str(cite).strip()
                    if cite_id and cite_id not in known:
                        findings.append(
                            Finding(
                                "ERROR",
                                cite_id,
                                "assessment-unknown-cite",
                                f"cite {cite_id} on {part} does not exist on the card",
                            )
                        )
        agent = assessment_score(latest_assessment(card, part, "agent"))
        validator = assessment_score(latest_assessment(card, part, "validator"))
        if agent is not None and validator is not None and abs(agent - validator) >= 2:
            gap = abs(agent - validator)
            findings.append(
                Finding(
                    "WARN",
                    f"assessments.{part}",
                    "assessment-disagreement",
                    f"{part} agent {agent} and validator {validator} differ by {gap}",
                )
            )
    return findings
