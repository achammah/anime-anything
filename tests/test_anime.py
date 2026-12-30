"""python3 -m unittest discover tests   (no key, no network, no cost)"""
import contextlib, http.server, importlib.util, io, json, os, pathlib, re, subprocess, sys, tempfile, threading, unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("anime", ROOT / "skills/anime-anything/scripts/anime.py")
SKILL = ROOT / "skills/anime-anything"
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
        for name, seconds in (("the-tell", 45), ("dead-center", 45), ("last-bus", 15), ("hand", 15)):
            text = (ROOT / "examples" / name / "prompt.txt").read_text(encoding="utf-8")
            self.assertEqual(self.errors(text, seconds), [], name)

    def test_each_fault_is_caught(self):
        cases = {
            "gap": GOOD.replace("(1.50-4", "(1.75-4"),
            "overlap": GOOD.replace("(1.50-4", "(1.25-4"),
            "gap at 0": GOOD.replace("(0.00", "(0.50"),
            "Last end": GOOD.replace("4.00 |", "3.50 |"),
            "expected view 02": GOOD.replace("\n02", "\n03"),
            "@image1": GOOD.replace("@image1", "the sheet"),
            "No timed views": "A runs. @image1",
            "limit": GOOD + "x" * 52000,
        }
        for word, text in cases.items():
            self.assertTrue(any(word in e for e in self.errors(text)), word)

    def test_time_first_format(self):
        text = GOOD.replace("01 (0.00-1.50 | wide)", "0-1.5s (Wide)").replace("02 (1.50-4.00 | close)", "1.5-4s (Close)")
        self.assertEqual(anime.check_prompt(text, 4)[:2], ([], []))

    def test_opening_picture_needs_no_sheet_words(self):
        text = "A runs. No music.\n01 (0-4 | wide) A runs."
        self.assertTrue(self.errors(text))
        self.assertEqual(anime.check_prompt(text, 4, opening=True)[:2], ([], []))

    def test_duration_limits(self):
        self.assertTrue(self.errors(GOOD, 46))


class Tools(unittest.TestCase):
    """Every command the guides tell the agent to run."""
    def run_tool(self, name, *args):
        return subprocess.run([sys.executable, "-B", f"scripts/{name}.py", *map(str, args)],
                              cwd=SKILL, capture_output=True, text=True)

    def ok(self, name, *args):
        r = self.run_tool(name, *args)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def test_documented_commands(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            self.ok("check_timeline", "assets/the-tell.txt", "--refs", "@image1")
            self.ok("board", "assets/the-tell.csv", "--prompt", "assets/the-tell.txt", "--html", t / "b.html")
            self.ok("check_states", "assets/the-tell-states.csv", "--board", "assets/the-tell.csv")
            self.ok("chess_board", "--demo", "--out", t / "chess")
            self.ok("compare_revisions", "assets/action.txt", "assets/the-tell.txt")
            self.assertIn("39–45 s", self.ok("moment_board", "assets/third-wheel.json", "assets/third-wheel.txt"))
            self.ok("direct", "assets/vertical-access.json", "--states", "assets/vertical-access-states.csv",
                    "--plan", "--no-pdf", "--out", t / "comedy")
            self.ok("direct", "assets/last-kite.json", "--plan", "--no-pdf", "--out", t / "kite")

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "the example diagrams need numpy")
    def test_the_illustrated_example(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            self.ok("signal_study", "--out", t / "demo/frames")
            pdf = [] if importlib.util.find_spec("reportlab") else ["--no-pdf"]
            self.ok("direct", "assets/signal.json", "--media", t / "demo", *pdf, "--out", t / "film")
            self.assertEqual((t / "film/storyboard.pdf").exists(), not pdf)

    def test_a_short_film(self):
        """The storyboard tools follow the film length, not 45 seconds."""
        film = json.loads((SKILL / "assets/signal.json").read_text(encoding="utf-8"))
        scene = film["scenes"][0]
        scene["shots"] = [{**shot, "frame": ""} for shot in scene["shots"][:2]]
        end = scene["shots"][-1]["end"]
        film.update(seconds=end, scenes=[scene])
        film["proof"]["cards"] = [dict(film["proof"]["cards"][0], ref="01", frame="")]
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            (t / "film.json").write_text(json.dumps(film), encoding="utf-8")
            self.ok("direct", t / "film.json", "--plan", "--no-pdf", "--out", t / "out")
            page = (t / "out/timing.html").read_text(encoding="utf-8")
            self.assertIn(f'data-seconds="{end:g}"', page)
            self.assertIn(f"{end:.2f} seconds", (t / "out/film.txt").read_text(encoding="utf-8"))
            self.assertEqual(self.run_tool("board", t / "out/shots.csv").returncode, 1)

    def test_every_link_and_path_resolves(self):
        bad = []
        for f in [ROOT / "README.md", *SKILL.rglob("*.md")]:
            text = f.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
                if not link.startswith("http") and not (f.parent / link).exists():
                    bad.append(f"{f.name}: {link}")
        for path in re.findall(r"`((?:references|assets|scripts)/[\w.-]+)", (SKILL / "SKILL.md").read_text(encoding="utf-8")):
            if not (SKILL / path).exists():
                bad.append(f"SKILL.md: {path}")
        self.assertEqual(bad, [])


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

    def test_opening_picture_is_the_first_frame(self):
        (self.d / "p.txt").write_text("A runs. No music.\n01 (0-4 | wide) A runs.")
        for host, field in (("atlas", "image"), ("fal", "start_image_url")):
            Fake.calls, Fake.polls = [], 0
            code, out = self.run_cli("video", self.d / "p.txt", "--opening", self.d / "s.png", "--duration", 4,
                                     "--out", self.d / "o.mp4", "--provider", host, "--yes")
            self.assertEqual(code, 0, out)
            body = Fake.calls[0][2]
            self.assertTrue(body[field].startswith("data:image/png"))
            self.assertNotIn("reference_images", body)

    def test_sheet_or_opening_never_both(self):
        self.assertEqual(self.video("--opening", self.d / "s.png", "--yes")[0], 1)
        self.assertEqual(Fake.calls, [])

    def test_fal_draft_then_finish(self):
        code, out = self.video("--provider", "fal", "--yes")
        self.assertEqual(code, 0, out)
        self.assertIn("opens on the sheet", out)
        self.assertTrue(Fake.calls[0][2]["start_image_url"].startswith("data:image/png;base64,"))
        self.run_cli("finish", "--job", self.d / "o.mp4.json", "--out", self.d / "f.mp4", "--yes")
        self.assertEqual(Fake.calls[1][2], {"draft_id": "d1"})

    def test_a_broken_prompt_is_never_sent(self):
        (self.d / "p.txt").write_text(GOOD.replace("(1.50-4", "(1.75-4"))
        code, _ = self.video("--provider", "atlas", "--yes")
        self.assertEqual((code, Fake.calls), (1, []))


if __name__ == "__main__":
    unittest.main()
