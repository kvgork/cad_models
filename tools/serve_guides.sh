#!/usr/bin/env bash
# Host the assembly guides (README pages + /manuals 3D assembly manuals) from tools/serve_docs.py as a background
# user service "cad-docs", reachable on the LAN (phone/tablet in the workshop), memory-capped so it can never take
# the desktop down. Safe to run again: it does nothing if the server already runs.
#
#   tools/serve_guides.sh            # start (default) and print the URLs
#   tools/serve_guides.sh stop       # stop the server
#   tools/serve_guides.sh restart    # stop + start (after changing serve_docs.py)
#   tools/serve_guides.sh status     # running or not, and the URLs
#   PORT=9000 tools/serve_guides.sh  # another port (default 8765)
set -euo pipefail
cd "$(dirname "$0")/.."
UNIT=cad-docs
PORT=${PORT:-8765}

urls() {
  local ip
  ip=$(hostname -I 2>/dev/null | awk '{print $1}')
  echo "  this computer: http://127.0.0.1:${PORT}/manuals"
  [ -n "$ip" ] && echo "  phone/tablet:  http://${ip}:${PORT}/manuals"
}

running() { systemctl --user is-active --quiet "$UNIT"; }

start() {
  if running; then echo "assembly guides already running"; urls; return 0; fi
  systemctl --user reset-failed "$UNIT" 2>/dev/null || true
  systemd-run --user --unit "$UNIT" -p MemoryMax=512M -p MemorySwapMax=0 \
    --working-directory "$PWD" python3 tools/serve_docs.py --lan --port "$PORT" >/dev/null
  for _ in $(seq 1 20); do
    if curl -s -o /dev/null "http://127.0.0.1:${PORT}/manuals"; then echo "assembly guides started"; urls; return 0; fi
    sleep 0.5
  done
  echo "server did not answer on port ${PORT}; log: journalctl --user -u ${UNIT} -n 30" >&2
  return 1
}

stop() {
  if running; then systemctl --user stop "$UNIT"; echo "assembly guides stopped"; else echo "assembly guides not running"; fi
}

case "${1:-start}" in
  start) start ;;
  stop) stop ;;
  restart) stop; start ;;
  status) if running; then echo "running"; urls; else echo "not running"; fi ;;
  *) echo "usage: $0 [start|stop|restart|status]" >&2; exit 2 ;;
esac
