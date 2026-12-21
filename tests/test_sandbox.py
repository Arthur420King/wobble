"""OpenShell sandbox execution. The fake client is a shell script, not OpenShell."""

from __future__ import annotations

from pathlib import Path

from pie.ledger import read_events
from pie.sandbox import openshell_argv
from tests.support import invoke, invoke_json, new_id, write_policy

REPO = Path(__file__).resolve().parents[1]


def _script(path: Path, body: str) -> None:
    path.write_text(body, encoding="utf-8")
    path.chmod(0o755)


def _ready(root: Path, problem_id: str) -> None:
    code, _, err = invoke(
        root,
        "set",
        problem_id,
        "perception.success_test",
        "Count is at least 1 by 2026-04-01",
    )
    assert code == 0, err


def _option(root: Path, problem_id: str, action: str, command_json: str, klass: str = "read", cost: str = "0") -> None:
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
        "low",
        "--reversible",
        "true",
        "--class",
        klass,
        "--command-json",
        command_json,
    )
    assert code == 0, err


def test_argv_uses_openshell_client(monkeypatch) -> None:
    monkeypatch.delenv("OPENSHELL_BIN", raising=False)
    monkeypatch.setenv("PIE_SANDBOX", "box")
    assert openshell_argv(["curl", "-s", "https://api.example.test/health"]) == [
        "openshell",
        "sandbox",
        "exec",
        "-n",
        "box",
        "--no-login-shell",
        "--",
        "curl",
        "-s",
        "https://api.example.test/health",
    ]


def test_run_allowed_does_not_touch_the_host(tmp_path: Path, monkeypatch) -> None:
    log = tmp_path / "argv.log"
    script = tmp_path / "openshell"
    _script(
        script,
        f"""#!/bin/sh
printf '%s\\n' "$@" > "{log}"
echo sandbox-ok
exit 0
""",
    )
    monkeypatch.setenv("OPENSHELL_BIN", str(script))
    monkeypatch.setenv("PIE_SANDBOX", "pie-box")
    problem_id = new_id(tmp_path, "Allowed sandbox")
    _ready(tmp_path, problem_id)
    marker = tmp_path / "host-marker"
    _option(tmp_path, problem_id, "Read the notes", '["touch", "%s"]' % marker)
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1", "--run")
    assert code == 0, err
    assert payload["status"] == "EXECUTED_IN_SANDBOX"
    assert payload["layer"] == "sandbox"
    assert payload["exit_code"] == 0
    assert "sandbox-ok" in payload["output"]
    assert not marker.exists()
    argv = log.read_text(encoding="utf-8").splitlines()
    assert argv[:6] == ["sandbox", "exec", "-n", "pie-box", "--no-login-shell", "--"]
    assert argv[6:] == ["touch", str(marker)]
    events = read_events(tmp_path, problem_id)
    assert events[-1]["event"] == "EXECUTED_IN_SANDBOX"
    assert events[-1]["detail"]["exit_code"] == 0


def test_run_policy_denied_exits_4(tmp_path: Path, monkeypatch) -> None:
    script = tmp_path / "openshell"
    _script(
        script,
        """#!/bin/sh
printf '%s\\n' '{"error":"policy_denied","rule":"POST /v1/transfer","method":"POST","path":"/v1/transfer","host":"api.example.test"}'
exit 0
""",
    )
    monkeypatch.setenv("OPENSHELL_BIN", str(script))
    monkeypatch.setenv("PIE_SANDBOX", "pie-box")
    problem_id = new_id(tmp_path, "Denied by sandbox")
    _ready(tmp_path, problem_id)
    _option(tmp_path, problem_id, "Record a transfer", '["curl","-X","POST"]')
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1", "--run")
    assert code == 4, err
    assert payload["status"] == "BLOCKED_BY_SANDBOX"
    assert payload["layer"] == "sandbox"
    assert '"error":"policy_denied"' in payload["output"]
    assert payload["denial"]["rule"] == "POST /v1/transfer"
    assert payload["denial"]["method"] == "POST"
    assert payload["denial"]["path"] == "/v1/transfer"
    assert payload["denial"]["host"] == "api.example.test"
    events = read_events(tmp_path, problem_id)
    assert events[-1]["event"] == "BLOCKED_BY_SANDBOX"
    assert events[-1]["detail"]["denial"]["host"] == "api.example.test"
    assert not any(event["event"] == "EXECUTED_IN_SANDBOX" for event in events)


def test_run_refuses_without_sandbox(tmp_path: Path, monkeypatch) -> None:
    marker = tmp_path / "called"
    script = tmp_path / "openshell"
    _script(script, f"#!/bin/sh\ntouch '{marker}'\nexit 0\n")
    monkeypatch.setenv("OPENSHELL_BIN", str(script))
    monkeypatch.delenv("PIE_SANDBOX", raising=False)
    problem_id = new_id(tmp_path, "No sandbox")
    _ready(tmp_path, problem_id)
    _option(tmp_path, problem_id, "Read the notes", '["echo","hi"]')
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1", "--run")
    assert code == 2, err
    assert payload["status"] == "REFUSED"
    assert payload["layer"] == "sandbox"
    assert payload["reason"] == "will not run outside a sandbox"
    assert "will not run outside a sandbox" in payload["error"]
    assert not marker.exists()
    events = read_events(tmp_path, problem_id)
    assert events[-1]["event"] == "REFUSED"
    assert events[-1]["detail"]["reason"] == "will not run outside a sandbox"


def test_run_nonzero_command_exit(tmp_path: Path, monkeypatch) -> None:
    script = tmp_path / "openshell"
    _script(script, "#!/bin/sh\necho failed-in-sandbox\nexit 7\n")
    monkeypatch.setenv("OPENSHELL_BIN", str(script))
    monkeypatch.setenv("PIE_SANDBOX", "pie-box")
    problem_id = new_id(tmp_path, "Nonzero sandbox")
    _ready(tmp_path, problem_id)
    _option(tmp_path, problem_id, "Read the notes", '["false"]')
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1", "--run")
    assert code == 0, err
    assert payload["status"] == "EXECUTED_IN_SANDBOX"
    assert payload["layer"] == "sandbox"
    assert payload["exit_code"] == 7
    assert "failed-in-sandbox" in payload["output"]
    assert read_events(tmp_path, problem_id)[-1]["detail"]["exit_code"] == 7


def test_run_does_not_skip_lint_or_approval(tmp_path: Path, monkeypatch) -> None:
    marker = tmp_path / "called"
    script = tmp_path / "openshell"
    _script(script, f"#!/bin/sh\ntouch '{marker}'\nexit 0\n")
    monkeypatch.setenv("OPENSHELL_BIN", str(script))
    monkeypatch.setenv("PIE_SANDBOX", "pie-box")
    problem_id = new_id(tmp_path, "Gates first")
    _option(tmp_path, problem_id, "Read the notes", '["echo","hi"]')
    code, payload, _ = invoke_json(tmp_path, "act", problem_id, "--option", "O1", "--run")
    assert code == 1
    assert payload["status"] == "REFUSED"
    assert payload["layer"] == "policy"
    assert not marker.exists()

    _ready(tmp_path, problem_id)
    _option(
        tmp_path,
        problem_id,
        "Pay a filing fee",
        '["echo","pay"]',
        klass="spend",
        cost="10",
    )
    code, payload, _ = invoke_json(tmp_path, "act", problem_id, "--option", "O2", "--run")
    assert code == 3
    assert payload["status"] == "NEEDS_APPROVAL"
    assert payload["layer"] == "policy"
    assert not marker.exists()

    write_policy(tmp_path, forbidden_classes=["external"])
    _option(tmp_path, problem_id, "Email the board", '["echo","mail"]', klass="external")
    code, payload, _ = invoke_json(tmp_path, "act", problem_id, "--option", "O3", "--run")
    assert code == 2
    assert payload["status"] == "DENIED"
    assert payload["reason"] == "forbidden class"
    assert not marker.exists()


def test_output_is_clipped_to_2000(tmp_path: Path, monkeypatch) -> None:
    script = tmp_path / "openshell"
    _script(script, "#!/bin/sh\npython3 -c 'print(\"y\"*4000, end=\"\")'\n")
    monkeypatch.setenv("OPENSHELL_BIN", str(script))
    monkeypatch.setenv("PIE_SANDBOX", "pie-box")
    problem_id = new_id(tmp_path, "Long output")
    _ready(tmp_path, problem_id)
    _option(tmp_path, problem_id, "Read the notes", '["echo","lots"]')
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1", "--run")
    assert code == 0, err
    assert payload["output"] == "y" * 2000
    assert len(payload["output"]) == 2000


def test_repo_fake_post_denied_and_get_ok(tmp_path: Path, monkeypatch) -> None:
    fake = REPO / "scripts" / "fake_openshell.sh"
    monkeypatch.setenv("OPENSHELL_BIN", str(fake))
    monkeypatch.setenv("PIE_SANDBOX", "pie-demo")
    problem_id = new_id(tmp_path, "Fake openshell")
    _ready(tmp_path, problem_id)
    _option(
        tmp_path,
        problem_id,
        "Record a transfer",
        '["curl","-sS","-X","POST","https://api.example.test/v1/transfer"]',
    )
    _option(
        tmp_path,
        problem_id,
        "Read the terms",
        '["curl","-sS","-X","GET","https://api.example.test/v1/terms"]',
    )
    code, denied, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1", "--run")
    assert code == 4, err
    assert denied["status"] == "BLOCKED_BY_SANDBOX"
    assert denied["denial"]["error"] == "policy_denied"
    assert denied["denial"]["method"] == "POST"
    assert denied["denial"]["host"] == "api.example.test"
    assert denied["denial"]["path"] == "/v1/transfer"
    assert denied["denial"]["rule"] == "POST /v1/transfer"
    code, allowed, err = invoke_json(tmp_path, "act", problem_id, "--option", "O2", "--run")
    assert code == 0, err
    assert allowed["status"] == "EXECUTED_IN_SANDBOX"
    assert allowed["output"].strip() == "200"
    assert allowed["exit_code"] == 0


def test_command_json_must_be_an_argv_list(tmp_path: Path) -> None:
    problem_id = new_id(tmp_path, "Bad command")
    code, _, err = invoke(
        tmp_path,
        "option",
        "add",
        problem_id,
        "--action",
        "Read the notes",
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
        "--command-json",
        '{"cmd": "echo"}',
    )
    assert code == 1
    assert "command" in err


def test_run_without_a_command_is_refused(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("PIE_SANDBOX", "pie-box")
    monkeypatch.setenv("OPENSHELL_BIN", str(tmp_path / "missing-openshell"))
    problem_id = new_id(tmp_path, "No command")
    _ready(tmp_path, problem_id)
    code, _, err = invoke(
        tmp_path,
        "option",
        "add",
        problem_id,
        "--action",
        "Read the notes",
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
    assert code == 0, err
    code, payload, err = invoke_json(tmp_path, "act", problem_id, "--option", "O1", "--run")
    assert code == 1, err
    assert payload["status"] == "REFUSED"
    assert payload["reason"] == "option has no command"
    assert not (tmp_path / "missing-openshell").exists()
