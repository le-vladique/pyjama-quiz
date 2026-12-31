#!/usr/bin/env python3
"""Party quiz server: TV page /tv, phones /. The host's phone is the remote. Home Wi-Fi only: there is no real security."""
import json, os, re, secrets, socket, sys, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "vendor"))
import segno
from questions import TITLE, HOST, PIN, PLAYERS, SCOREBOARD_AFTER, TAGLINES, EXTRA_FACES, QUESTIONS
FILES = os.path.join(HERE, "files")
DATA = os.environ.get("QUIZ_DATA", os.path.join(HERE, "data"))
PORT = int(os.environ.get("QUIZ_PORT", "8080"))
BOARD_AFTER = {n - 1 for n in SCOREBOARD_AFTER}
TYPES = {".jpg":"image/jpeg",".jpeg":"image/jpeg",".png":"image/png",".webp":"image/webp",".gif":"image/gif",".mp3":"audio/mpeg",".m4a":"audio/mp4",".wav":"audio/wav",".mp4":"video/mp4",".webm":"video/webm"}
ext = lambda f: os.path.splitext(f)[1].lower()
kind = lambda f: {"image": "img"}.get(TYPES[ext(f)].split("/")[0], TYPES[ext(f)].split("/")[0])
os.makedirs(DATA, exist_ok=True)
SAVE = os.path.join(DATA, "state.json")
lock = threading.RLock()
fresh = lambda: dict(q=-1, stage="lobby", deadline=0, show_at=0, replay=0, answers={}, tokens={}, faces={})
S = fresh()
if os.path.exists(SAVE):
    try: S.update(json.load(open(SAVE, encoding="utf-8")))
    except ValueError: pass

def save():
    tmp = SAVE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(S, f)
    os.replace(tmp, SAVE)
def my_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try: s.connect(("8.8.8.8", 80)); return s.getsockname()[0]
    except OSError: return "127.0.0.1"
    finally: s.close()
def joined(): return [p for p in PLAYERS if p in S["tokens"].values()]
def answers(q=None): return S["answers"].setdefault(str(S["q"] if q is None else q), {})
def scores(upto=99):
    t = {p: 0 for p in joined()}
    for q, a in S["answers"].items():
        if int(q) > upto: continue
        for p, v in a.items(): t[p] = t.get(p, 0) + v["pts"]
    return sorted(([p, n] for p, n in t.items()), key=lambda x: (-x[1], x[0]))
def tick():
    if S["stage"] == "a" and (time.time() >= S["deadline"] or (joined() and all(p in answers() for p in joined()))):
        reveal(); save()
def reveal():
    # Phones keep the result secret until the TV has finished its reveal animation
    S.update(stage="r", show_at=time.time() + QUESTIONS[S["q"]].get("rsecs", 0) + 3.2 + 0.18 * len(answers()))
def control(act):
    q, st = S["q"], S["stage"]
    if act == "next":
        if st == "lobby": S.update(q=0, stage="q")
        elif st == "q": S.update(stage="a", deadline=time.time() + QUESTIONS[q]["secs"])
        elif st == "a": reveal()
        elif st == "r" and q in BOARD_AFTER: S["stage"] = "s"
        elif st in "rs":
            if q + 1 < len(QUESTIONS): S.update(q=q + 1, stage="q")
            else: S["stage"] = "end"
    elif act == "redo" and q >= 0:
        S["answers"].pop(str(q), None); S["stage"] = "q"
    elif act == "replay": S["replay"] += 1
    elif act == "restart":
        S.update(q=-1, stage="lobby", answers={}, deadline=0)
    elif act == "wipe":
        S.clear(); S.update(fresh())
    save()
def view(role, name):
    q, st = S["q"], S["stage"]
    v = dict(stage=st, q=q, total=len(QUESTIONS), joined=joined(), faces=S["faces"], me=name, hosting=HOST in S["tokens"].values(), replay=S["replay"])
    if 0 <= q and st in ("q", "a", "r", "s"):
        Q = QUESTIONS[q]; a = answers()
        v.update(text=Q["text"], title=Q["title"], emoji=Q["emoji"], zoom=Q.get("zoom", False), done=list(a), secs=Q["secs"], answered=len(a), left=max(0, S["deadline"] - time.time()) if st == "a" else 0)
        if Q.get("media"): v["media"] = dict(kind=kind(Q["media"]), url=f"/media/{q}-q", parts=Q.get("parts"))
        if st != "q" or role == "host": v["options"] = [dict(t=t, who=w) for t, w in Q["options"]]
        if name in a: v["mine"] = a[name]["c"]
        v["wait"] = st == "r" and time.time() < S["show_at"]
        if st in "rs" and not (v["wait"] and role == "player"):
            if Q.get("authors"): v["authors"] = Q["authors"]; v["faces"] = {**S["faces"], **{n: 1 for n in EXTRA_FACES}}
            v.update(right=Q["right"], note=Q["note"], votes={p: x["c"] for p, x in a.items()}, pts={p: x["pts"] for p, x in a.items()})
            if Q.get("reveal"): v["reveal"] = dict(kind=kind(Q["reveal"]), url=f"/media/{q}-r")
        elif role == "host": v["right"] = Q["right"]
    if st in ("s", "end") or (st == "r" and not v["wait"]): v["scores"] = scores()
    if st == "s": v["prev"] = scores(max([b for b in BOARD_AFTER if b < q], default=-1))
    return v

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def out(self, body, ctype="application/json", code=200, extra=None):
        if not isinstance(body, bytes): body = (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, x in (extra or {}).items(): self.send_header(k, x)
        self.end_headers(); self.wfile.write(body)
    def page(self, f): self.out(open(os.path.join(HERE, f), encoding="utf-8").read(), "text/html; charset=utf-8")
    def file(self, path):
        size = os.path.getsize(path); lo, hi, code, extra = 0, size - 1, 200, {"Accept-Ranges": "bytes"}
        m = re.match(r"bytes=(\d+)-(\d*)$", self.headers.get("Range", ""))
        if m and int(m[1]) < size:
            lo = int(m[1]); hi = min(int(m[2] or hi), hi); code = 206; extra["Content-Range"] = f"bytes {lo}-{hi}/{size}"
        with open(path, "rb") as f: f.seek(lo); body = f.read(hi - lo + 1)
        self.out(body, TYPES[ext(path)], code, extra)
    def do_GET(self):
        u = urlparse(self.path); g = {k: x[0] for k, x in parse_qs(u.query).items()}
        try:
            if u.path == "/": return self.page("player.html")
            if u.path == "/tv": return self.page("tv.html")
            if u.path == "/qr.svg":
                import io; b = io.BytesIO()
                segno.make(f"http://{my_ip()}:{PORT}/", error="m").save(b, kind="svg", scale=10, border=2, dark="#1b1440", light="#fff")
                return self.out(b.getvalue(), "image/svg+xml")
            if u.path == "/api/state":
                if g.get("slow"): print(time.strftime("%H:%M:%S"), "TV frame gaps ms:", g["slow"][:120], "at", S["q"] + 1, S["stage"], flush=True)
                with lock:
                    tick(); n = S["tokens"].get(g.get("t", ""))
                    v = view("host" if n == HOST else "tv" if g.get("tv") else "player", n)
                    v["names"] = PLAYERS + [HOST]; v["hostname"] = HOST; v["quiz"] = TITLE; v["taglines"] = TAGLINES; v["host"] = n == HOST; v["url"] = f"{my_ip()}:{PORT}"
                return self.out(v)
            m = re.match(r"/media/(\d+)-([qr])$", u.path)
            if m:
                q = int(m[1])
                with lock: ok = q < S["q"] or (q == S["q"] and (m[2] == "q" or S["stage"] in ("r", "s", "end")))
                f = ok and QUESTIONS[q].get("media" if m[2] == "q" else "reveal")
                if f: return self.file(os.path.join(FILES, f))
            who = unquote(u.path[6:]) if u.path.startswith("/face/") else None
            if who in S["faces"]: return self.file(os.path.join(DATA, who + ".jpg"))
            if who in EXTRA_FACES: return self.file(os.path.join(FILES, EXTRA_FACES[who]))
            self.out("not found", "text/plain", 404)
        except (BrokenPipeError, ConnectionResetError): pass
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        if n > 3_000_000: self.close_connection = True; return self.out({"error": "too big"}, code=413)
        raw = self.rfile.read(n); u = urlparse(self.path)
        try:
            with lock:
                if u.path == "/api/photo":
                    who = S["tokens"].get(parse_qs(u.query).get("t", [""])[0])
                    if not who or raw[:2] != b"\xff\xd8": return self.out({"error": "photo"}, code=400)
                    with open(os.path.join(DATA, who + ".jpg"), "wb") as f: f.write(raw)
                    S["faces"][who] = int(time.time()); save(); return self.out({"ok": 1})
                d = json.loads(raw or b"{}")
                if u.path == "/api/join":
                    name = d.get("name")
                    if name not in PLAYERS + [HOST]: return self.out({"error": "Pick a name"}, code=400)
                    if name == HOST and d.get("pin") != PIN: return self.out({"error": "Wrong PIN"}, code=403)
                    if name != HOST and name in S["tokens"].values() and not d.get("force"): return self.out({"error": "taken"}, code=409)
                    if name != HOST: S["tokens"] = {k: x for k, x in S["tokens"].items() if x != name}
                    t = secrets.token_hex(8); S["tokens"][t] = name; save(); return self.out({"t": t})
                who = S["tokens"].get(d.get("t", ""))
                if u.path == "/api/answer":
                    tick(); c = d.get("c")
                    if who not in PLAYERS or S["stage"] != "a" or d.get("q") != S["q"] or who in answers() or type(c) is not int or not 0 <= c < len(QUESTIONS[S["q"]]["options"]):
                        return self.out({"error": "closed"}, code=409)
                    Q = QUESTIONS[S["q"]]; left = S["deadline"] - time.time()
                    answers()[who] = dict(c=c, pts=round(500 + 500 * left / Q["secs"]) if c == Q["right"] else 0)
                    save(); tick(); return self.out({"ok": 1})
                if u.path == "/api/ctl":
                    if who != HOST and d.get("pin") != PIN: return self.out({"error": "no"}, code=403)
                    # "at" guards against a double tap skipping a screen
                    if d.get("at") and d["at"] != f'{S["q"]}{S["stage"]}': return self.out({"ok": 0})
                    control(d.get("act")); return self.out({"ok": 1})
            self.out("not found", "text/plain", 404)
        except (ValueError, AttributeError): self.out({"error": "bad"}, code=400)
        except (BrokenPipeError, ConnectionResetError): pass
def check():
    """Stops with a plain message when questions.py has a mistake."""
    bad = []; everyone = PLAYERS + [HOST]
    if not 1 <= len(PLAYERS) <= 10: bad.append("PLAYERS needs 1 to 10 names")
    if len(set(everyone)) < len(everyone): bad.append("two people have the same name")
    bad += [f"name {n!r}: use only letters, digits, spaces and hyphens" for n in everyone + list(EXTRA_FACES) if not re.fullmatch(r"\w[\w \-]*", n)]
    bad += [f"EXTRA_FACES: no file files/{f}" for f in EXTRA_FACES.values() if not os.path.exists(os.path.join(FILES, f))]
    for i, Q in enumerate(QUESTIONS, 1):
        miss = [k for k in ("emoji", "title", "text", "secs", "options", "right", "note") if k not in Q]
        if miss: bad.append(f"question {i}: missing {', '.join(miss)}"); continue
        if not 2 <= len(Q["options"]) <= 5: bad.append(f"question {i}: needs 2 to 5 options")
        if not 0 <= Q["right"] < len(Q["options"]): bad.append(f"question {i}: right must be 0 to {len(Q['options']) - 1}")
        if Q.get("authors") and len(Q["authors"]) != len(Q["options"]): bad.append(f"question {i}: authors needs one entry per option")
        bad += [f"question {i}: {n!r} is not in PLAYERS" for _, w in Q["options"] for n in w if n not in everyone]
        for k in ("media", "reveal"):
            if Q.get(k) and ext(Q[k]) not in TYPES: bad.append(f"question {i}: {Q[k]} is not a supported file type ({' '.join(TYPES)})")
            elif Q.get(k) and not os.path.exists(os.path.join(FILES, Q[k])): bad.append(f"question {i}: no file files/{Q[k]}")
    if bad: sys.exit("Please fix questions.py:\n  " + "\n  ".join(bad))
if __name__ == "__main__":
    check()
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), H); srv.daemon_threads = True
    print(f"\n  THE QUIZ IS RUNNING. Keep this window open.\n\n  On the TV:  http://{my_ip()}:{PORT}/tv\n  On phones:  http://{my_ip()}:{PORT}\n  {HOST} (host): open the phone address, tap your name, PIN {PIN}\n", flush=True)
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
