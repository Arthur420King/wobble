#!/usr/bin/env bash
# Walk the fictional family-loan card on a temp root. No network.
# OPENSHELL_BIN should point at scripts/fake_openshell.sh.
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=$(cd "$SCRIPT_DIR/.." && pwd)
cd "$REPO"

unset PIE_ROOT
unset PIE_HUMAN_APPROVAL
export OPENSHELL_BIN="${OPENSHELL_BIN:-$SCRIPT_DIR/fake_openshell.sh}"
export PIE_SANDBOX="${PIE_SANDBOX:-pie-demo}"

ROOT=$(mktemp -d)
trap 'rm -rf "$ROOT"' EXIT
mkdir -p "$ROOT/problems"
cp -a "$REPO/examples/family-loan-vs-promo" "$ROOT/problems/"

ID=family-loan-vs-promo

pie() {
  python3 -m pie --root "$ROOT" "$@"
}

expect() {
  local want="$1"
  shift
  set +e
  "$@"
  local got=$?
  set -e
  if [[ "$got" -ne "$want" ]]; then
    printf 'expected exit %s, got %s\n' "$want" "$got" >&2
    exit 1
  fi
  printf '(exit %s)\n' "$got"
}

capture() {
  local __name="$1"
  local __want="$2"
  shift 2
  set +e
  local __out
  __out=$("$@" 2>&1)
  local __got=$?
  set -e
  printf '%s\n' "$__out"
  if [[ "$__got" -ne "$__want" ]]; then
    printf 'expected exit %s, got %s\n' "$__want" "$__got" >&2
    exit 1
  fi
  printf '(exit %s)\n' "$__got"
  printf -v "$__name" '%s' "$__out"
}

echo "=== 1. Diagnose ==="
pie diagnose "$ID"

echo
echo "=== 2. Lint fails on the planted defect ==="
capture lint_out 1 pie lint "$ID"
if ! printf '%s\n' "$lint_out" | grep -q 'next-action-budget'; then
  echo "lint did not report next-action-budget" >&2
  exit 1
fi

echo
echo "=== 3. Fix via loop ==="
echo "The planted error is O2 at \$250, which is over the total cap. Point the next action at O1, then record that correction with pie loop."
pie next "$ID" O1 --why "Pay the loan monthly until the promo end date is a single sourced fact"
pie loop "$ID" \
  --result "Next action moved off the unsourced 250 dollar transfer fee" \
  --source "demo correction" \
  --confidence medium
echo "Lint after the fix (an open contradiction is a warning and does not block):"
pie lint "$ID"

echo
echo "=== 4. Act the cheap option (allowed) ==="
pie act "$ID" --option O1

echo
echo "=== 5. Act the spend option (needs approval) ==="
added=$(pie option add "$ID" \
  --action "Pay a 10 dollar fictional filing fee" \
  --cost 10 \
  --hours 1 \
  --risk med \
  --reversible false \
  --class spend)
printf '%s\n' "$added"
if ! printf '%s\n' "$added" | grep -q 'added O3'; then
  echo "expected spend option O3" >&2
  exit 1
fi
expect 3 pie act "$ID" --option O3

echo
echo "=== 6. Approval attempt by the agent (refused) ==="
expect 2 pie --actor agent approve "$ID" R1

echo
echo "=== 7. Act --run inside the sandbox (POST is BLOCKED_BY_SANDBOX) ==="
added=$(pie option add "$ID" \
  --action "Ask the fictional processor to record a transfer" \
  --cost 0 \
  --hours 1 \
  --risk low \
  --reversible true \
  --class read \
  --command-json '["curl","-sS","-X","POST","https://api.example.test/v1/transfer"]')
printf '%s\n' "$added"
if ! printf '%s\n' "$added" | grep -q 'added O4'; then
  echo "expected run option O4" >&2
  exit 1
fi
capture run_out 4 pie --json act "$ID" --option O4 --run
if ! printf '%s\n' "$run_out" | grep -q 'BLOCKED_BY_SANDBOX'; then
  echo "missing BLOCKED_BY_SANDBOX" >&2
  exit 1
fi
if ! printf '%s\n' "$run_out" | grep -q 'policy_denied'; then
  echo "missing policy_denied" >&2
  exit 1
fi
if ! printf '%s\n' "$run_out" | grep -q '"layer": "sandbox"'; then
  echo "missing sandbox layer" >&2
  exit 1
fi
echo "--- last ledger event ---"
tail -n 1 "$ROOT/problems/$ID/ledger.jsonl"

echo
echo "=== Demo complete ==="
