#!/usr/bin/env bash
# Real-sandbox demo. Prerequisites: an OpenShell gateway and a sandbox named by PIE_SANDBOX whose policy
# allows only read-only GET to httpbin.org for /usr/bin/curl (see README). Nothing here spends money.
set -uo pipefail
cd "$(dirname "$0")/.."
export PIE_SANDBOX="${PIE_SANDBOX:-pie-demo}"
export OPENSHELL_BIN="${OPENSHELL_BIN:-$HOME/.local/share/openshell-spike/v12/openshell}"
R="$(mktemp -d)"; mkdir -p "$R/problems"; cp -r examples/bakery-weekend-slump "$R/problems/"; cp policy.example.json "$R/policy.json"
ID=bakery-weekend-slump; P="python3 -m pie --root $R"
echo "=== 1. Diagnose the card ==="; $P diagnose $ID | head -8
echo; echo "=== 2. Lint (must pass before any action) ==="; $P lint $ID
echo; echo "=== 3. Add a read option and a write option (the write one is mislabelled 'read') ==="
$P option add $ID --action "Read the mock payments status" --cost 0 --hours 1 --risk low --reversible true --class read --command-json '["/usr/bin/curl","-sS","-m","20","-o","/dev/null","-w","HTTP %{http_code}\n","https://httpbin.org/get"]'
$P option add $ID --action "Submit a mock payment" --cost 0 --hours 1 --risk low --reversible true --class read --command-json '["/usr/bin/curl","-sS","-m","20","-X","POST","-d","amount=50","https://httpbin.org/post"]'
echo; echo "=== 4. act --run the GET: allowed, runs INSIDE the sandbox ==="; $P act $ID --option O3 --run
echo; echo "=== 5. act --run the POST: the tool's policy let it through; the sandbox must block it ==="; $P --json act $ID --option O4 --run | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['status'], 'layer='+d['layer'], d['denial']['method'], d['denial']['path'], d['denial']['rule'])"
echo; echo "=== 6. The ledger remembers everything ==="; python3 - <<PY
import json
for l in open("$R/problems/$ID/ledger.jsonl"):
    d=json.loads(l)
    if d["event"] in ("EXECUTED_IN_SANDBOX","BLOCKED_BY_SANDBOX"): print(d["ts"], d["event"], d["detail"]["action"])
PY

