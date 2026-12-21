#!/usr/bin/env bash
# Fake OpenShell client for demos and tests. It never runs the command and
# never uses the network. POSTs print the OpenShell policy_denied JSON.
# GETs and every other method print 200.
set -euo pipefail

args=()
seen=0
for arg in "$@"; do
  if [[ "$seen" -eq 1 ]]; then
    args+=("$arg")
  elif [[ "$arg" == "--" ]]; then
    seen=1
  fi
done

if [[ "${#args[@]}" -eq 0 ]]; then
  printf '200\n'
  exit 0
fi

method="GET"
url=""
prev=""
for arg in "${args[@]}"; do
  if [[ "$prev" == "-X" || "$prev" == "--request" ]]; then
    method="$arg"
  elif [[ "$arg" == -X?* ]]; then
    method="${arg#-X}"
  elif [[ "$arg" == "POST" || "$arg" == "GET" || "$arg" == "PUT" || "$arg" == "DELETE" || "$arg" == "PATCH" ]]; then
    method="$arg"
  fi
  if [[ "$arg" == http://* || "$arg" == https://* ]]; then
    url="$arg"
  fi
  prev="$arg"
done
method=$(printf '%s' "$method" | tr '[:lower:]' '[:upper:]')

host="api.example.test"
path="/"
if [[ -n "$url" ]]; then
  rest="${url#*://}"
  hostport="${rest%%/*}"
  host="${hostport%%:*}"
  if [[ "$rest" == */* ]]; then
    path="/${rest#*/}"
  else
    path="/"
  fi
  path="${path%%\?*}"
fi
host=${host//\\/}
host=${host//\"/}
path=${path//\\/}
path=${path//\"/}

if [[ "$method" == "POST" ]]; then
  rule="POST ${path}"
  cat <<EOF
{"error":"policy_denied","detail":"POST ${host}:443${path} not permitted by policy","reason":"${rule} not permitted by policy","policy":"example_api","rule":"${rule}","method":"POST","path":"${path}","host":"${host}"}
EOF
  exit 0
fi

printf '200\n'
exit 0
