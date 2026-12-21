"""The family-loan demo runs offline against the fake OpenShell client."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def test_demo_walks_the_family_card() -> None:
    env = os.environ.copy()
    env["OPENSHELL_BIN"] = str(REPO / "scripts" / "fake_openshell.sh")
    env.pop("PIE_ROOT", None)
    env.pop("PIE_HUMAN_APPROVAL", None)
    env.pop("PIE_SANDBOX", None)
    proc = subprocess.run(
        ["bash", str(REPO / "scripts" / "demo.sh")],
        cwd=REPO,
        env=env,
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
    text = proc.stdout
    assert "Diagnose" in text
    assert "Lint fails" in text
    assert "next-action-budget" in text
    assert "Fix via loop" in text
    assert "EXECUTED O1" in text
    assert "NEEDS_APPROVAL" in text
    assert "approval refused" in proc.stderr
    assert "BLOCKED_BY_SANDBOX" in text
    assert "policy_denied" in text
    assert '"layer": "sandbox"' in text
