"""Run an option command inside an OpenShell sandbox.

The host process only starts the OpenShell client. The command is placed after
``--`` and is not spawned on the host.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass
from typing import Any

from pie.ledger import PieError

OUTPUT_LIMIT = 2000
_DENIED = re.compile(r'"error"\s*:\s*"policy_denied"')


@dataclass
class SandboxResult:
    exit_code: int
    output: str
    denial: dict[str, Any] | None


def openshell_argv(command: list[str]) -> list[str]:
    binary = os.environ.get("OPENSHELL_BIN") or "openshell"
    sandbox = os.environ.get("PIE_SANDBOX", "").strip()
    return [binary, "sandbox", "exec", "-n", sandbox, "--no-login-shell", "--", *command]


def run_in_sandbox(command: list[str]) -> SandboxResult:
    if not os.environ.get("PIE_SANDBOX", "").strip():
        raise PieError("will not run outside a sandbox", 2)
    if not command or not all(isinstance(item, str) and item for item in command):
        raise PieError("option has no command", 1)
    argv = openshell_argv(command)
    try:
        proc = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise PieError("sandbox exec timed out", 1) from exc
    except FileNotFoundError as exc:
        raise PieError(f"openshell not found: {argv[0]}", 1) from exc
    output = ((proc.stdout or "") + (proc.stderr or ""))[:OUTPUT_LIMIT]
    return SandboxResult(exit_code=proc.returncode, output=output, denial=policy_denied(output))


def policy_denied(output: str) -> dict[str, Any] | None:
    """Return the OpenShell denial object when the output carries one.

    The compact marker is ``"error":"policy_denied"``. A spaced JSON encoding
    of the same field is accepted too, because that is what the real proxy writes.
    """
    if '"error":"policy_denied"' not in output and _DENIED.search(output) is None:
        return None
    parsed = _extract_denial(output)
    if parsed is not None:
        return parsed
    return {"error": "policy_denied"}


def _extract_denial(output: str) -> dict[str, Any] | None:
    decoder = json.JSONDecoder()
    index = 0
    length = len(output)
    while index < length:
        if output[index] != "{":
            index += 1
            continue
        try:
            obj, end = decoder.raw_decode(output, index)
        except json.JSONDecodeError:
            index += 1
            continue
        if isinstance(obj, dict) and obj.get("error") == "policy_denied":
            return obj
        index = max(end, index + 1)
    return None
