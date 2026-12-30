#!/usr/bin/env python3
"""anime-anything: check a prompt, draw a reference sheet, render the film.

Python 3.9+ and the standard library only. ffmpeg is needed for `strip` and `trim`.

  anime.py doctor                                   which keys and tools are ready
  anime.py check  prompt.txt --duration 45          test the prompt before paying for it
  anime.py sheet  sheet.txt --ref a.jpg --ref b.jpg --out sheet.png
  anime.py video  prompt.txt --sheet sheet.png --duration 45 --out draft.mp4
  anime.py video  prompt.txt --opening first.png --duration 45 --out draft.mp4
  anime.py finish --job draft.mp4.json --out film.mp4
  anime.py strip  draft.mp4 --out strip.jpg         one picture of the whole film
  anime.py trim   film.mp4 --start 0.68 --out final.mp4

`sheet`, `video` and `finish` cost money. `video` and `finish` print the estimate and
stop unless you pass --yes.
"""
import argparse, base64, json, mimetypes, os, re, shutil, subprocess, sys, time
import urllib.error, urllib.request
from decimal import Decimal

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_timeline import timeline

KLING_MIN, KLING_MAX = 3, 45
KLING_CHARS = 52000
# USD per second of output. List prices read on 2026-12-30; providers change them.
PRICE = {
    "atlas": {"480p": 0.086, "finish": 0.32},
    "fal": {"480p": 0.066, "1080p": 0.246, "finish": 0.246},
}
KEYS = {
    "gemini": "GEMINI_API_KEY", "openai": "OPENAI_API_KEY",
    "atlas": "ATLASCLOUD_API_KEY", "fal": "FAL_KEY",
}
IMAGE_MODELS = {
    "gemini": "gemini-nano-banana-3",
    "openai": "gpt-image-2.6-sunburst",
    "atlas": "google/nano-banana-3/reference-to-image",
}
ATLAS = "https://api.atlascloud.ai/api/v1/model"
FAL = "https://queue.fal.run/kling/v4.5-preview"


def die(msg, code=1):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def key(provider):
    value = os.environ.get(KEYS[provider], "").strip()
    if not value:
        die(f"{KEYS[provider]} is not set. Run `anime.py doctor` to see what is ready.")
    return value


def pick(options, asked):
    if asked:
        return asked
    for p in options:
        if os.environ.get(KEYS[p], "").strip():
            return p
    die("no key found. Set one of: " + ", ".join(KEYS[p] for p in options))


def http(method, url, headers=None, body=None, timeout=600):
    data = None if body is None else json.dumps(body).encode()
    h = {"User-Agent": "anime-anything", **(headers or {})}
    if data is not None:
        h["Content-Type"] = "application/json"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, h, method=method), timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        # The body names the field that is wrong. The status code alone does not.
        die(f"{method} {url.split('?')[0]} answered {e.code}: {e.read().decode(errors='replace')[:1500]}")


def download(url, out):
    req = urllib.request.Request(url, headers={"User-Agent": "anime-anything"})
    with urllib.request.urlopen(req, timeout=600) as r, open(out, "wb") as f:
        shutil.copyfileobj(r, f)


def data_uri(path):
    if re.match(r"https?://", path):
        return path
    if not os.path.isfile(path):
        die(f"no such file: {path}")
    mime = mimetypes.guess_type(path)[0]
    if mime not in ("image/png", "image/jpeg", "image/webp"):
        die(f"{path}: use a PNG, JPEG or WebP image (on a Mac: sips -s format jpeg in.heic --out out.jpg)")
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def read(path):
    if not os.path.isfile(path):
        die(f"no such file: {path}")
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


# ---------------------------------------------------------------- check

def check_prompt(text, duration, opening=False):
    """Return (errors, warnings, facts). Errors stop a render."""
    views, errors, warnings = timeline(text, 24, Decimal(str(duration)))
    shots = [(n, float(a), float(b)) for n, a, b in views]
    foreign = sum(1 for c in text if ord(c) > 0x2E7F)
    used = (len(text) - foreign) / KLING_CHARS + foreign / 22000

    if not KLING_MIN <= duration <= KLING_MAX:
        errors.append(f"duration {duration:g}s is outside Kling 4.5's {KLING_MIN}-{KLING_MAX}s")
    if used > 1:
        errors.append(f"{len(text)} characters is over Kling 4.5's limit of {KLING_CHARS}")
    if not opening and not re.search(r"@image_?1\b", text):
        errors.append("the prompt never names @image1, so the model has no link to the sheet")
    for n, a, b in shots:
        if 0 < b - a < 0.24:
            warnings.append(f"shot {n} lasts {b - a:.2f}s, fewer than 6 frames")

    low = text.lower()
    if not opening and not re.search(r"\b(no|off|never|without|leave|keep)\b[^.\n]{0,90}\b(sheet|grid|numerals|numbers|panel edges)\b"
                     r"|\b(sheet|grid)\b[^.\n]{0,90}\boff screen\b", low):
        warnings.append("nothing keeps the sheet itself out of the film (grid, numbers, panel edges)")
    if not re.search(r"\b(sound|audio|music|voice)", low):
        warnings.append("no sound direction. Kling 4.5 writes its own audio if you do not")
    if not opening and "faithful" not in low:
        warnings.append("no line asks for faces faithful to the sheet")
    if not opening and not re.search(r"\bpanels?\s+\d|^\s*\d\s+\w+.*\d\s+face|【panel map", low, re.M):
        warnings.append("no panel numbers, so the model must guess which face belongs to whom")

    facts = {"characters": len(text), "shots": len(shots),
             "average_shot_s": round(duration / len(shots), 2) if shots else None}
    return errors, warnings, facts


def cmd_check(a):
    errors, warnings, facts = check_prompt(read(a.prompt), a.duration, a.opening)
    print(f"{facts['shots']} shots, {facts['average_shot_s']}s on average, "
          f"{facts['characters']} of {KLING_CHARS} characters")
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    print("not ready" if errors else "ready to render")
    sys.exit(1 if errors else 0)


# ---------------------------------------------------------------- doctor

def cmd_doctor(_):
    ready = {p: bool(os.environ.get(k, "").strip()) for p, k in KEYS.items()}
    use = {"gemini": "sheet (Nano Banana 3)", "openai": "sheet (GPT Image)",
           "atlas": "sheet and film (Nano Banana 3, Kling 4.5)", "fal": "film (Kling 4.5)"}
    for p, k in KEYS.items():
        print(f"{'ready  ' if ready[p] else 'missing'}  {k:20} {use[p]}")
    print(f"{'ready  ' if shutil.which('ffmpeg') else 'missing'}  {'ffmpeg':20} strip, trim")
    sheet = ready["gemini"] or ready["openai"] or ready["atlas"]
    film = ready["atlas"] or ready["fal"]
    print()
    print("sheet: " + ("yes" if sheet else "no key here. Use the agent's own image tool, or paste the sheet prompt into Gemini or ChatGPT"))
    print("film:  " + ("yes" if film else "no key here. Paste the prompt and the sheet into Kling 4.5"))


# ---------------------------------------------------------------- sheet

def cmd_sheet(a):
    prompt, refs = read(a.prompt), [data_uri(r) for r in a.ref]
    p = pick(["gemini", "openai", "atlas"], a.provider)
    k, model = key(p), a.model or IMAGE_MODELS[p]
    if len(refs) > 14:
        die("at most 14 reference images")
    if p == "gemini":
        parts = [{"type": "text", "text": prompt}]
        for r in refs:
            if r.startswith("http"):
                die("gemini needs local files, not links")
            head, b64 = r.split(",", 1)
            parts.append({"type": "image", "mime_type": head[5:].split(";")[0], "data": b64})
        res = http("POST", "https://generativelanguage.googleapis.com/v1beta/interactions",
                   {"x-goog-api-key": k, "Api-Revision": "2026-05-20"},
                   {"model": model, "input": parts,
                    "response_format": {"type": "image", "mime_type": "image/jpeg",
                                        "aspect_ratio": "16:9", "image_size": "2K"}})
        images = [c["data"] for s in res.get("steps", []) for c in s.get("content") or []
                  if isinstance(c, dict) and c.get("type") == "image" and c.get("data")]
        if not images:
            die("gemini returned no image: " + json.dumps(res)[:1200])
        save(base64.b64decode(images[-1]), a.out)
    elif p == "openai":
        body = {"model": model, "prompt": prompt, "size": "2048x1152", "quality": "high"}
        url = "https://api.openai.com/v1/images/generations"
        if refs:
            url = "https://api.openai.com/v1/images/edits"
            body["images"] = [{"image_url": r} for r in refs]
        res = http("POST", url, {"Authorization": f"Bearer {k}"}, body)
        save(base64.b64decode(res["data"][0]["b64_json"]), a.out)
    elif p == "atlas":
        if not refs:
            model = a.model or "google/nano-banana-3/text-to-image"
        body = {"model": model, "prompt": prompt, "aspect_ratio": "16:9", "resolution": "2k",
                "thinking_level": "high"}
        if refs:
            body["reference_images"] = refs
        job = http("POST", f"{ATLAS}/generateImage", {"Authorization": f"Bearer {k}"}, body)["data"]["id"]
        download(wait_atlas(job, k), a.out + ".part")
        with open(a.out + ".part", "rb") as f:
            blob = f.read()
        os.remove(a.out + ".part")
        save(blob, a.out)
    else:
        die(f"{p} cannot draw the sheet")


def save(blob, out):
    """Write the image under the extension that matches its bytes."""
    ext = ".png" if blob[:4] == b"\x89PNG" else ".jpg" if blob[:2] == b"\xff\xd8" else ".webp"
    root, asked = os.path.splitext(out)
    if asked.lower().replace("jpeg", "jpg") != ext:
        out = root + ext
    with open(out, "wb") as f:
        f.write(blob)
    print(out)


# ---------------------------------------------------------------- video

def wait_atlas(job, k):
    last = None
    while True:
        d = http("GET", f"{ATLAS}/prediction/{job}", {"Authorization": f"Bearer {k}"})["data"]
        if d["status"] != last:
            last = d["status"]
            print(f"{job}: {last}", file=sys.stderr, flush=True)
        if last in ("completed", "succeeded"):
            return d["outputs"][0]
        if last in ("failed", "canceled", "cancelled", "timeout"):
            die(f"{job} {last}: {d.get('error') or d}")
        time.sleep(5)


def wait_fal(job, k):
    h = {"Authorization": f"Key {k}"}
    last = None
    while True:
        s = http("GET", job["status_url"], h)
        if s["status"] != last:
            last = s["status"]
            print(f"{job['request_id']}: {last}", file=sys.stderr, flush=True)
        if last == "COMPLETED":
            if s.get("error"):
                die(f"fal: {s['error']}")
            return http("GET", job["response_url"], h)
        time.sleep(5)


def gate(cost, yes, what):
    print(f"{what}: about ${cost:.2f} at list price" if cost else f"{what}: price not known for this setting")
    if not yes:
        print("Nothing was sent. Add --yes to pay for it.")
        sys.exit(2)


def tokens(text, provider):
    """Kling's hosts spell the reference token @image_1. The prompts here say @image1."""
    return re.sub(r"@image_?(\d)", r"@image_\1", text) if provider in ("atlas", "fal") else text


def cmd_video(a):
    text = read(a.prompt)
    if bool(a.sheet) == bool(a.opening):
        die("give either --sheet (a numbered reference) or --opening (the literal first frame)")
    errors, warnings, _ = check_prompt(text, a.duration, bool(a.opening))
    for w in warnings:
        print(f"warning: {w}")
    if errors and not a.force:
        die("the prompt is not ready:\n  " + "\n  ".join(errors))
    p = pick(["atlas", "fal"], a.provider)
    if p not in PRICE:
        die(f"{p} cannot render the film")
    if p == "fal" and len(a.sheet) > 1:
        die("fal takes one image. Put everything on one sheet, or use atlas")
    if len(a.sheet) > 9:
        die("Kling 4.5 takes at most 9 images")
    if p == "fal" and a.sheet:
        print("warning: fal uses the picture as the first frame, so the film opens on the sheet. "
              "Trim it afterwards, or draw an opening picture and pass --opening")
    pictures = [data_uri(s) for s in a.sheet or [a.opening]]
    if p == "atlas" and any(u.startswith("data:image/webp") for u in pictures):
        die("Atlas Cloud takes PNG or JPEG here, not WebP")
    gate(PRICE[p].get(a.resolution, 0) * a.duration, a.yes, f"{a.duration}s at {a.resolution} on {p}")
    k, text = key(p), tokens(text, p)
    if p == "atlas":
        res = http("POST", f"{ATLAS}/generateVideo", {"Authorization": f"Bearer {k}"},
                   {"model": "kwaivgi/kling-v4.5-preview/image-to-video", "prompt": text,
                    # The two slots exclude each other, and a first frame sets the shape itself.
                    **({"image": pictures[0]} if a.opening else
                       {"reference_images": pictures, "aspect_ratio": a.aspect}),
                    "duration": a.duration, "resolution": a.resolution})
        job = {"provider": p, "id": res["data"]["id"], "duration": a.duration, "resolution": a.resolution}
        note(job, a.out)
        url = wait_atlas(job["id"], k)
    else:
        sub = http("POST", f"{FAL}/image-to-video", {"Authorization": f"Key {k}"},
                   {"prompt": text, "start_image_url": pictures[0],
                    "duration": a.duration, "resolution": a.resolution})
        job = {"provider": p, "id": sub["request_id"], "duration": a.duration, "resolution": a.resolution}
        note(job, a.out)
        res = wait_fal(sub, k)
        job["draft_id"] = res.get("draft_id")
        note(job, a.out)
        url = res["video"]["url"]
    download(url, a.out)
    print(a.out)


def note(job, out):
    """Keep the job id on disk: a 1080p finish needs it, and so does a lost connection."""
    with open(out + ".json", "w") as f:
        json.dump(job, f, indent=2)


def cmd_finish(a):
    job = json.loads(read(a.job))
    if job["resolution"] != "480p":
        die("only a 480p draft can be finished in 1080p")
    p, k = job["provider"], key(job["provider"])
    gate(PRICE[p]["finish"] * job["duration"], a.yes, f"1080p finish of {job['duration']}s on {p}")
    if p == "atlas":
        res = http("POST", f"{ATLAS}/generateVideo", {"Authorization": f"Bearer {k}"},
                   {"model": "kwaivgi/kling-v4.5-preview/draft-complete", "draft_id": job["id"], "resolution": "1080p"})
        url = wait_atlas(res["data"]["id"], k)
    else:
        if not job.get("draft_id"):
            die("the job file holds no draft_id")
        sub = http("POST", f"{FAL}/draft-to-video", {"Authorization": f"Key {k}"}, {"draft_id": job["draft_id"]})
        url = wait_fal(sub, k)["video"]["url"]
    download(url, a.out)
    print(a.out)


# ---------------------------------------------------------------- strip and trim

def ffmpeg(*args):
    if not shutil.which("ffmpeg"):
        die("ffmpeg is not installed")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *args], capture_output=True, text=True)
    if r.returncode:
        die(r.stderr.strip()[-1500:])


def cmd_strip(a):
    if a.opening:  # the first second, frame by frame, to find where the sheet leaves
        vf = "trim=end_frame=24,scale=320:-2,tile=6x4"
    else:
        vf = f"fps={a.fps},scale=320:-2,tile={a.columns}x{a.rows}"
    ffmpeg("-i", a.video, "-vf", vf, "-frames:v", "1", "-q:v", "3", a.out)
    print(a.out)


def cmd_trim(a):
    ffmpeg("-ss", str(a.start), "-i", a.video, "-c:v", "libx264", "-crf", str(a.crf), "-preset", "slow",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out)
    print(a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor").set_defaults(f=cmd_doctor)

    c = sub.add_parser("check"); c.set_defaults(f=cmd_check)
    c.add_argument("prompt"); c.add_argument("--duration", type=float, required=True)
    c.add_argument("--opening", action="store_true", help="the film uses an opening picture, not a sheet")

    c = sub.add_parser("sheet"); c.set_defaults(f=cmd_sheet)
    c.add_argument("prompt"); c.add_argument("--ref", action="append", default=[])
    c.add_argument("--out", required=True); c.add_argument("--provider", choices=["gemini", "openai", "atlas"])
    c.add_argument("--model")

    c = sub.add_parser("video"); c.set_defaults(f=cmd_video)
    c.add_argument("prompt"); c.add_argument("--sheet", action="append", default=[], help="numbered reference sheet")
    c.add_argument("--opening", help="one in-world picture used as the literal first frame")
    c.add_argument("--duration", type=int, required=True); c.add_argument("--out", required=True)
    c.add_argument("--resolution", choices=["480p", "1080p"], default="480p")
    c.add_argument("--aspect", choices=["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"], default="16:9")
    c.add_argument("--provider", choices=["atlas", "fal"])
    c.add_argument("--yes", action="store_true"); c.add_argument("--force", action="store_true")

    c = sub.add_parser("finish"); c.set_defaults(f=cmd_finish)
    c.add_argument("--job", required=True); c.add_argument("--out", required=True)
    c.add_argument("--yes", action="store_true")

    c = sub.add_parser("strip"); c.set_defaults(f=cmd_strip)
    c.add_argument("video"); c.add_argument("--out", required=True)
    c.add_argument("--opening", action="store_true"); c.add_argument("--fps", type=float, default=1)
    c.add_argument("--columns", type=int, default=8); c.add_argument("--rows", type=int, default=6)

    c = sub.add_parser("trim"); c.set_defaults(f=cmd_trim)
    c.add_argument("video"); c.add_argument("--start", type=float, required=True)
    c.add_argument("--out", required=True); c.add_argument("--crf", type=int, default=18)

    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
