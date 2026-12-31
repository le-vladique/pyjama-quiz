"""Plays the whole quiz over the API on its own port and data folder. Run: python3 test/test_quiz.py"""
import json, os, shutil, subprocess, sys, tempfile, time, unittest, urllib.error, urllib.parse, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, ROOT)
from questions import HOST, PIN, PLAYERS, QUESTIONS, SCOREBOARD_AFTER
PORT = "8131"; B = "http://127.0.0.1:" + PORT
def call(path, body=None):
    data = body if body is None or isinstance(body, bytes) else json.dumps(body).encode()
    try: r = urllib.request.urlopen(urllib.request.Request(B + path, data), timeout=5); return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, e.read()
def get(q=""): return json.loads(call("/api/state" + q)[1])
class Quiz(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.data = tempfile.mkdtemp(); c.srv = subprocess.Popen([sys.executable, "server.py"], cwd=ROOT, env={**os.environ, "QUIZ_PORT": PORT, "QUIZ_DATA": c.data}, stdout=subprocess.DEVNULL)
        for _ in range(50):
            try: get(); return
            except OSError: time.sleep(0.1)
        raise SystemExit("server did not start")
    @classmethod
    def tearDownClass(c): c.srv.terminate(); c.srv.wait(5); shutil.rmtree(c.data)
    def test_game(self):
        for p in ("/", "/tv", "/qr.svg"): self.assertEqual(call(p)[0], 200)
        self.assertEqual(call("/api/join", {"name": HOST, "pin": "no"})[0], 403)
        self.assertEqual(call("/api/ctl", {"act": "next"})[0], 403)
        self.assertEqual(call("/api/join", {"name": "Nobody"})[0], 400)
        T = {n: json.loads(call("/api/join", {"name": n, "pin": PIN})[1])["t"] for n in PLAYERS + [HOST]}
        self.assertEqual(call("/api/join", {"name": PLAYERS[0]})[0], 409)
        self.assertEqual(call("/api/photo?t=" + T[PLAYERS[0]], b"\xff\xd8 test")[0], 200)
        self.assertEqual(call("/face/" + urllib.parse.quote(PLAYERS[0]))[0], 200); self.assertEqual(call("/face/..%2Fstate")[0], 404)
        nxt = lambda: call("/api/ctl", {"t": T[HOST], "act": "next"}); want = {}
        for q, Q in enumerate(QUESTIONS):
            nxt(); s = get(); self.assertEqual((s["q"], s["stage"]), (q, "q")); self.assertNotIn("options", s)
            self.assertEqual(call(f"/media/{q}-q")[0], 200 if Q.get("media") else 404); self.assertEqual(call(f"/media/{q}-r")[0], 404)
            nxt(); s = get(); self.assertEqual(s["stage"], "a"); self.assertNotIn("right", s)
            for i, n in enumerate(PLAYERS): self.assertEqual(call("/api/answer", {"t": T[n], "q": q, "c": (i + q) % len(Q["options"])})[0], 200)
            s = get("?tv=1"); self.assertEqual(s["stage"], "r"); self.assertEqual(s["right"], Q["right"])
            self.assertNotIn("right", get("?t=" + T[PLAYERS[0]]))
            for n, c in s["votes"].items(): self.assertEqual(s["pts"][n] > 0, c == Q["right"]); want[n] = want.get(n, 0) + s["pts"][n]
            if Q.get("reveal"): self.assertEqual(call(f"/media/{q}-r")[0], 200)
            if q + 1 in SCOREBOARD_AFTER: nxt(); self.assertEqual(get()["stage"], "s")
        nxt(); s = get(); self.assertEqual(s["stage"], "end"); self.assertEqual(dict(s["scores"]), want)
if __name__ == "__main__": unittest.main()
