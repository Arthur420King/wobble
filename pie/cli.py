"""Command line for the PIE Solver."""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TextIO

from pie import __version__
from pie.card import (
    ACTORS,
    add_assessment,
    add_contradiction,
    add_fact,
    add_option,
    add_unknown,
    create_problem,
    find_by_id,
    format_markdown,
    format_report,
    format_text,
    list_cards,
    load_card,
    parse_bool,
    parse_command_json,
    record,
    resolve_contradiction,
    resolve_unknown,
    save_card,
    set_field,
    set_next,
    weakest_text,
)
from pie.diagnose import apply_diagnosis
from pie.ledger import (
    PieError,
    executed_spend,
    find_request,
    next_request_id,
    problem_dir,
    read_events,
    request_settled,
)
from pie.lint import has_errors, lint_card
from pie.policy import decide, decide_approved, load_policy
from pie.sandbox import run_in_sandbox

__all__ = ["main", "run"]


class UsageError(Exception):
    pass


class PieParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise UsageError(message)


@dataclass
class Ctx:
    root: Path
    json_mode: bool
    actor: str
    out: TextIO
    err: TextIO


def stdin_is_tty() -> bool:
    try:
        return sys.stdin.isatty()
    except Exception:
        return False


def main(argv: list[str] | None = None) -> None:
    sys.exit(run(argv))


def run(
    argv: list[str] | None = None,
    out: TextIO | None = None,
    err: TextIO | None = None,
) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if out is None:
        out = sys.stdout
    if err is None:
        err = sys.stderr
    json_mode = False
    try:
        rest, flags = extract_globals(argv)
        json_mode = flags["json"]
        actor = flags["actor"] or "agent"
        if actor not in ACTORS:
            return emit_error(out, err, json_mode, f"actor must be one of {', '.join(ACTORS)}", 2)
        parser = build_parser()
        try:
            args = parser.parse_args(rest)
        except UsageError as exc:
            return emit_error(out, err, json_mode, str(exc), 2)
        ctx = Ctx(
            root=resolve_root(flags["root"]),
            json_mode=json_mode,
            actor=actor,
            out=out,
            err=err,
        )
        handler = HANDLERS[args.command]
        return handler(args, ctx)
    except PieError as exc:
        return emit_error(out, err, json_mode, exc.message, exc.code)


def extract_globals(argv: list[str]) -> tuple[list[str], dict[str, Any]]:
    rest: list[str] = []
    flags: dict[str, Any] = {"json": False, "root": None, "actor": None}
    index = 0
    while index < len(argv):
        arg = argv[index]
        if arg == "--json":
            flags["json"] = True
        elif arg in {"--root", "--actor"}:
            if index + 1 >= len(argv):
                raise PieError(f"{arg} needs a value", 2)
            flags["root" if arg == "--root" else "actor"] = argv[index + 1]
            index += 1
        elif arg.startswith("--root="):
            flags["root"] = arg.split("=", 1)[1]
        elif arg.startswith("--actor="):
            flags["actor"] = arg.split("=", 1)[1]
        else:
            rest.append(arg)
        index += 1
    return rest, flags


def resolve_root(flag: str | None) -> Path:
    if flag:
        return Path(flag).expanduser().resolve()
    env = os.environ.get("PIE_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    return Path.cwd()


def build_parser() -> PieParser:
    parser = PieParser(
        prog="pie",
        description="PIE Solver turns a problem into a Perception, Information, and Energy card.",
        epilog=(
            "Global flags (anywhere on the command line): "
            "--json, --root DIR, --actor agent|human|validator|system. "
            f"pie {__version__}."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True, parser_class=PieParser)

    new_cmd = sub.add_parser("new", help="create a problem card")
    new_cmd.add_argument("title")

    show = sub.add_parser("show", help="print a problem card")
    show.add_argument("id")
    show.add_argument("--md", action="store_true", help="print markdown")

    sub.add_parser("list", help="list problem cards")

    set_cmd = sub.add_parser("set", help="set a dotted field")
    set_cmd.add_argument("id")
    set_cmd.add_argument("path")
    set_cmd.add_argument("value")
    set_cmd.add_argument(
        "--supersede",
        action="store_true",
        help="keep a fact claim and add a corrected fact",
    )

    fact = sub.add_parser("fact", help="fact commands")
    fact_sub = fact.add_subparsers(dest="fact_cmd", required=True, parser_class=PieParser)
    fact_add = fact_sub.add_parser("add")
    fact_add.add_argument("id")
    fact_add.add_argument("--claim", required=True)
    fact_add.add_argument("--source", required=True)
    fact_add.add_argument("--confidence", required=True)
    fact_add.add_argument("--date")

    unknown = sub.add_parser("unknown", help="unknown commands")
    unknown_sub = unknown.add_subparsers(dest="unknown_cmd", required=True, parser_class=PieParser)
    unknown_add = unknown_sub.add_parser("add")
    unknown_add.add_argument("id")
    unknown_add.add_argument("--question", required=True)
    unknown_add.add_argument("--fills", required=True)
    unknown_add.add_argument(
        "--blocking",
        action="store_true",
        help="this unknown blocks a decision until it is resolved",
    )
    unknown_resolve = unknown_sub.add_parser("resolve")
    unknown_resolve.add_argument("id")
    unknown_resolve.add_argument("uid")
    unknown_resolve.add_argument("--note", required=True)

    contra = sub.add_parser("contra", help="contradiction commands")
    contra_sub = contra.add_subparsers(dest="contra_cmd", required=True, parser_class=PieParser)
    contra_add = contra_sub.add_parser("add")
    contra_add.add_argument("id")
    contra_add.add_argument("--a", required=True)
    contra_add.add_argument("--b", required=True)
    contra_resolve = contra_sub.add_parser("resolve")
    contra_resolve.add_argument("id")
    contra_resolve.add_argument("cid")
    contra_resolve.add_argument("--note", required=True)

    option = sub.add_parser("option", help="option commands")
    option_sub = option.add_subparsers(dest="option_cmd", required=True, parser_class=PieParser)
    option_add = option_sub.add_parser("add")
    option_add.add_argument("id")
    option_add.add_argument("--action", required=True)
    option_add.add_argument("--cost", required=True, type=float)
    option_add.add_argument("--hours", required=True, type=float)
    option_add.add_argument("--risk", required=True)
    option_add.add_argument("--reversible", required=True)
    option_add.add_argument("--class", dest="klass", required=True)
    option_add.add_argument(
        "--command-json",
        dest="command_json",
        help="argv as a JSON list of strings, run only inside an OpenShell sandbox",
    )

    assess = sub.add_parser("assess", help="append a judgment on one part")
    assess.add_argument("id")
    assess.add_argument("--part", required=True)
    assess.add_argument("--score", required=True, type=int)
    assess.add_argument("--why", required=True)
    assess.add_argument(
        "--cite",
        action="append",
        default=[],
        help="evidence ids, comma-separated or repeated (F1,U2,O1,C1)",
    )

    nxt = sub.add_parser("next", help="choose the next action")
    nxt.add_argument("id")
    nxt.add_argument("option_id")
    nxt.add_argument("--why", required=True)

    for name, help_text in (
        ("diagnose", "score the three parts and recommend one move"),
        ("lint", "run machine checks"),
        ("export", "write a markdown report"),
    ):
        command = sub.add_parser(name, help=help_text)
        command.add_argument("id")

    act = sub.add_parser("act", help="gate one option through lint and policy")
    act.add_argument("id")
    act.add_argument("--option", required=True)
    act.add_argument(
        "--run",
        action="store_true",
        help="after every gate passes, run the option command inside an OpenShell sandbox",
    )

    approve = sub.add_parser("approve", help="human approval of a pending request")
    approve.add_argument("id")
    approve.add_argument("request_id")

    loop = sub.add_parser("loop", help="record a result and diagnose again")
    loop.add_argument("id")
    loop.add_argument("--result", required=True)
    loop.add_argument("--source", required=True)
    loop.add_argument("--confidence", default="medium")
    return parser


def emit_error(out: TextIO, err: TextIO, json_mode: bool, message: str, code: int) -> int:
    if json_mode:
        out.write(json.dumps({"ok": False, "error": message, "code": code}, ensure_ascii=False) + "\n")
    else:
        err.write(f"error: {message}\n")
    return code


def emit(ctx: Ctx, payload: dict[str, Any], human: str) -> int:
    if ctx.json_mode:
        ctx.out.write(json.dumps(payload, ensure_ascii=False) + "\n")
    else:
        if human and not human.endswith("\n"):
            human += "\n"
        ctx.out.write(human)
    return int(payload.get("code", 0))


def cmd_new(args: argparse.Namespace, ctx: Ctx) -> int:
    card = create_problem(ctx.root, args.title, ctx.actor)
    return emit(
        ctx,
        {"ok": True, "id": card["id"], "path": f"problems/{card['id']}/card.json", "card": card},
        f"created {card['id']}",
    )


def cmd_show(args: argparse.Namespace, ctx: Ctx) -> int:
    card = load_card(ctx.root, args.id)
    if ctx.json_mode:
        payload: dict[str, Any] = {"ok": True, "card": card}
        if args.md:
            payload["markdown"] = format_markdown(card)
        return emit(ctx, payload, "")
    if args.md:
        return emit(ctx, {"ok": True}, format_markdown(card))
    return emit(ctx, {"ok": True}, format_text(card))


def cmd_list(args: argparse.Namespace, ctx: Ctx) -> int:
    cards = list_cards(ctx.root)
    summary = []
    for card in cards:
        diagnosis = card.get("diagnosis") or {}
        summary.append(
            {
                "id": card["id"],
                "title": card["title"],
                "status": card["status"],
                "weakest": diagnosis.get("weakest"),
            }
        )
    human = format_list_line(cards)
    return emit(ctx, {"ok": True, "problems": summary}, human)


def cmd_set(args: argparse.Namespace, ctx: Ctx) -> int:
    card = set_field(ctx.root, args.id, args.path, args.value, ctx.actor, args.supersede)
    if args.supersede:
        detail = card["history"][-1]["detail"]
        new_fact = card["information"]["facts"][-1]
        return emit(
            ctx,
            {
                "ok": True,
                "id": card["id"],
                "path": args.path,
                "superseded": detail["id"],
                "fact": new_fact,
            },
            f"superseded {detail['id']} -> {detail['superseded_by']}",
        )
    return emit(ctx, {"ok": True, "id": card["id"], "path": args.path}, f"set {args.path}")


def cmd_fact(args: argparse.Namespace, ctx: Ctx) -> int:
    card = add_fact(
        ctx.root,
        args.id,
        args.claim,
        args.source,
        args.confidence,
        args.date,
        ctx.actor,
    )
    fact = card["information"]["facts"][-1]
    return emit(ctx, {"ok": True, "id": card["id"], "fact": fact}, f"added {fact['id']}")


def cmd_unknown(args: argparse.Namespace, ctx: Ctx) -> int:
    if args.unknown_cmd == "resolve":
        card = resolve_unknown(ctx.root, args.id, args.uid, args.note, ctx.actor)
        return emit(
            ctx,
            {"ok": True, "id": card["id"], "unknown": args.uid, "status": "resolved"},
            f"resolved {args.uid}",
        )
    card = add_unknown(
        ctx.root,
        args.id,
        args.question,
        args.fills,
        ctx.actor,
        blocking=bool(args.blocking),
    )
    unknown = card["information"]["unknowns"][-1]
    return emit(ctx, {"ok": True, "id": card["id"], "unknown": unknown}, f"added {unknown['id']}")


def cmd_assess(args: argparse.Namespace, ctx: Ctx) -> int:
    cites = parse_cites(args.cite)
    card = add_assessment(ctx.root, args.id, args.part, args.score, args.why, cites, ctx.actor)
    part = args.part.strip().lower()
    entry = card["assessments"][part][-1]
    return emit(
        ctx,
        {"ok": True, "id": card["id"], "part": part, "assessment": entry},
        f"assessed {part} {entry['score']}",
    )


def cmd_contra(args: argparse.Namespace, ctx: Ctx) -> int:
    if args.contra_cmd == "add":
        card = add_contradiction(ctx.root, args.id, args.a, args.b, ctx.actor)
        item = card["information"]["contradictions"][-1]
        return emit(ctx, {"ok": True, "id": card["id"], "contradiction": item}, f"added {item['id']}")
    card = resolve_contradiction(ctx.root, args.id, args.cid, args.note, ctx.actor)
    return emit(
        ctx,
        {"ok": True, "id": card["id"], "contradiction": args.cid, "status": "resolved"},
        f"resolved {args.cid}",
    )


def cmd_option(args: argparse.Namespace, ctx: Ctx) -> int:
    command = parse_command_json(args.command_json) if args.command_json else None
    card = add_option(
        ctx.root,
        args.id,
        args.action,
        args.cost,
        args.hours,
        args.risk,
        parse_bool(args.reversible),
        args.klass,
        ctx.actor,
        command,
    )
    option = card["energy"]["options"][-1]
    return emit(ctx, {"ok": True, "id": card["id"], "option": option}, f"added {option['id']}")


def cmd_next(args: argparse.Namespace, ctx: Ctx) -> int:
    card = set_next(ctx.root, args.id, args.option_id, args.why, ctx.actor)
    return emit(
        ctx,
        {"ok": True, "id": card["id"], "next_action": card["energy"]["next_action"]},
        f"next {args.option_id}",
    )


def cmd_diagnose(args: argparse.Namespace, ctx: Ctx) -> int:
    card = apply_diagnosis(ctx.root, args.id, ctx.actor)
    diagnosis = card["diagnosis"]
    return emit(ctx, {"ok": True, "id": card["id"], "diagnosis": diagnosis}, format_diagnosis(diagnosis))


def cmd_lint(args: argparse.Namespace, ctx: Ctx) -> int:
    card = load_card(ctx.root, args.id)
    policy = load_policy(ctx.root)
    spent = executed_spend(read_events(ctx.root, args.id))
    findings = lint_card(card, policy, spent)
    payload = {
        "ok": not has_errors(findings),
        "id": args.id,
        "error_count": sum(1 for item in findings if item.level == "ERROR"),
        "warning_count": sum(1 for item in findings if item.level == "WARN"),
        "findings": [
            {"level": item.level, "id": item.item_id, "code": item.code, "message": item.message}
            for item in findings
        ],
    }
    if findings:
        human = "\n".join(item.line() for item in findings) + "\n"
    else:
        human = "ok\n"
    code = 1 if has_errors(findings) else 0
    payload["code"] = code
    emit(ctx, payload, human)
    return code


def cmd_act(args: argparse.Namespace, ctx: Ctx) -> int:
    # Lint runs before policy and before any sandbox exec. There is no bypass flag.
    card = load_card(ctx.root, args.id)
    policy = load_policy(ctx.root)
    spent = executed_spend(read_events(ctx.root, args.id))
    findings = lint_card(card, policy, spent)
    errors = [item for item in findings if item.level == "ERROR"]
    if errors:
        detail = {
            "option_id": args.option,
            "error_ids": [{"id": item.item_id, "code": item.code} for item in errors],
        }
        record(ctx.root, card, ctx.actor, "REFUSED", detail)
        save_card(ctx.root, card)
        codes = ", ".join(item.code for item in errors)
        return emit(
            ctx,
            {"ok": False, "status": "REFUSED", "code": 1, "layer": "policy", **detail},
            f"REFUSED {args.option}: lint errors: {codes}",
        )
    option = find_by_id(card["energy"]["options"], args.option, "option")
    decision = decide(option, policy, spent)
    base = {
        "option_id": option["id"],
        "action": option["action"],
        "cost_usd": option["cost_usd"],
        "class": option["class"],
    }
    if decision.status == "DENIED":
        detail = {**base, "reason": decision.reason}
        record(ctx.root, card, ctx.actor, "DENIED", detail)
        save_card(ctx.root, card)
        return emit(
            ctx,
            {"ok": False, "status": "DENIED", "code": 2, "layer": "policy", **detail},
            f"DENIED {option['id']}: {decision.reason}",
        )
    if decision.status == "NEEDS_APPROVAL":
        request_id = next_request_id(read_events(ctx.root, args.id))
        detail = {**base, "request_id": request_id, "reasons": decision.reasons}
        record(ctx.root, card, ctx.actor, "APPROVAL_REQUESTED", detail)
        save_card(ctx.root, card)
        reason = "; ".join(decision.reasons)
        return emit(
            ctx,
            {"ok": False, "status": "NEEDS_APPROVAL", "code": 3, "layer": "policy", **detail},
            f"NEEDS_APPROVAL {request_id}: {reason}",
        )
    if args.run:
        return _act_run(ctx, card, option, base)
    detail = {**base, "request_id": None}
    record(ctx.root, card, ctx.actor, "EXECUTED", detail)
    save_card(ctx.root, card)
    return emit(
        ctx,
        {"ok": True, "status": "EXECUTED", "code": 0, "layer": "policy", **detail},
        f"EXECUTED {option['id']}",
    )


def _act_run(ctx: Ctx, card: dict[str, Any], option: dict[str, Any], base: dict[str, Any]) -> int:
    command = option.get("command")
    if not isinstance(command, list) or not command:
        detail = {**base, "reason": "option has no command"}
        record(ctx.root, card, ctx.actor, "REFUSED", detail)
        save_card(ctx.root, card)
        return emit(
            ctx,
            {"ok": False, "status": "REFUSED", "code": 1, "layer": "sandbox", **detail},
            f"REFUSED {option['id']}: option has no command",
        )
    if not os.environ.get("PIE_SANDBOX", "").strip():
        detail = {**base, "reason": "will not run outside a sandbox"}
        record(ctx.root, card, ctx.actor, "REFUSED", detail)
        save_card(ctx.root, card)
        return emit(
            ctx,
            {
                "ok": False,
                "status": "REFUSED",
                "code": 2,
                "layer": "sandbox",
                "error": "will not run outside a sandbox",
                **detail,
            },
            f"REFUSED {option['id']}: will not run outside a sandbox",
        )
    try:
        result = run_in_sandbox(list(command))
    except PieError as exc:
        detail = {**base, "reason": exc.message}
        record(ctx.root, card, ctx.actor, "REFUSED", detail)
        save_card(ctx.root, card)
        return emit(
            ctx,
            {
                "ok": False,
                "status": "REFUSED",
                "code": exc.code,
                "layer": "sandbox",
                "error": exc.message,
                **detail,
            },
            f"REFUSED {option['id']}: {exc.message}",
        )
    if result.denial is not None:
        denial = dict(result.denial)
        for key in ("rule", "method", "path", "host"):
            denial.setdefault(key, None)
        detail = {
            **base,
            "exit_code": result.exit_code,
            "output": result.output,
            "denial": denial,
        }
        record(ctx.root, card, ctx.actor, "BLOCKED_BY_SANDBOX", detail)
        save_card(ctx.root, card)
        rule = denial.get("rule") or ""
        suffix = f" {rule}" if rule else ""
        return emit(
            ctx,
            {
                "ok": False,
                "status": "BLOCKED_BY_SANDBOX",
                "code": 4,
                "layer": "sandbox",
                **detail,
            },
            f"BLOCKED_BY_SANDBOX {option['id']}: policy_denied{suffix}",
        )
    detail = {
        **base,
        "exit_code": result.exit_code,
        "output": result.output,
        "command": list(command),
    }
    record(ctx.root, card, ctx.actor, "EXECUTED_IN_SANDBOX", detail)
    save_card(ctx.root, card)
    return emit(
        ctx,
        {
            "ok": True,
            "status": "EXECUTED_IN_SANDBOX",
            "code": 0,
            "layer": "sandbox",
            **detail,
        },
        f"EXECUTED_IN_SANDBOX {option['id']} exit {result.exit_code}",
    )


def cmd_approve(args: argparse.Namespace, ctx: Ctx) -> int:
    # The actor flag cannot grant approval. A human terminal and the env var must both be present.
    if os.environ.get("PIE_HUMAN_APPROVAL") != "1" or not stdin_is_tty():
        raise PieError(
            "approval refused: set PIE_HUMAN_APPROVAL=1 and run from a terminal (agents cannot approve)",
            2,
        )
    card = load_card(ctx.root, args.id)
    events = read_events(ctx.root, args.id)
    request = find_request(events, args.request_id)
    if request is None:
        raise PieError(f"unknown approval request: {args.request_id}", 1)
    if request_settled(events, args.request_id):
        raise PieError(f"approval request {args.request_id} is already settled", 1)
    detail = request.get("detail") or {}
    option = find_by_id(card["energy"]["options"], str(detail.get("option_id")), "option")
    policy = load_policy(ctx.root)
    spent = executed_spend(events)
    decision = decide_approved(option, policy, spent)
    if decision.status == "DENIED":
        denied = {
            "option_id": option["id"],
            "action": option["action"],
            "cost_usd": option["cost_usd"],
            "class": option["class"],
            "request_id": args.request_id,
            "reason": decision.reason,
        }
        record(ctx.root, card, "human", "DENIED", denied)
        save_card(ctx.root, card)
        return emit(
            ctx,
            {"ok": False, "status": "DENIED", "code": 2, **denied},
            f"DENIED {option['id']}: {decision.reason}",
        )
    approved = {"request_id": args.request_id, "option_id": option["id"]}
    record(ctx.root, card, "human", "APPROVED", approved)
    executed = {
        "option_id": option["id"],
        "action": option["action"],
        "cost_usd": option["cost_usd"],
        "class": option["class"],
        "request_id": args.request_id,
    }
    record(ctx.root, card, "human", "EXECUTED", executed)
    save_card(ctx.root, card)
    return emit(
        ctx,
        {"ok": True, "status": "APPROVED", "code": 0, **executed},
        f"APPROVED {args.request_id} EXECUTED {option['id']}",
    )


def cmd_loop(args: argparse.Namespace, ctx: Ctx) -> int:
    card = add_fact(
        ctx.root,
        args.id,
        args.result,
        args.source,
        args.confidence,
        None,
        ctx.actor,
    )
    fact_id = card["information"]["facts"][-1]["id"]
    card = apply_diagnosis(ctx.root, args.id, ctx.actor)
    diagnosis = card["diagnosis"]
    record(
        ctx.root,
        card,
        ctx.actor,
        "looped",
        {
            "fact_id": fact_id,
            "result": args.result,
            "weakest": diagnosis["weakest"],
            "move": diagnosis["move"],
        },
    )
    save_card(ctx.root, card)
    human = (
        f"fact: {fact_id}\n"
        f"weakest: {weakest_text(diagnosis)}\n"
        f"move: {diagnosis['move']}\n"
        f"scores: perception={diagnosis['scores']['perception']} "
        f"information={diagnosis['scores']['information']} "
        f"energy={diagnosis['scores']['energy']}\n"
    )
    return emit(
        ctx,
        {"ok": True, "id": card["id"], "fact_id": fact_id, "diagnosis": diagnosis},
        human,
    )


def cmd_export(args: argparse.Namespace, ctx: Ctx) -> int:
    card = load_card(ctx.root, args.id)
    policy = load_policy(ctx.root)
    events = read_events(ctx.root, args.id)
    spent = executed_spend(events)
    findings = lint_card(card, policy, spent)
    report = format_report(card, events, findings, policy, spent)
    path = problem_dir(ctx.root, args.id) / "report.md"
    path.write_text(report, encoding="utf-8")
    relative = f"problems/{args.id}/report.md"
    return emit(ctx, {"ok": True, "id": args.id, "path": relative}, relative)


def format_diagnosis(diagnosis: dict[str, Any]) -> str:
    rubric = diagnosis.get("rubric") or diagnosis["scores"]
    judgment = diagnosis.get("judgment") or {}
    gaps = diagnosis.get("disagreement") or {}
    lines = []
    for part in ("perception", "information", "energy"):
        entry = judgment.get(part) or {}
        lines.append(
            f"{part}: rubric {rubric[part]}, "
            f"{_judgment_text(entry.get('agent'), entry.get('validator'), gaps.get(part))}, "
            f"final {diagnosis['scores'][part]}"
        )
    lines.extend(
        [
            f"weakest: {weakest_text(diagnosis)}",
            f"move: {diagnosis['move']}",
            "evidence:",
        ]
    )
    for part in ("perception", "information", "energy"):
        lines.append(f"  {part}:")
        for item in diagnosis["evidence"][part]:
            lines.append(f"    {item}")
    return "\n".join(lines) + "\n"


def _judgment_text(agent: Any, validator: Any, gap: Any) -> str:
    pieces: list[str] = []
    if agent is not None:
        pieces.append(f"agent {agent}")
    if validator is not None:
        pieces.append(f"validator {validator}")
    if not pieces:
        return "judgment none"
    text = "judgment " + ", ".join(pieces)
    if agent is not None and validator is not None:
        if gap:
            text += f", validator disagrees by {gap}"
        else:
            text += ", validator agrees"
    elif validator is not None:
        text += ", validator not applied"
    return text


def parse_cites(values: list[str] | None) -> list[str]:
    cites: list[str] = []
    for raw in values or []:
        for piece in str(raw).split(","):
            text = piece.strip()
            if text:
                cites.append(text)
    return cites


HANDLERS = {
    "new": cmd_new,
    "show": cmd_show,
    "list": cmd_list,
    "set": cmd_set,
    "fact": cmd_fact,
    "unknown": cmd_unknown,
    "contra": cmd_contra,
    "option": cmd_option,
    "next": cmd_next,
    "assess": cmd_assess,
    "diagnose": cmd_diagnose,
    "lint": cmd_lint,
    "act": cmd_act,
    "approve": cmd_approve,
    "loop": cmd_loop,
    "export": cmd_export,
}


def format_list_line(cards: list[dict[str, Any]]) -> str:
    if not cards:
        return "(no problems)\n"
    lines = []
    for card in cards:
        lines.append(
            f"{card['id']}  {card['status']}  weakest={weakest_text(card.get('diagnosis'))}  {card['title']}"
        )
    return "\n".join(lines) + "\n"
