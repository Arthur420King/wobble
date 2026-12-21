"""Problem card storage and edits."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from pie.ledger import PieError, append_event, problem_dir, today, utc_now

CONFIDENCE_VALUES = ("high", "medium", "low", "inferred")
RISK_VALUES = ("low", "med", "high")
CLASS_VALUES = ("read", "write", "spend", "external")
FILLS_VALUES = ("perception", "information", "energy")
STATUS_VALUES = ("open", "solved", "abandoned")
ACTORS = ("agent", "human", "validator", "system")

_INFER_WORD = re.compile(r"\b(?:inferred|inference|inferring|infer)\b", re.IGNORECASE)
_FACT_PATH = re.compile(
    r"^information\.facts\.([A-Za-z0-9_-]+)\.(claim|source|confidence|date)$"
)
_CONTRA_PATH = re.compile(
    r"^information\.contradictions\.([A-Za-z0-9_-]+)\.(a|b|status|note)$"
)

_STRING_PATHS = {
    "title": ("title",),
    "status": ("status",),
    "perception.goal": ("perception", "goal"),
    "perception.success_test": ("perception", "success_test"),
}
_LIST_PATHS = {
    "perception.priorities": ("perception", "priorities"),
    "perception.non_goals": ("perception", "non_goals"),
    "information.constraints": ("information", "constraints"),
    "energy.resources": ("energy", "resources"),
}


def card_path(root: Path, problem_id: str) -> Path:
    return problem_dir(root, problem_id) / "card.json"


def blank_card(problem_id: str, title: str, created: str) -> dict[str, Any]:
    return {
        "id": problem_id,
        "title": title,
        "created": created,
        "status": "open",
        "perception": {
            "goal": "",
            "success_test": "",
            "priorities": [],
            "non_goals": [],
        },
        "information": {
            "facts": [],
            "unknowns": [],
            "contradictions": [],
            "constraints": [],
        },
        "energy": {
            "resources": [],
            "options": [],
            "next_action": None,
        },
        "diagnosis": None,
        "history": [],
    }


def save_card(root: Path, card: dict[str, Any]) -> None:
    path = card_path(root, card["id"])
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(card, indent=2, ensure_ascii=False) + "\n"
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(payload, encoding="utf-8")
    temporary.replace(path)


def load_card(root: Path, problem_id: str) -> dict[str, Any]:
    path = card_path(root, problem_id)
    if not path.exists():
        raise PieError(f"unknown problem: {problem_id}", 1)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise PieError(f"card.json is not valid JSON: {exc.msg}", 1) from exc
    if not isinstance(data, dict):
        raise PieError("card.json must be an object", 1)
    return data


def list_cards(root: Path) -> list[dict[str, Any]]:
    directory = Path(root) / "problems"
    if not directory.exists():
        return []
    cards: list[dict[str, Any]] = []
    for child in sorted(directory.iterdir()):
        if child.is_dir() and (child / "card.json").exists():
            cards.append(load_card(root, child.name))
    return cards


def create_problem(root: Path, title: str, actor: str) -> dict[str, Any]:
    text = title.strip()
    if not text:
        raise PieError("title is required", 1)
    problem_id = unique_slug(root, text)
    card = blank_card(problem_id, text, utc_now())
    _record(root, card, actor, "created", {"title": text})
    save_card(root, card)
    return card


def set_field(root: Path, problem_id: str, path: str, raw_value: str, actor: str) -> dict[str, Any]:
    card = load_card(root, problem_id)
    if path in _STRING_PATHS:
        if path == "status" and raw_value not in STATUS_VALUES:
            allowed = ", ".join(STATUS_VALUES)
            raise PieError(f"status must be one of {allowed}", 1)
        _assign(card, _STRING_PATHS[path], raw_value)
        _record(root, card, actor, "set", {"path": path, "value": raw_value})
        save_card(root, card)
        return card
    if path in _LIST_PATHS:
        value = _parse_string_list(path, raw_value)
        _assign(card, _LIST_PATHS[path], value)
        _record(root, card, actor, "set", {"path": path, "value": value})
        save_card(root, card)
        return card
    fact_match = _FACT_PATH.match(path)
    if fact_match:
        return _set_fact_field(root, card, fact_match.group(1), fact_match.group(2), raw_value, actor)
    contra_match = _CONTRA_PATH.match(path)
    if contra_match:
        return _set_contra_field(
            root, card, contra_match.group(1), contra_match.group(2), raw_value, actor
        )
    raise PieError(f"unknown path: {path}", 2)


def add_fact(
    root: Path,
    problem_id: str,
    claim: str,
    source: str,
    confidence: str,
    fact_date: str | None,
    actor: str,
) -> dict[str, Any]:
    claim = claim.strip()
    source = source.strip()
    confidence = confidence.strip().lower()
    if not claim:
        raise PieError("claim is required", 1)
    if not source:
        raise PieError("source is required", 1)
    if confidence not in CONFIDENCE_VALUES:
        allowed = ", ".join(CONFIDENCE_VALUES)
        raise PieError(f"confidence must be one of {allowed}", 1)
    when = (fact_date or today()).strip()
    if not when:
        raise PieError("date is required", 1)
    card = load_card(root, problem_id)
    fact = {
        "id": next_id(card["information"]["facts"], "F"),
        "claim": claim,
        "source": source,
        "confidence": confidence,
        "date": when,
    }
    card["information"]["facts"].append(fact)
    _record(root, card, actor, "fact_added", {"id": fact["id"], "claim": claim, "source": source, "confidence": confidence})
    save_card(root, card)
    return card


def add_unknown(
    root: Path,
    problem_id: str,
    question: str,
    fills: str,
    actor: str,
) -> dict[str, Any]:
    question = question.strip()
    fills = fills.strip().lower()
    if not question:
        raise PieError("question is required", 1)
    if fills not in FILLS_VALUES:
        allowed = ", ".join(FILLS_VALUES)
        raise PieError(f"fills must be one of {allowed}", 1)
    card = load_card(root, problem_id)
    unknown = {
        "id": next_id(card["information"]["unknowns"], "U"),
        "question": question,
        "fills": fills,
    }
    card["information"]["unknowns"].append(unknown)
    _record(root, card, actor, "unknown_added", {"id": unknown["id"], "question": question, "fills": fills})
    save_card(root, card)
    return card


def add_contradiction(
    root: Path,
    problem_id: str,
    side_a: str,
    side_b: str,
    actor: str,
) -> dict[str, Any]:
    side_a = side_a.strip()
    side_b = side_b.strip()
    if not side_a or not side_b:
        raise PieError("both --a and --b are required", 1)
    card = load_card(root, problem_id)
    item = {
        "id": next_id(card["information"]["contradictions"], "C"),
        "a": side_a,
        "b": side_b,
        "status": "open",
        "note": "",
    }
    card["information"]["contradictions"].append(item)
    _record(root, card, actor, "contra_added", {"id": item["id"], "a": side_a, "b": side_b})
    save_card(root, card)
    return card


def resolve_contradiction(
    root: Path,
    problem_id: str,
    contradiction_id: str,
    note: str,
    actor: str,
) -> dict[str, Any]:
    note = note.strip()
    if not note:
        raise PieError("note is required", 1)
    card = load_card(root, problem_id)
    item = find_by_id(card["information"]["contradictions"], contradiction_id, "contradiction")
    if item.get("status") == "resolved":
        raise PieError(f"contradiction {contradiction_id} is already resolved", 1)
    item["status"] = "resolved"
    item["note"] = note
    _record(root, card, actor, "contra_resolved", {"id": contradiction_id, "note": note})
    save_card(root, card)
    return card


def add_option(
    root: Path,
    problem_id: str,
    action: str,
    cost_usd: float,
    time_hours: float,
    risk: str,
    reversible: bool,
    klass: str,
    actor: str,
) -> dict[str, Any]:
    action = action.strip()
    risk = risk.strip().lower()
    klass = klass.strip().lower()
    if not action:
        raise PieError("action is required", 1)
    if cost_usd < 0:
        raise PieError("cost must be >= 0", 1)
    if time_hours < 0:
        raise PieError("hours must be >= 0", 1)
    if risk not in RISK_VALUES:
        raise PieError(f"risk must be one of {', '.join(RISK_VALUES)}", 1)
    if klass not in CLASS_VALUES:
        raise PieError(f"class must be one of {', '.join(CLASS_VALUES)}", 1)
    card = load_card(root, problem_id)
    option = {
        "id": next_id(card["energy"]["options"], "O"),
        "action": action,
        "cost_usd": _clean_number(cost_usd),
        "time_hours": _clean_number(time_hours),
        "risk": risk,
        "reversible": reversible,
        "class": klass,
    }
    card["energy"]["options"].append(option)
    _record(
        root,
        card,
        actor,
        "option_added",
        {"id": option["id"], "action": action, "class": klass, "cost_usd": option["cost_usd"]},
    )
    save_card(root, card)
    return card


def set_next(root: Path, problem_id: str, option_id: str, why: str, actor: str) -> dict[str, Any]:
    why = why.strip()
    if not why:
        raise PieError("why is required", 1)
    card = load_card(root, problem_id)
    find_by_id(card["energy"]["options"], option_id, "option")
    card["energy"]["next_action"] = {"option_id": option_id, "why": why}
    _record(root, card, actor, "next_set", {"option_id": option_id, "why": why})
    save_card(root, card)
    return card


def record(root: Path, card: dict[str, Any], actor: str, event: str, detail: Any) -> None:
    _record(root, card, actor, event, detail)


def is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def fact_is_sourced(fact: dict[str, Any]) -> bool:
    source = str(fact.get("source") or "").strip()
    confidence = str(fact.get("confidence") or "").strip().lower()
    return bool(source) and confidence in CONFIDENCE_VALUES


def inferred_marked_high(fact: dict[str, Any]) -> bool:
    """True when an inference is labelled high.

    Honest inferences use confidence ``inferred`` (or low/medium). A high label
    plus an inference mark in the source, the claim, or ``inferred: true`` is
    the failure mode.
    """
    confidence = str(fact.get("confidence") or "").strip().lower()
    if confidence in {"inferred-high", "high-inferred"}:
        return True
    if confidence != "high":
        return False
    if fact.get("inferred") is True:
        return True
    source = str(fact.get("source") or "")
    claim = str(fact.get("claim") or "")
    if _INFER_WORD.search(source):
        return True
    if re.match(r"\s*\[inferred\]", claim, flags=re.IGNORECASE):
        return True
    return False


def unknown_is_well_formed(unknown: dict[str, Any]) -> bool:
    question = str(unknown.get("question") or "").strip()
    fills = str(unknown.get("fills") or "").strip().lower()
    return bool(question) and fills in FILLS_VALUES


def option_is_complete(option: dict[str, Any]) -> bool:
    if not isinstance(option, dict):
        return False
    if not str(option.get("id") or "").strip():
        return False
    if not str(option.get("action") or "").strip():
        return False
    if not is_number(option.get("cost_usd")) or option["cost_usd"] < 0:
        return False
    if not is_number(option.get("time_hours")) or option["time_hours"] < 0:
        return False
    if option.get("risk") not in RISK_VALUES:
        return False
    if not isinstance(option.get("reversible"), bool):
        return False
    if option.get("class") not in CLASS_VALUES:
        return False
    return True


def find_by_id(items: list[dict[str, Any]], item_id: str, label: str) -> dict[str, Any]:
    for item in items:
        if item.get("id") == item_id:
            return item
    raise PieError(f"unknown {label}: {item_id}", 1)


def next_option(card: dict[str, Any]) -> dict[str, Any] | None:
    nxt = card.get("energy", {}).get("next_action")
    if not isinstance(nxt, dict):
        return None
    option_id = nxt.get("option_id")
    for option in card.get("energy", {}).get("options", []):
        if option.get("id") == option_id:
            return option
    return None


def next_id(items: list[dict[str, Any]], prefix: str) -> str:
    highest = 0
    for item in items:
        match = re.fullmatch(prefix + r"(\d+)", str(item.get("id", "")))
        if match:
            highest = max(highest, int(match.group(1)))
    return f"{prefix}{highest + 1}"


def id_sort_key(value: str) -> tuple[int, str]:
    match = re.search(r"(\d+)$", value or "")
    number = int(match.group(1)) if match else 10**9
    return (number, value or "")


def parse_bool(raw: str) -> bool:
    text = raw.strip().lower()
    if text in {"true", "yes", "1"}:
        return True
    if text in {"false", "no", "0"}:
        return False
    raise PieError("reversible must be true or false", 1)


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    slug = slug[:48].strip("-")
    return slug or "problem"


def unique_slug(root: Path, title: str) -> str:
    base = slugify(title)
    candidate = base
    number = 2
    while (Path(root) / "problems" / candidate).exists():
        suffix = f"-{number}"
        candidate = base[: 64 - len(suffix)].strip("-") + suffix
        number += 1
        if number > 1000:
            raise PieError("too many problem ids", 1)
    return candidate


def format_text(card: dict[str, Any]) -> str:
    diagnosis = card.get("diagnosis") or {}
    weakest = diagnosis.get("weakest") or "-"
    lines = [
        f"{card['id']}  [{card['status']}]  weakest={weakest}",
        card["title"],
        "",
        "PERCEPTION",
        f"  goal: {_or_empty(card['perception']['goal'])}",
        f"  success_test: {_or_empty(card['perception']['success_test'])}",
        f"  priorities: {_join(card['perception']['priorities'])}",
        f"  non_goals: {_join(card['perception']['non_goals'])}",
        "",
        "INFORMATION",
    ]
    facts = card["information"]["facts"]
    lines.append("  facts:" if facts else "  facts: (none)")
    for fact in facts:
        lines.append(
            f"    {fact['id']} ({fact.get('confidence')}) {fact.get('claim')} — {fact.get('source')}"
        )
    unknowns = card["information"]["unknowns"]
    lines.append("  unknowns:" if unknowns else "  unknowns: (none)")
    for unknown in unknowns:
        lines.append(f"    {unknown['id']} [{unknown.get('fills')}] {unknown.get('question')}")
    contras = card["information"]["contradictions"]
    lines.append("  contradictions:" if contras else "  contradictions: (none)")
    for item in contras:
        lines.append(f"    {item['id']} ({item.get('status')}) {item.get('a')} <> {item.get('b')}")
    lines.append(f"  constraints: {_join(card['information']['constraints'])}")
    lines.append("")
    lines.append("ENERGY")
    lines.append(f"  resources: {_join(card['energy']['resources'])}")
    options = card["energy"]["options"]
    lines.append("  options:" if options else "  options: (none)")
    for option in options:
        lines.append(
            "    {id} [{klass}] ${cost} / {hours}h risk={risk} reversible={rev} {action}".format(
                id=option.get("id"),
                klass=option.get("class"),
                cost=option.get("cost_usd"),
                hours=option.get("time_hours"),
                risk=option.get("risk"),
                rev=option.get("reversible"),
                action=option.get("action"),
            )
        )
    nxt = card["energy"]["next_action"]
    if nxt:
        lines.append(f"  next_action: {nxt.get('option_id')} — {nxt.get('why')}")
    else:
        lines.append("  next_action: (none)")
    lines.append("")
    lines.append("DIAGNOSIS")
    if diagnosis:
        scores = diagnosis.get("scores") or {}
        lines.append(
            "  scores: perception={p} information={i} energy={e}".format(
                p=scores.get("perception"),
                i=scores.get("information"),
                e=scores.get("energy"),
            )
        )
        lines.append(f"  weakest: {diagnosis.get('weakest')}")
        lines.append(f"  move: {diagnosis.get('move')}")
    else:
        lines.append("  (not diagnosed)")
    lines.append("")
    return "\n".join(lines)


def format_markdown(card: dict[str, Any]) -> str:
    diagnosis = card.get("diagnosis") or {}
    lines = [
        f"# {card['title']}",
        "",
        f"- id: `{card['id']}`",
        f"- status: {card['status']}",
        f"- created: {card['created']}",
        "",
        "## Perception",
        "",
        f"- goal: {card['perception']['goal'] or '(empty)'}",
        f"- success_test: {card['perception']['success_test'] or '(empty)'}",
        f"- priorities: {_join(card['perception']['priorities'])}",
        f"- non_goals: {_join(card['perception']['non_goals'])}",
        "",
        "## Information",
        "",
    ]
    for fact in card["information"]["facts"]:
        lines.append(
            f"- `{fact['id']}` ({fact.get('confidence')}, {fact.get('date')}): {fact.get('claim')} "
            f"(source: {fact.get('source')})"
        )
    if not card["information"]["facts"]:
        lines.append("- facts: (none)")
    lines.append("")
    for unknown in card["information"]["unknowns"]:
        lines.append(f"- unknown `{unknown['id']}` fills {unknown.get('fills')}: {unknown.get('question')}")
    for item in card["information"]["contradictions"]:
        lines.append(
            f"- contradiction `{item['id']}` ({item.get('status')}): {item.get('a')} <> {item.get('b')}"
        )
    lines.extend(["", "## Energy", ""])
    lines.append(f"- resources: {_join(card['energy']['resources'])}")
    for option in card["energy"]["options"]:
        lines.append(
            f"- `{option.get('id')}` ({option.get('class')}, ${option.get('cost_usd')}, "
            f"{option.get('time_hours')}h, {option.get('risk')}, reversible={option.get('reversible')}): "
            f"{option.get('action')}"
        )
    nxt = card["energy"]["next_action"]
    if nxt:
        lines.append(f"- next_action: `{nxt.get('option_id')}` — {nxt.get('why')}")
    else:
        lines.append("- next_action: (none)")
    lines.extend(["", "## Diagnosis", ""])
    if diagnosis:
        scores = diagnosis.get("scores") or {}
        lines.append(
            f"- scores: perception {scores.get('perception')}, "
            f"information {scores.get('information')}, energy {scores.get('energy')}"
        )
        lines.append(f"- weakest: {diagnosis.get('weakest')}")
        lines.append(f"- move: {diagnosis.get('move')}")
    else:
        lines.append("- (not diagnosed)")
    lines.append("")
    return "\n".join(lines)


def format_report(
    card: dict[str, Any],
    events: list[dict[str, Any]],
    findings: list[Any],
    policy: dict[str, Any],
    spent_usd: float,
) -> str:
    body = format_markdown(card)
    from pie.policy import money, remaining_usd

    lines = [body.rstrip(), "", "## Next action", ""]
    nxt = card["energy"]["next_action"]
    option = next_option(card)
    if nxt and option:
        lines.append(f"`{nxt.get('option_id')}`: {option.get('action')}")
        lines.append("")
        lines.append(f"Why: {nxt.get('why')}")
        lines.append("")
        lines.append(
            f"Cost ${money(option.get('cost_usd'))}, class `{option.get('class')}`, "
            f"remaining budget ${money(remaining_usd(spent_usd, policy))} "
            f"of ${money(policy['total_cap_usd'])} (spent ${money(spent_usd)})."
        )
    elif nxt:
        lines.append(f"`{nxt.get('option_id')}` is set but does not match an option.")
    else:
        lines.append("No next action is set.")
    lines.extend(["", "## Confidence and gaps", ""])
    counts = {name: 0 for name in CONFIDENCE_VALUES}
    for fact in card["information"]["facts"]:
        label = str(fact.get("confidence") or "")
        if label in counts:
            counts[label] += 1
        else:
            counts[label] = counts.get(label, 0) + 1
    lines.append(
        "Confidence: "
        + ", ".join(f"{name} {counts.get(name, 0)}" for name in CONFIDENCE_VALUES)
        + "."
    )
    lines.append("")
    unknowns = card["information"]["unknowns"]
    if unknowns:
        lines.append("Unknowns:")
        for unknown in unknowns:
            lines.append(f"- `{unknown.get('id')}` fills {unknown.get('fills')}: {unknown.get('question')}")
    else:
        lines.append("Unknowns: none listed.")
    open_items = [
        item for item in card["information"]["contradictions"] if item.get("status") != "resolved"
    ]
    if open_items:
        lines.append("")
        lines.append("Open contradictions:")
        for item in open_items:
            lines.append(f"- `{item.get('id')}`: {item.get('a')} <> {item.get('b')}")
    if findings:
        lines.append("")
        lines.append("Lint:")
        for finding in findings:
            lines.append(f"- {finding.level} `{finding.item_id}` {finding.code}: {finding.message}")
    else:
        lines.append("")
        lines.append("Lint: no findings.")
    lines.extend(["", "## Ledger", ""])
    if events:
        for event in events:
            detail = json.dumps(event.get("detail"), ensure_ascii=False)
            lines.append(f"- `{event.get('ts')}` {event.get('actor')} {event.get('event')} {detail}")
    else:
        lines.append("(empty)")
    lines.extend(["", "## History", ""])
    if card.get("history"):
        for event in card["history"]:
            detail = json.dumps(event.get("detail"), ensure_ascii=False)
            lines.append(f"- `{event.get('ts')}` {event.get('actor')} {event.get('event')} {detail}")
    else:
        lines.append("(empty)")
    lines.append("")
    return "\n".join(lines)


def _set_fact_field(
    root: Path,
    card: dict[str, Any],
    fact_id: str,
    field: str,
    raw_value: str,
    actor: str,
) -> dict[str, Any]:
    fact = find_by_id(card["information"]["facts"], fact_id, "fact")
    if field == "confidence" and raw_value.strip().lower() not in CONFIDENCE_VALUES:
        raise PieError(f"confidence must be one of {', '.join(CONFIDENCE_VALUES)}", 1)
    if field in {"claim", "source", "date"} and not raw_value.strip():
        raise PieError(f"{field} is required", 1)
    new_value = raw_value.strip().lower() if field == "confidence" else raw_value
    old_value = fact.get(field)
    fact[field] = new_value
    if field == "claim" and new_value != old_value:
        _record(
            root,
            card,
            actor,
            "fact_overwritten",
            {"id": fact_id, "old": old_value, "new": new_value},
        )
    else:
        _record(root, card, actor, "set", {"path": f"information.facts.{fact_id}.{field}", "value": new_value})
    save_card(root, card)
    return card


def _set_contra_field(
    root: Path,
    card: dict[str, Any],
    contradiction_id: str,
    field: str,
    raw_value: str,
    actor: str,
) -> dict[str, Any]:
    item = find_by_id(card["information"]["contradictions"], contradiction_id, "contradiction")
    old_value = item.get(field)
    item[field] = raw_value
    if field in {"a", "b", "status"}:
        _record(
            root,
            card,
            actor,
            "contradiction_overwritten",
            {"id": contradiction_id, "field": field, "old": old_value, "new": raw_value},
        )
    else:
        _record(
            root,
            card,
            actor,
            "set",
            {"path": f"information.contradictions.{contradiction_id}.{field}", "value": raw_value},
        )
    save_card(root, card)
    return card


def _record(root: Path, card: dict[str, Any], actor: str, event: str, detail: Any) -> None:
    card["history"].append(
        {"ts": utc_now(), "actor": actor, "event": event, "detail": detail}
    )
    append_event(root, card["id"], actor, event, detail)


def _assign(card: dict[str, Any], path: tuple[str, ...], value: Any) -> None:
    target = card
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value


def _parse_string_list(path: str, raw_value: str) -> list[str]:
    try:
        value = json.loads(raw_value)
    except json.JSONDecodeError as exc:
        raise PieError(f"{path} must be a JSON list: {exc.msg}", 1) from exc
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise PieError(f"{path} must be a JSON list of strings", 1)
    return value


def _clean_number(value: float) -> int | float:
    scaled = round(float(value), 2)
    if scaled == int(scaled):
        return int(scaled)
    return scaled


def _or_empty(value: str) -> str:
    return value if value else "(empty)"


def _join(items: list[str]) -> str:
    if not items:
        return "(none)"
    return "; ".join(items)
