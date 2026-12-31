#!/usr/bin/env python3
"""Presses Next for the host. usage: autopilot.py [talk seconds after each reveal] [stop after N questions]
Pause: touch data/PAUSE, continue: remove it. The phone remote still works at any time.
It starts straight from the lobby, so run it when everyone has joined."""
import json, os, sys, time, urllib.request
from questions import QUESTIONS, PIN, SCOREBOARD_AFTER
B = "http://127.0.0.1:" + os.environ.get("QUIZ_PORT", "8080"); HERE = os.path.dirname(os.path.abspath(__file__)); PAUSE = os.path.join(HERE, "data", "PAUSE")
TALK = float(sys.argv[1]) if len(sys.argv) > 1 else 12
LAST = int(sys.argv[2]) if len(sys.argv) > 2 else 99
def state(): return json.load(urllib.request.urlopen(B + "/api/state?tv=1", timeout=5))
def nxt(at):
    urllib.request.urlopen(urllib.request.Request(B + "/api/ctl", json.dumps({"pin": PIN, "act": "next", "at": at}).encode()), timeout=5).read()
key, since, paused = None, 0, 0
end = time.time() + 3600
while time.time() < end:
    try: s = state()
    except OSError: time.sleep(1); continue
    k = f'{s["q"]}{s["stage"]}'
    if k != key: key, since = k, time.time(); print(time.strftime("%H:%M:%S"), k, s.get("title", ""), "answered:", s.get("answered", ""), flush=True)
    if s["stage"] == "end": break
    if os.path.exists(PAUSE): since += 0.5; time.sleep(0.5); continue
    Q = QUESTIONS[s["q"]] if s["q"] >= 0 else {}
    wait = {"lobby": 0, "q": 2.2 + (Q.get("clip") or (8 if Q.get("media") else 6)), "a": 9e9,
            "r": Q.get("rsecs", 0) + 7 + TALK, "s": 13}[s["stage"]]
    if time.time() - since >= wait:
        if s["stage"] in "rs" and s["q"] + 1 >= LAST and not (s["stage"] == "r" and s["q"] + 1 in SCOREBOARD_AFTER): print("stopped after", LAST, flush=True); break
        nxt(k)
    time.sleep(0.5)
