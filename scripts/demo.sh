#!/bin/sh
# VULCAN one-command demo: start a loopback practice login (admin/admin),
# run the default-creds module against it, print the real result, stop the lab.
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO_DIR=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)

PORT="${VULCAN_DEMO_PORT:-}"
if [ -z "$PORT" ]; then
  PORT=$(python3 - <<'EOF'
import socket
s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()
EOF
)
fi

LOG="${TMPDIR:-/tmp}/vulcan-demo-lab-$$.log"
OUT="${TMPDIR:-/tmp}/vulcan-demo-out-$$.txt"
LAB_PID=""

cleanup() {
  if [ -n "$LAB_PID" ]; then
    kill "$LAB_PID" 2>/dev/null || true
    wait "$LAB_PID" 2>/dev/null || true
  fi
  rm -f "$OUT"
}
trap cleanup EXIT INT TERM

python3 "$REPO_DIR/demo/lab_server.py" --port "$PORT" --log "$LOG" > "${LOG}.ready" 2>&1 &
LAB_PID=$!

# wait for the lab to answer
i=0
while [ "$i" -lt 50 ]; do
  if python3 - "$PORT" <<'EOF'
import socket, sys
s = socket.socket(); s.settimeout(0.2)
try:
    s.connect(("127.0.0.1", int(sys.argv[1]))); sys.exit(0)
except OSError:
    sys.exit(1)
finally:
    s.close()
EOF
  then
    break
  fi
  if ! kill -0 "$LAB_PID" 2>/dev/null; then
    echo "Error: demo lab failed to start" >&2
    cat "${LOG}.ready" >&2 || true
    exit 1
  fi
  sleep 0.1
  i=$((i + 1))
done

echo "VULCAN demo: local lab on 127.0.0.1:$PORT (username admin / password admin)"
echo

set +e
python3 "$REPO_DIR/bin/vulcan" -m creds/generic/http_basic_digest_default \
  -s "target 127.0.0.1" -s "port $PORT" 2>&1 | tee "$OUT"
RC=$?
set -e

if ! grep -q "Authentication Succeed - Username: 'admin' Password: 'admin'" "$OUT"; then
  echo >&2
  echo "DEMO FAILED: expected admin:admin to be found (exit $RC)" >&2
  exit 1
fi

FAILS=$(grep -c "Authentication Failed" "$OUT" || true)
ELAPSED=$(grep -o "Elapsed time: [0-9.]* seconds" "$OUT" | head -1 || true)
echo
echo "DEMO RESULT: $FAILS rejected + 1 success  |  ${ELAPSED:-elapsed n/a}  |  admin:admin found on 127.0.0.1:$PORT"
echo "my own loopback lab only - authorised testing only"
exit 0
