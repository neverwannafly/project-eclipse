#!/bin/sh
# Serve the Eclipse 42 demo on http://localhost:8642/ (Ctrl+C to stop).
cd "$(dirname "$0")" && echo "Open http://localhost:8642/  (or /index-modules.html)" && exec python3 -m http.server 8642 --bind 127.0.0.1
