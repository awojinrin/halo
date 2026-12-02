#!/usr/bin/env bash
# Serve base Lightning on Modal (serve_modal.py), run `pilot.py <args>` against it, then stop the app.
#   bash modal_eval.sh eval vllm-lightning-base        # all 33 cases
# Run inside WSL from deckfix/, with Modal signed in. Generates a one-off server key and never prints it.
set -u
cd "$(dirname "$0")"
PY=${PY:-~/.venvs/halo/bin/python}
MODAL=${MODAL:-~/.venvs/halo/bin/modal}
LOG=${LOG:-/tmp/deckfix-modal-serve.log}
export VLLM_API_KEY="$(openssl rand -hex 24)"
"$MODAL" serve serve_modal.py > "$LOG" 2>&1 &
SERVE_PID=$!

stop_app() {  # killing `modal serve` can leave the app running on Modal, so stop it there too
  kill "$SERVE_PID" 2>/dev/null
  local app
  for app in $("$MODAL" app list --json | "$PY" -c 'import json, sys
for a in json.load(sys.stdin):
    if a["description"] == "deckfix-vllm" and a["state"] not in ("stopped", "stopping..."):
        print(a["app_id"])'); do
    "$MODAL" app stop -y "$app" > /dev/null 2>&1 && echo "stopped Modal app $app"
  done
}
trap stop_app EXIT

URL=""
for _ in $(seq 1 120); do
  URL=$(grep -oE 'https://[a-zA-Z0-9.-]+\.modal\.run' "$LOG" | head -1)
  [ -n "$URL" ] && break
  kill -0 "$SERVE_PID" 2>/dev/null || { echo "modal serve exited"; tail -20 "$LOG"; exit 1; }
  sleep 5
done
[ -z "$URL" ] && { echo "no URL after 10 min"; tail -20 "$LOG"; exit 1; }

T0=$(date +%s)
code=000
for _ in $(seq 1 180); do
  code=$(curl -s -o /dev/null -m 60 -w '%{http_code}' "$URL/health")
  [ "$code" = "200" ] && break
  kill -0 "$SERVE_PID" 2>/dev/null || { echo "modal serve exited"; tail -30 "$LOG"; exit 1; }
  if grep -q -E "crash-looping|failed during startup|Traceback" "$LOG"; then
    echo "server failed to start"; grep -v -i 'api.key' "$LOG" | tail -40; exit 1
  fi
  sleep 10
done
[ "$code" = "200" ] || { echo "not healthy after 30 min"; exit 1; }
echo "server healthy after $(( $(date +%s) - T0 )) s"

cd src && VLLM_BASE_URL="$URL/v1" "$PY" pilot.py "$@"
