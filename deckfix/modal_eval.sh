#!/usr/bin/env bash
# Serve base Lightning on Modal (serve_modal.py), run `pilot.py <args>` against it, then stop the app.
# DECKFIX_SCRIPT=general.py runs the general-skills check instead.
#   bash modal_eval.sh eval vllm-lightning-base        # all 33 cases
#   bash modal_eval.sh eval vllm-lightning-base vllm-lightning-base-nothink --split test,hard --concurrency 64
# Run inside WSL from deckfix/, with Modal signed in. Generates a one-off server key and never prints it.
# GPU spend is metered from launch at DECKFIX_GPU_USD_PER_MIN (one H100 with its CPU and memory, as Modal billed it
# on Dec 1); pilot.py stops before a batch whose estimate passes DECKFIX_GPU_MAX_USD, and the run is killed there.
set -u
cd "$(dirname "$0")"
PY=${PY:-~/.venvs/halo/bin/python}
MODAL=${MODAL:-~/.venvs/halo/bin/modal}
LOG=${LOG:-/tmp/deckfix-modal-serve.log}
export DECKFIX_GPU_USD_PER_MIN=${DECKFIX_GPU_USD_PER_MIN:-0.069}
export DECKFIX_GPU_MAX_USD=${DECKFIX_GPU_MAX_USD:-2}
export DECKFIX_HTTP_TIMEOUT_S=${DECKFIX_HTTP_TIMEOUT_S:-200}  # Modal's proxy answers or redirects within 150 s
export VLLM_API_KEY="$(openssl rand -hex 24)"
export DECKFIX_GPU_START=$(date +%s)
echo "launch $(date '+%H:%M:%S %Z')"
"$MODAL" serve serve_modal.py > "$LOG" 2>&1 &
SERVE_PID=$!

STOPPED=""
stop_app() {  # killing `modal serve` can leave the app running on Modal, so stop it there too
  [ -n "$STOPPED" ] && return
  STOPPED=1
  kill "$SERVE_PID" 2>/dev/null
  echo "app stopped $(date '+%H:%M:%S %Z'), $(( ($(date +%s) - DECKFIX_GPU_START) / 60 )) min after launch"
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

# whatever pilot.py does, it is killed when the metered spend reaches the cap (a minute kept for the stop)
LEFT=$("$PY" -c "import os, time; print(max(0, int(float(os.environ['DECKFIX_GPU_MAX_USD']) / float(os.environ['DECKFIX_GPU_USD_PER_MIN']) * 60 - (time.time() - float(os.environ['DECKFIX_GPU_START'])) - 60)))")
echo "$LEFT s of GPU budget left for the run"
# the app stops once every request has returned (pilot.py touches DECKFIX_ASKED); grading needs no GPU
export DECKFIX_ASKED=/tmp/deckfix-asked-$$
rm -f "$DECKFIX_ASKED"
cd src && VLLM_BASE_URL="$URL/v1" timeout "$LEFT" "$PY" "${DECKFIX_SCRIPT:-pilot.py}" "$@" &
PILOT_PID=$!
while kill -0 "$PILOT_PID" 2>/dev/null && [ ! -e "$DECKFIX_ASKED" ]; do sleep 5; done
stop_app
wait "$PILOT_PID"
