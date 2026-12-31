#!/bin/sh
# Mac: double-click. Keeps the Mac awake while the quiz runs.
cd "$(dirname "$0")" && exec caffeinate -is python3 server.py
