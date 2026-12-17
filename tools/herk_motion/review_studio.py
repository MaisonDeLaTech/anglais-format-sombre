# -*- coding: utf-8 -*-
"""Studio de review AVANT le rendu final : l'utilisateur regarde l'aperçu brouillon, met en pause, entoure / fléche / encadre
sur l'image, écrit son commentaire (rattaché au temps, à la scène et aux mots dits), puis « Enregistrer + copier le prompt ».

  python tools/herk_motion/review_studio.py <projet> [--video renders/apercu-brouillon.mp4] [--port 3020]

  python tools/herk_motion/review_studio.py <projet> --live   # sans MP4 : joue la composition en direct (hyperframes play)

<projet> = dossier HyperFrames (projets/<slug>). Sans --video : le .mp4 le plus récent de renders/.
Lit index.html (scènes, data-start/duration) et transcript.json (mots). Écrit dans <projet>/review/rN/ :
  review.json (les commentaires), cNN.png (l'image annotée de chaque commentaire), prompt.md (le texte à donner à Claude).
Gratuit, 100 % local (http.server), aucune dépendance.
"""
import argparse
import base64
import io
import json
import re
import shutil
import subprocess
import sys
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def scenes_of(proj: Path):
    html = (proj / "index.html").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r'id="el-([^"]+)"[^>]*?data-start="([\d.]+)"[^>]*?data-duration="([\d.]+)"', html):
        if m.group(1) in ("ambient", "vo", "base"):
            continue
        out.append({"id": m.group(1), "start": float(m.group(2)), "end": round(float(m.group(2)) + float(m.group(3)), 3)})
    if not out:  # format short-bleu : <div id="sN" class="scene clip" data-start=… data-duration=…>
        for m in re.finditer(r'id="([^"]+)"\s+class="[^"]*\bscene\b[^"]*"\s+data-start="([\d.]+)"\s+data-duration="([\d.]+)"', html):
            out.append({"id": m.group(1), "start": float(m.group(2)), "end": round(float(m.group(2)) + float(m.group(3)), 3)})
    return out


def comp_duration(proj: Path):
    """Durée de la composition (data-duration de la racine) : le lecteur en direct la donne parfois à 0."""
    m = re.search(r'data-composition-id="[^"]*"[^>]*?data-duration="([\d.]+)"', (proj / "index.html").read_text(encoding="utf-8"))
    return float(m.group(1)) if m else 0.0


def audio_of(proj: Path):
    """Pistes <audio> de la composition, pour que le studio les rejoue lui-même en mode --live."""
    html = (proj / "index.html").read_text(encoding="utf-8")
    out = []
    for tag in re.findall(r"<audio\b[^>]*>", html):
        src = re.search(r'\bsrc="([^"]+)"', tag)
        if not src:
            continue
        st = re.search(r'data-start="([\d.]+)"', tag)
        vol = re.search(r'data-volume="([\d.]+)"', tag)
        out.append({"src": "/media/" + src.group(1), "start": float(st.group(1)) if st else 0.0,
                    "volume": float(vol.group(1)) if vol else 1.0})
    return out


def words_of(proj: Path):
    f = proj / "transcript.json"
    if not f.exists():
        return []
    w = json.loads(f.read_text(encoding="utf-8"))
    w = w if isinstance(w, list) else w.get("words", w)
    out = []
    for x in w:
        t = (x.get("text") or x.get("word") or "").strip()
        if out and t.startswith(("'", "-")):
            out[-1]["text"] += t
            continue
        out.append({"text": t, "start": x["start"], "end": x.get("end", x["start"])})
    return out


def next_round(proj: Path) -> Path:
    rv = proj / "review"
    rv.mkdir(exist_ok=True)
    n = 1 + max([int(p.name[1:]) for p in rv.glob("r*") if p.name[1:].isdigit()] or [0])
    d = rv / f"r{n}"
    d.mkdir()
    return d


def fmt_t(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def build_prompt(proj: Path, d: Path, video: str, comments):
    rel = d.relative_to(proj).as_posix()
    lines = [f"Retours du studio de review — projet {proj.name} — aperçu {video} — {len(comments)} commentaire(s).",
             f"Dossier : {proj.as_posix()}/{rel} (review.json + une image annotée par commentaire).",
             "Applique chaque retour dans build.py, refais la planche, puis rouvre le studio sur un nouvel aperçu brouillon. Pas de rendu final sans mon OK.", ""]
    for i, c in enumerate(comments, 1):
        span = fmt_t(c["t"]) + (f" → {fmt_t(c['t_end'])}" if c.get("t_end") else "")
        said = f" · voix : « {c['words']} »" if c.get("words") else ""
        shapes = ", ".join(f"{s['type']} {s['color']} (x {s['box'][0]:.0%}, y {s['box'][1]:.0%}, l {s['box'][2]:.0%}, h {s['box'][3]:.0%})"
                           for s in c.get("shapes", []))
        lines.append(f"{i}. [{span} · scène {c.get('scene') or '?'}{said}]")
        lines.append(f"   {c['text'].strip() or '(pas de texte, voir l’image)'}")
        if shapes:
            lines.append(f"   Zones entourées : {shapes}")
        if c.get("img"):
            lines.append(f"   Image : {rel}/{c['img']}")
    return "\n".join(lines) + "\n"


def comp_size(proj: Path):
    m = re.search(r'data-width="(\d+)"\s+data-height="(\d+)"', (proj / "index.html").read_text(encoding="utf-8"))
    return (int(m.group(1)), int(m.group(2))) if m else (1080, 1920)


def live_frames(proj: Path, times):
    """Mode --live : capture les images exactes de la composition (hyperframes snapshot), une par commentaire."""
    out = proj / "review" / ".frames"
    shutil.rmtree(out, ignore_errors=True)
    snap = proj / "snapshots"
    shutil.rmtree(snap, ignore_errors=True)
    at = ",".join(f"{t:.2f}" for t in times)
    subprocess.run(f'npx hyperframes snapshot --at {at} --no-end --describe false --timeout 30000',
                   cwd=proj, shell=True, capture_output=True)
    files = sorted(snap.glob("frame-*.png"), key=lambda f: int(f.name.split("-")[1]))
    return files


class H(SimpleHTTPRequestHandler):
    proj: Path = None
    video: str = None
    live: str = None

    def log_message(self, *a):
        pass

    def _json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p in ("/", "/index.html"):
            b = (HERE / "review_studio.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
            return
        if p == "/api/meta":
            rounds = sorted([x.name for x in (self.proj / "review").glob("r*")]) if (self.proj / "review").exists() else []
            w, h = comp_size(self.proj)
            return self._json({"project": self.proj.name, "video": "/media/" + self.video if self.video else None, "video_name": self.video or "direct",
                               "live": self.live, "width": w, "height": h,
                               "scenes": scenes_of(self.proj), "words": words_of(self.proj), "rounds": rounds,
                               "audio": audio_of(self.proj), "duration": comp_duration(self.proj)})
        if p.startswith("/media/"):
            return self._media(self.proj / p[len("/media/"):])
        self.send_error(404)

    def _media(self, f: Path):
        f = f.resolve()
        if self.proj.resolve() not in f.parents or not f.is_file():
            return self.send_error(404)
        size = f.stat().st_size
        ctype = "video/mp4" if f.suffix == ".mp4" else self.guess_type(str(f))
        rng = self.headers.get("Range")
        start, end = 0, size - 1
        if rng and rng.startswith("bytes="):  # sans Range, Chrome ne sait pas avancer dans la vidéo
            a, b = rng[6:].split("-")
            start = int(a) if a else size - int(b)
            end = int(b) if a and b else size - 1
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        with open(f, "rb") as fh:
            fh.seek(start)
            left = end - start + 1
            try:
                while left > 0:
                    chunk = fh.read(min(1 << 20, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
            except (ConnectionResetError, BrokenPipeError):
                pass

    def do_POST(self):
        if self.path != "/api/save":
            return self.send_error(404)
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
        comments = data.get("comments", [])
        d = next_round(self.proj)
        frames = live_frames(self.proj, [c["t"] for c in comments]) if self.live else []
        for i, c in enumerate(comments, 1):
            img = c.pop("image", None)
            if img and img.startswith("data:image/png;base64,"):
                name = f"c{i:02d}.png"
                raw = base64.b64decode(img.split(",", 1)[1])
                if self.live and i <= len(frames):  # image réelle + calque des dessins
                    from PIL import Image
                    layer = Image.open(io.BytesIO(raw)).convert("RGBA")
                    base = Image.open(frames[i - 1]).convert("RGBA").resize(layer.size)
                    Image.alpha_composite(base, layer).convert("RGB").save(d / name)
                else:
                    (d / name).write_bytes(raw)
                c["img"] = name
        (d / "review.json").write_text(json.dumps({"video": self.video, "comments": comments}, ensure_ascii=False, indent=1), encoding="utf-8")
        prompt = build_prompt(self.proj, d, self.video, comments)
        (d / "prompt.md").write_text(prompt, encoding="utf-8")
        print(f"[review] {len(comments)} commentaire(s) -> {d}")
        self._json({"ok": True, "dir": d.as_posix(), "prompt": prompt})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--video")
    ap.add_argument("--port", type=int, default=3020)
    ap.add_argument("--open", action="store_true", help="ouvre le navigateur par défaut")
    ap.add_argument("--live", action="store_true", help="pas de MP4 : la composition est jouée en direct (hyperframes play)")
    a = ap.parse_args()
    proj = Path(a.project).resolve()
    if not (proj / "index.html").exists():
        sys.exit(f"pas un projet HyperFrames : {proj}")
    video = a.video
    if a.live:
        lp = a.port + 1
        subprocess.Popen(f"npx hyperframes play . --port {lp} --no-open", cwd=proj, shell=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        H.live = f"http://localhost:{lp}"
    elif not video:
        mp4s = sorted((proj / "renders").glob("*.mp4"), key=lambda p: p.stat().st_mtime)
        if not mp4s:
            sys.exit("aucun .mp4 dans renders/ : faire d'abord un aperçu brouillon (npx hyperframes render --quality draft)")
        video = mp4s[-1].relative_to(proj).as_posix()
    H.proj, H.video = proj, Path(video).as_posix() if video else None
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    url = f"http://localhost:{a.port}/"
    print(f"Studio de review : {url}  (projet {proj.name}, {'en direct via ' + H.live if H.live else 'vidéo ' + H.video})")
    if a.open:
        webbrowser.open(url)
    srv.serve_forever()


if __name__ == "__main__":
    main()
