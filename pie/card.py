"""Problem card storage and edits."""

from __future__ import annotations

import json
import os
import re
import tempfile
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
        "assessments": {
            "perception": [],
            "information": [],
            "energy": [],
        },
        "history": [],
    }


def save_card(root: Path, card: dict[str, Any]) -> None:
    """Write card.json by replacing a temp file in the same directory.

    ``os.replace`` is atomic on the same filesystem, so a reader never sees a
    half-written card.
    """
    path = card_path(root, card["id"])
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(card, indent=2, ensure_ascii=False) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=".card.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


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


def set_field(
    root: Path,
    problem_id: str,
    path: str,
    raw_value: str,
    actor: str,
    supersede: bool = False,
) -> dict[str, Any]:
    card = load_card(root, problem_id)
    fact_match = _FACT_PATH.match(path)
    if supersede and not (fact_match and fact_match.group(2) == "claim"):
        raise PieError("--supersede applies only to a fact claim", 2)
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
    if fact_match:
        return _set_fact_field(
            root, card, fact_match.group(1), fact_match.group(2), raw_value, actor, supersede
        )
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
    blocking: bool = False,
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
        "blocking": bool(blocking),
        "status": "open",
    }
    card["information"]["unknowns"].append(unknown)
    _record(
        root,
        card,
        actor,
        "unknown_added",
        {
            "id": unknown["id"],
            "question": question,
            "fills": fills,
            "blocking": unknown["blocking"],
        },
    )
    save_card(root, card)
    return card


def resolve_unknown(
    root: Path,
    problem_id: str,
    unknown_id: str,
    note: str,
    actor: str,
) -> dict[str, Any]:
    note = note.strip()
    if not note:
        raise PieError("note is required", 1)
    card = load_card(root, problem_id)
    item = find_by_id(card["information"]["unknowns"], unknown_id, "unknown")
    if unknown_is_resolved(item):
        raise PieError(f"unknown {unknown_id} is already resolved", 1)
    item["status"] = "resolved"
    item["note"] = note
    _record(root, card, actor, "unknown_resolved", {"id": unknown_id, "note": note})
    save_card(root, card)
    return card


def add_assessment(
    root: Path,
    problem_id: str,
    part: str,
    score: int,
    why: str,
    cites: list[str],
    actor: str,
) -> dict[str, Any]:
    """Append one judgment. Earlier judgments on the same part stay on the card."""
    part = part.strip().lower()
    if part not in FILLS_VALUES:
        allowed = ", ".join(FILLS_VALUES)
        raise PieError(f"part must be one of {allowed}", 1)
    if isinstance(score, bool) or not isinstance(score, int) or score < 0 or score > 5:
        raise PieError("score must be an integer from 0 to 5", 1)
    if actor not in {"agent", "validator"}:
        raise PieError("assess actor must be agent or validator", 2)
    why = why.strip()
    cleaned = [str(cite).strip() for cite in cites if str(cite).strip()]
    card = load_card(root, problem_id)
    bucket = _assessment_lists(card, create=True)
    entry = {
        "score": score,
        "why": why,
        "cites": cleaned,
        "actor": actor,
        "ts": utc_now(),
    }
    bucket[part].append(entry)
    _record(
        root,
        card,
        actor,
        "assessed",
        {"part": part, "score": score, "why": why, "cites": cleaned},
    )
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
    command: list[str] | None = None,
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
    if command is not None:
        option["command"] = _validate_command(command)
    card["energy"]["options"].append(option)
    detail = {"id": option["id"], "action": action, "class": klass, "cost_usd": option["cost_usd"]}
    if command is not None:
        detail["command"] = option["command"]
    _record(
        root,
        card,
        actor,
        "option_added",
        detail,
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


def is_superseded(fact: dict[str, Any]) -> bool:
    return fact.get("status") == "superseded"


def active_facts(card: dict[str, Any]) -> list[dict[str, Any]]:
    """Facts that still count. Superseded facts stay on the card as memory."""
    return [
        fact
        for fact in card.get("information", {}).get("facts", [])
        if isinstance(fact, dict) and not is_superseded(fact)
    ]


def weakest_text(diagnosis: Any) -> str:
    if not isinstance(diagnosis, dict):
        return "-"
    weakest = diagnosis.get("weakest")
    if weakest is None:
        return "null"
    return str(weakest)


def parse_command_json(raw: str) -> list[str]:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise PieError(f"--command-json must be a JSON list of strings: {exc.msg}", 1) from exc
    return _validate_command(value)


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


def unknown_is_blocking(unknown: dict[str, Any]) -> bool:
    """Missing ``blocking`` is false, so cards written before the field still load."""
    return unknown.get("blocking") is True


def unknown_is_resolved(unknown: dict[str, Any]) -> bool:
    """Missing status is open. Only an explicit resolved status closes an unknown."""
    return str(unknown.get("status") or "open").strip().lower() == "resolved"


def unknown_fills(unknown: dict[str, Any]) -> str:
    return str(unknown.get("fills") or "").strip().lower()


def cite_ids(card: dict[str, Any]) -> set[str]:
    """Ids a judgment may cite: facts (including superseded), unknowns, contradictions, options."""
    found: set[str] = set()
    info = card.get("information") or {}
    energy = card.get("energy") or {}
    for key in ("facts", "unknowns", "contradictions"):
        for item in info.get(key) or []:
            if isinstance(item, dict) and str(item.get("id") or "").strip():
                found.add(str(item["id"]))
    for item in energy.get("options") or []:
        if isinstance(item, dict) and str(item.get("id") or "").strip():
            found.add(str(item["id"]))
    return found


def assessment_lists(card: dict[str, Any]) -> dict[str, list[Any]]:
    raw = card.get("assessments")
    if not isinstance(raw, dict):
        raw = {}
    lists: dict[str, list[Any]] = {}
    for part in FILLS_VALUES:
        items = raw.get(part)
        lists[part] = items if isinstance(items, list) else []
    return lists


def latest_assessment(card: dict[str, Any], part: str, actor: str) -> dict[str, Any] | None:
    found: dict[str, Any] | None = None
    for item in assessment_lists(card).get(part, []):
        if isinstance(item, dict) and item.get("actor") == actor:
            found = item
    return found


def assessment_score(item: dict[str, Any] | None) -> int | None:
    if not item:
        return None
    score = item.get("score")
    if isinstance(score, bool) or not isinstance(score, int):
        return None
    if score < 0 or score > 5:
        return None
    return score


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
    if "command" in option and _command_error(option.get("command")):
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
    lines = [
        f"{card['id']}  [{card['status']}]  weakest={weakest_text(card.get('diagnosis'))}",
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
        marker = ""
        if fact.get("status") == "superseded":
            marker = f" [superseded by {fact.get('superseded_by')}]"
        lines.append(
            f"    {fact['id']} ({fact.get('confidence')}) {fact.get('claim')} — {fact.get('source')}{marker}"
        )
    unknowns = card["information"]["unknowns"]
    lines.append("  unknowns:" if unknowns else "  unknowns: (none)")
    for unknown in unknowns:
        lines.append(
            f"    {unknown['id']} [{unknown.get('fills')}]{_unknown_mark(unknown)} {unknown.get('question')}"
        )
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
        command = option.get("command")
        extra = ""
        if isinstance(command, list) and command:
            extra = " :: " + " ".join(str(part) for part in command)
        lines.append(
            "    {id} [{klass}] ${cost} / {hours}h risk={risk} reversible={rev} {action}{extra}".format(
                id=option.get("id"),
                klass=option.get("class"),
                cost=option.get("cost_usd"),
                hours=option.get("time_hours"),
                risk=option.get("risk"),
                rev=option.get("reversible"),
                action=option.get("action"),
                extra=extra,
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
        lines.append(f"  weakest: {weakest_text(diagnosis)}")
        lines.append(f"  move: {diagnosis.get('move')}")
        lines.extend(_judgment_lines(diagnosis, "  "))
    else:
        lines.append("  (not diagnosed)")
    lines.extend(_assessment_lines(card, "  "))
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
        marker = ""
        if fact.get("status") == "superseded":
            marker = f" [superseded by {fact.get('superseded_by')}]"
        lines.append(
            f"- `{fact['id']}` ({fact.get('confidence')}, {fact.get('date')}): {fact.get('claim')} "
            f"(source: {fact.get('source')}){marker}"
        )
    if not card["information"]["facts"]:
        lines.append("- facts: (none)")
    lines.append("")
    for unknown in card["information"]["unknowns"]:
        lines.append(
            f"- unknown `{unknown['id']}` fills {unknown.get('fills')}{_unknown_mark(unknown)}: "
            f"{unknown.get('question')}"
        )
    for item in card["information"]["contradictions"]:
        lines.append(
            f"- contradiction `{item['id']}` ({item.get('status')}): {item.get('a')} <> {item.get('b')}"
        )
    lines.extend(["", "## Energy", ""])
    lines.append(f"- resources: {_join(card['energy']['resources'])}")
    for option in card["energy"]["options"]:
        command = option.get("command")
        command_text = ""
        if isinstance(command, list) and command:
            command_text = " command: `" + " ".join(str(part) for part in command) + "`"
        lines.append(
            f"- `{option.get('id')}` ({option.get('class')}, ${option.get('cost_usd')}, "
            f"{option.get('time_hours')}h, {option.get('risk')}, reversible={option.get('reversible')}): "
            f"{option.get('action')}{command_text}"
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
        lines.append(f"- weakest: {weakest_text(diagnosis)}")
        lines.append(f"- move: {diagnosis.get('move')}")
        lines.extend(_judgment_lines(diagnosis, "- "))
    else:
        lines.append("- (not diagnosed)")
    lines.extend(_assessment_lines(card, "- "))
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
    superseded = []
    for fact in card["information"]["facts"]:
        if fact.get("status") == "superseded":
            superseded.append(fact)
            continue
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
    if superseded:
        lines.append("")
        lines.append("Superseded facts:")
        for fact in superseded:
            lines.append(
                f"- `{fact.get('id')}` superseded by `{fact.get('superseded_by')}`: {fact.get('claim')}"
            )
    lines.append("")
    unknowns = card["information"]["unknowns"]
    if unknowns:
        lines.append("Unknowns:")
        for unknown in unknowns:
            lines.append(
                f"- `{unknown.get('id')}` fills {unknown.get('fills')}{_unknown_mark(unknown)}: "
                f"{unknown.get('question')}"
            )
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
    supersede: bool = False,
) -> dict[str, Any]:
    fact = find_by_id(card["information"]["facts"], fact_id, "fact")
    if field == "claim":
        if not raw_value.strip():
            raise PieError("claim is required", 1)
        if not supersede:
            raise PieError(
                f"refusing to overwrite fact {fact_id} claim; "
                "pass --supersede to keep it and add a corrected fact",
                1,
            )
        return _supersede_fact(root, card, fact, raw_value, actor)
    if field == "confidence" and raw_value.strip().lower() not in CONFIDENCE_VALUES:
        raise PieError(f"confidence must be one of {', '.join(CONFIDENCE_VALUES)}", 1)
    if field in {"source", "date"} and not raw_value.strip():
        raise PieError(f"{field} is required", 1)
    new_value = raw_value.strip().lower() if field == "confidence" else raw_value
    fact[field] = new_value
    _record(root, card, actor, "set", {"path": f"information.facts.{fact_id}.{field}", "value": new_value})
    save_card(root, card)
    return card


def _supersede_fact(
    root: Path,
    card: dict[str, Any],
    fact: dict[str, Any],
    new_claim: str,
    actor: str,
) -> dict[str, Any]:
    if fact.get("status") == "superseded":
        pointer = fact.get("superseded_by") or "a newer fact"
        raise PieError(f"fact {fact['id']} is already superseded by {pointer}", 1)
    old_claim = fact.get("claim")
    if new_claim == old_claim:
        raise PieError("claim is unchanged", 1)
    new_id = next_id(card["information"]["facts"], "F")
    new_fact = {
        "id": new_id,
        "claim": new_claim,
        "source": fact.get("source") or "",
        "confidence": fact.get("confidence") or "",
        "date": fact.get("date") or today(),
    }
    fact["status"] = "superseded"
    fact["superseded_by"] = new_id
    card["information"]["facts"].append(new_fact)
    _record(
        root,
        card,
        actor,
        "fact_superseded",
        {
            "id": fact["id"],
            "superseded_by": new_id,
            "old_claim": old_claim,
            "new_claim": new_claim,
        },
    )
    save_card(root, card)
    return card


def _command_error(command: Any) -> str | None:
    if not isinstance(command, list) or not command:
        return "command must be a non-empty list of strings"
    if not all(isinstance(item, str) and item for item in command):
        return "command must be a non-empty list of strings"
    return None


def _validate_command(command: Any) -> list[str]:
    message = _command_error(command)
    if message:
        raise PieError(message, 1)
    return list(command)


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


def _assessment_lists(card: dict[str, Any], create: bool) -> dict[str, list[Any]]:
    raw = card.get("assessments")
    if not isinstance(raw, dict):
        raw = {}
        if create:
            card["assessments"] = raw
    lists: dict[str, list[Any]] = {}
    for part in FILLS_VALUES:
        items = raw.get(part)
        if not isinstance(items, list):
            items = []
            if create:
                raw[part] = items
        lists[part] = items
    return lists


def _unknown_mark(unknown: dict[str, Any]) -> str:
    bits: list[str] = []
    if unknown.get("blocking") is True:
        bits.append("blocking")
    if str(unknown.get("status") or "").strip().lower() == "resolved":
        bits.append("resolved")
    if not bits:
        return ""
    return " " + ",".join(bits)


def _judgment_lines(diagnosis: dict[str, Any], prefix: str) -> list[str]:
    rubric = diagnosis.get("rubric")
    if not isinstance(rubric, dict):
        return []
    lines = [
        "{prefix}rubric: perception={p} information={i} energy={e}".format(
            prefix=prefix,
            p=rubric.get("perception"),
            i=rubric.get("information"),
            e=rubric.get("energy"),
        )
    ]
    judgment = diagnosis.get("judgment") if isinstance(diagnosis.get("judgment"), dict) else {}
    disagrees = diagnosis.get("validator_disagrees") if isinstance(diagnosis.get("validator_disagrees"), dict) else {}
    for part in FILLS_VALUES:
        entry = judgment.get(part) if isinstance(judgment.get(part), dict) else {}
        agent = entry.get("agent")
        validator = entry.get("validator")
        if agent is None and validator is None:
            continue
        bits = []
        if agent is not None:
            bits.append(f"agent {agent}")
        if validator is not None:
            bits.append(f"validator {validator}")
        note = ""
        if agent is not None and validator is not None:
            note = " validator disagrees" if disagrees.get(part) else " validator agrees"
        elif validator is not None:
            note = " validator not applied"
        lines.append(f"{prefix}judgment {part}: {', '.join(bits)}{note}")
    return lines


def _assessment_lines(card: dict[str, Any], prefix: str) -> list[str]:
    lists = assessment_lists(card)
    if not any(lists[part] for part in FILLS_VALUES):
        return []
    lines = [f"{prefix}assessments:"]
    for part in FILLS_VALUES:
        for item in lists[part]:
            if not isinstance(item, dict):
                continue
            cites = ",".join(str(cite) for cite in item.get("cites") or [])
            lines.append(
                f"{prefix}  {part} {item.get('actor')} {item.get('score')}: {item.get('why')}"
                + (f" [{cites}]" if cites else "")
            )
    return lines


def _or_empty(value: str) -> str:
    return value if value else "(empty)"


def _join(items: list[str]) -> str:
    if not items:
        return "(none)"
    return "; ".join(items)
