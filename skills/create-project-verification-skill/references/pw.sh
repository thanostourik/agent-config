#!/usr/bin/env bash
# pw.sh <playwright-cli command> [args]: the Playwright CLI in this feature's browser session ($VERIFY_SESSION).
# Every session of a run is a context of its own (cookies, storage) in one shared browser. `pw.sh open [url]` attaches
# one. Keep each action and its wait for the result in one run-code call. Output is raw on stdout.
# A failed call prints its "### Error" text on stderr and exits 1, so the error reaches the
# feature's log even when the caller pipes or discards stdout. A call that runs over $VERIFY_PW_TIMEOUT seconds (default 90)
# is stopped and fails, so a wait that never ends costs a minute, not the caller's whole limit. A run-code call returns
# when its function ends, also when a dialog (alert, confirm, beforeunload) opened meanwhile: a dialog that the function's
# own `dialog` listener leaves unanswered for 30 s fails the call. A file chooser still ends the call at once, for
# `pw.sh upload`. The Playwright version is in ../pw-version.
# Shipped by create-project-verification-skill; never edit it in the project. bin/pw-close closes sessions.
set -uo pipefail
: "${VERIFY_SKILL:=$(cd "$(dirname "$0")/.." && pwd)}"
cache=$VERIFY_SKILL/.cache
: "${VERIFY_RUN_ID:=$(cat "$cache/run-id" 2> /dev/null || echo manual)}"
: "${VERIFY_SESSION:=manual}"
: "${VERIFY_DIR:=$cache/manual/$VERIFY_SESSION}"
[[ -d $VERIFY_DIR && -d $cache/pw-out && -d $cache/pw-idle ]] || mkdir -p "$VERIFY_DIR" "$cache/pw-out" "$cache/pw-idle"
modules=$cache/pw/node_modules
cli=$modules/playwright-core/lib/tools/cli-client/cli.js
if [[ ! -f $cli ]]; then
  (flock 8 && { [[ -f $cli ]] || npm install --silent --prefix "$cache/pw" "playwright@$(cat "$VERIFY_SKILL/pw-version")" > /dev/null; }) 8> "$cache/pw-install.lock" || exit 1
fi
session=$VERIFY_RUN_ID-$VERIFY_SESSION
limit=${VERIFY_PW_TIMEOUT:-90}
answer_waits=0
cli_in() {
  cd "$cache/pw-out" || return 1
  PLAYWRIGHT_MCP_TIMEOUT_SETTLE=0 timeout -k 5 "$limit" node "$cli" -s="$1" "${@:2}" 2>&1
  local status=$?
  ((status == 124 || status == 137)) && printf '### Error\npw.sh: the call ran over %s s and was stopped (VERIFY_PW_TIMEOUT sets the limit)\n' "$limit"
  return "$status"
}

for marker in "$cache/pw-idle"/*; do
  [[ -f $marker ]] && ((EPOCHSECONDS - $(stat -c %Y "$marker") > 120)) || continue
  (cli_in "${marker##*/}" close) > /dev/null
  rm -f "$marker"
done

# A server whose endpoint stops answering is replaced; every server's pid is kept so pw-close stops them all.
endpoint() {
  local base=$cache/pw-server-$VERIFY_RUN_ID ws port until=$((SECONDS + 30))
  exec 9> "$base.lock"
  flock 9
  if [[ -s $base.ws ]]; then
    ws=$(cat "$base.ws") port=${ws#ws://*:} port=${port%%/*}
    if (exec 3<> "/dev/tcp/127.0.0.1/$port") 2> /dev/null; then echo "$ws"; exec 9>&-; return; fi
  fi
  NODE_PATH=$modules setsid node -e "require('playwright-core').chromium.launchServer({ host: '127.0.0.1' }).then(s => console.log(s.wsEndpoint()))" \
    > "$base.out" 2>&1 < /dev/null 9>&- &
  echo $! >> "$base.pids"
  until grep -q '^ws://' "$base.out" 2> /dev/null; do
    ((SECONDS < until)) || { echo "### Error"; echo "pw.sh: the browser server did not start: $(cat "$base.out")"; exec 9>&-; return 1; }
    sleep 0.2
  done
  grep -m1 '^ws://' "$base.out" > "$base.ws"
  cat "$base.ws"
  exec 9>&-
}

args=("$@")
if [[ ${1:-} == run-code ]]; then
  # A hidden navigation bypasses the CLI's separate five-second wait for outstanding requests.
  args=(run-code "async page => { page.setDefaultTimeout(30000); page.verifyRun = (async () => { try { return await ($2)(page); } finally { await page.evaluate(() => { const frame = document.createElement('iframe'); frame.hidden = true; frame.src = '/favicon.ico?verify-settle=' + Date.now(); document.body.append(frame); }).catch(() => {}); } })(); return { ended: true, value: await page.verifyRun }; }" "${@:3}")
fi
start=$EPOCHREALTIME
if [[ ${1:-} == open ]]; then
  [[ -z ${VERIFY_FEATURE:-} ]] && "$VERIFY_SKILL/bin/verify" room
  grep -qxF "$session" "$VERIFY_DIR/pw-sessions" 2> /dev/null || echo "$session" >> "$VERIFY_DIR/pw-sessions"
  grep -qxF "$session" "$cache/pw-sessions-$VERIFY_RUN_ID" 2> /dev/null || echo "$session" >> "$cache/pw-sessions-$VERIFY_RUN_ID"
  ws=$(endpoint) || { echo "$ws" >&2; exit 1; }
  out=$(cli_in "$session" attach --endpoint="$ws") || { printf '%s\n' "$out" >&2; exit 1; }
  # attach, unlike open, does not grant clipboard-write; combine grantPermissions and goto into one CLI call.
  if [[ -n ${2:-} && $2 != about:blank ]]; then
    url_json=$(printf '%s' "$2" | sed 's/\\/\\\\/g; s/"/\\"/g')
    out+=$'\n'$(cli_in "$session" --raw run-code "async page => { await page.context().grantPermissions(['clipboard-write']); await page.goto(\"$url_json\"); }")
  else
    out+=$'\n'$(cli_in "$session" --raw run-code "async page => page.context().grantPermissions(['clipboard-write'])")
  fi
  status=$?
else
  out=$(cli_in "$session" --raw "${args[@]}")
  status=$?
  if [[ ${1:-} == run-code ]]; then
    # The CLI ends a call as soon as a dialog or a file chooser opens, while the function is still running.
    ended() { [[ $'\n'$out == *$'\n{"ended":true'* ]]; }
    until ((status)) || ended; do
      out=$(cli_in "$session" run-code "async page => ({ ended: true, value: await page.verifyRun })")
      status=$?
      modal=$(sed -n 's/^- \[\(.*\)\]: can be handled by .*/\1/p' <<< "$out")
      if ended || [[ -z $modal ]]; then continue; fi
      status=0
      if [[ $modal == 'File chooser' ]]; then
        out=''
        break
      fi
      # The function's own dialog handler may not have answered yet.
      if ((answer_waits++ < 30)); then
        sleep 1
        continue
      fi
      out=$(printf '### Error\npw.sh: run-code stopped at a %s that nothing answered for 30 s. Answer it in the same call: register page.once('"'dialog'"', dialog => dialog.accept()) before the action that opens it. It blocks this session until pw.sh dialog-accept or dialog-dismiss.' "$modal")
      status=1
    done
    ((status)) || out=$(sed -n -E 's/^\{"ended":true(,"value":(.*))?\}$/\2/p' <<< "$out")
  fi
fi
[[ -z ${VERIFY_FEATURE:-} ]] && touch "$cache/pw-idle/$session"
end=$EPOCHREALTIME
elapsed=$(( (${end/[.,]/} - ${start/[.,]/}) / 1000 ))
case ${1:-} in
  open|run-code|snapshot|screenshot|close) operation=$1 ;;
  *) operation=other ;;
esac
[[ -z ${VERIFY_TIMING:-} ]] || printf '%s %d\n' "$operation" "$elapsed" >> "$VERIFY_TIMING"
printf '%(%T)T %dms %s\n' -1 "$elapsed" "$operation" >> "$VERIFY_DIR/pw-calls.log"
[[ ${1:-} == open ]] && printf '%s\n' "$out" > "$VERIFY_DIR/pw-open.out"
if ((status)) || [[ $'\n'$out == *$'\n### Error'* ]]; then
  printf '%s\n' "$out" >&2
  exit 1
fi
[[ ${1:-} == open ]] || printf '%s\n' "$out"
