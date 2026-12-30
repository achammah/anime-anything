"""python3 -m unittest discover tests   (no key, no network, no cost)"""
import contextlib, http.server, importlib.util, io, json, os, pathlib, sys, tempfile, threading, unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("anime", ROOT / "skills/anime-anything/scripts/anime.py")
anime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(anime)

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32
GOOD = """Full screen, inside panel 3 of @image1. Keep the sheet off screen.
A is 100% faithful to @image1 panels 1 and 2. No music, only real sound.
01 (0.00-1.50 | wide) A runs.
02 (1.50-4.00 | close) A stops."""


class Check(unittest.TestCase):
    def errors(self, text, duration=4):
        return anime.check_prompt(text, duration)[0]

    def test_good_prompt_is_clean(self):
        self.assertEqual(anime.check_prompt(GOOD, 4)[:2], ([], []))

    def test_examples_are_ready(self):
        for name, seconds in (("the-tell", 45), ("dead-center", 45), ("last-bus", 15)):
            text = (ROOT / "examples" / name / "prompt.txt").read_text(encoding="utf-8")
            self.assertEqual(self.errors(text, seconds), [], name)

    def test_each_fault_is_caught(self):
        cases = {
            "gap": GOOD.replace("(1.50-4", "(1.75-4"),
            "overlap": GOOD.replace("(1.50-4", "(1.25-4"),
            "not 0": GOOD.replace("(0.00", "(0.50"),
            "last shot ends": GOOD.replace("4.00 |", "3.50 |"),
            "followed by": GOOD.replace("\n02", "\n03"),
            "@image1": GOOD.replace("@image1", "the sheet"),
            "no timed shots": "A runs. @image1",
            "limit": GOOD + "x" * 52000,
        }
        for word, text in cases.items():
            self.assertTrue(any(word in e for e in self.errors(text)), word)

    def test_duration_limits(self):
        self.assertTrue(self.errors(GOOD, 46))


class Fake(http.server.BaseHTTPRequestHandler):
    """Speaks just enough of both hosts to run the whole render path."""
    calls, polls = [], 0

    def log_message(self, *a):
        pass

    def answer(self, body, code=200):
        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Fake.calls.append((self.path, dict(self.headers), body))
        base = f"http://127.0.0.1:{self.server.server_port}"
        if self.path.startswith("/fal"):
            self.answer({"request_id": "f1", "status_url": base + "/fal/s", "response_url": base + "/fal/r"})
        elif body["prompt" if "prompt" in body else "model"] == "bad":
            self.answer({"msg": "field duration is wrong"}, 400)
        else:
            self.answer({"data": {"id": "a1"}})

    def do_GET(self):
        base = f"http://127.0.0.1:{self.server.server_port}"
        if self.path == "/film.mp4":
            self.answer(b"film")
        elif self.path == "/fal/s":
            self.answer({"status": "COMPLETED"})
        elif self.path == "/fal/r":
            self.answer({"video": {"url": base + "/film.mp4"}, "draft_id": "d1"})
        else:
            Fake.polls += 1
            done = Fake.polls > 1
            self.answer({"data": {"status": "completed" if done else "processing", "outputs": [base + "/film.mp4"]}})


class Render(unittest.TestCase):
    def setUp(self):
        Fake.calls, Fake.polls = [], 0
        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{self.srv.server_port}"
        self.dir = tempfile.TemporaryDirectory()
        d = pathlib.Path(self.dir.name)
        (d / "p.txt").write_text(GOOD)
        (d / "s.png").write_bytes(PNG)
        self.d = d
        for p in (mock.patch.object(anime, "ATLAS", base), mock.patch.object(anime, "FAL", base + "/fal"),
                  mock.patch.object(anime.time, "sleep"),
                  mock.patch.dict(os.environ, {"ATLASCLOUD_API_KEY": "k", "FAL_KEY": "k"})):
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(self.dir.cleanup)
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def run_cli(self, *args):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["anime.py", *map(str, args)]), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                anime.main()
                code = 0
            except SystemExit as e:
                code = e.code
        return code, out.getvalue()

    def video(self, *more):
        return self.run_cli("video", self.d / "p.txt", "--sheet", self.d / "s.png", "--duration", 4,
                            "--out", self.d / "o.mp4", *more)

    def test_nothing_is_sent_without_yes(self):
        code, out = self.video("--provider", "atlas")
        self.assertEqual((code, Fake.calls), (2, []))
        self.assertIn("$0.34", out)

    def test_atlas_draft_then_finish(self):
        code, out = self.video("--provider", "atlas", "--yes")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.d / "o.mp4").read_bytes(), b"film")
        body = Fake.calls[0][2]
        self.assertEqual((body["duration"], body["resolution"], len(body["reference_images"])), (4, "480p", 1))
        self.assertIn("@image_1", body["prompt"])
        self.assertNotIn("@image1", body["prompt"])
        code, out = self.run_cli("finish", "--job", self.d / "o.mp4.json", "--out", self.d / "f.mp4", "--yes")
        self.assertEqual(code, 0, out)
        self.assertEqual(Fake.calls[1][2]["draft_id"], "a1")

    def test_fal_draft_then_finish(self):
        code, out = self.video("--provider", "fal", "--yes")
        self.assertEqual(code, 0, out)
        self.assertTrue(Fake.calls[0][2]["start_image_url"].startswith("data:image/png;base64,"))
        self.run_cli("finish", "--job", self.d / "o.mp4.json", "--out", self.d / "f.mp4", "--yes")
        self.assertEqual(Fake.calls[1][2], {"draft_id": "d1"})

    def test_a_broken_prompt_is_never_sent(self):
        (self.d / "p.txt").write_text(GOOD.replace("(1.50-4", "(1.75-4"))
        code, _ = self.video("--provider", "atlas", "--yes")
        self.assertEqual((code, Fake.calls), (1, []))


if __name__ == "__main__":
    unittest.main()
