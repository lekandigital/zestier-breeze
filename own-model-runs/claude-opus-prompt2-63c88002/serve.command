#!/bin/sh
# Serve the demo on this machine only and open it in the default browser.
# Module scripts and WebGL textures do not load from file://, so the live glass needs a local server;
# opening index.html directly still shows the CSS fallback.
#   double-click in Finder, or:  ./serve.command        (PORT=9000 ./serve.command to pick the port)
cd "$(dirname "$0")" || exit 1
PORT=${PORT:-8791}
while lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; do PORT=$((PORT + 1)); done
URL="http://127.0.0.1:$PORT/index.html"
echo "Serving $(pwd)"
echo "  $URL          full layout"
echo "  http://127.0.0.1:$PORT/pill.html           pill milestone"
echo "  add ?bg=checker, ?glass=css or ?theme=dark (or use the gear menu). Ctrl-C stops the server."
( sleep 1; open "$URL" ) &
exec python3 -m http.server "$PORT" --bind 127.0.0.1
