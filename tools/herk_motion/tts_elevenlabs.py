"""Voix ElevenLabs + timings mot à mot (tirés de l'alignement caractère par caractère d'ElevenLabs).

python tts_elevenlabs.py <script.txt> <dossier_projet> [--voice ID] [--speed 1.06]
Écrit : <dossier>/assets/vo.mp3 et <dossier>/transcript.json ([{text, start, end}, ...]).
Voix par défaut : Noé (7pDdnNI6PhXmAp0pXFZm), demandée par l'utilisateur le 2026-10-21.
"""
import argparse
import base64
import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

ap = argparse.ArgumentParser()
ap.add_argument("script")
ap.add_argument("out")
ap.add_argument("--voice", default="7pDdnNI6PhXmAp0pXFZm")
ap.add_argument("--model", default=os.getenv("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2"))
ap.add_argument("--speed", type=float, default=1.06)
ap.add_argument("--stability", type=float, default=0.6)
ap.add_argument("--similarity", type=float, default=0.8)
ap.add_argument("--style", type=float, default=0.6)
a = ap.parse_args()

key = os.getenv("ELEVENLABS_API_KEY")
if not key:
    sys.exit("ELEVENLABS_API_KEY manquant dans .env")

text = Path(a.script).read_text(encoding="utf-8").strip()
r = requests.post(
    f"https://api.elevenlabs.io/v1/text-to-speech/{a.voice}/with-timestamps",
    headers={"xi-api-key": key, "Content-Type": "application/json"},
    json={"text": text, "model_id": a.model,
          "voice_settings": {"stability": a.stability, "similarity_boost": a.similarity, "style": a.style, "use_speaker_boost": True, "speed": a.speed}},
    timeout=180,
)
if r.status_code != 200:
    sys.exit(f"ElevenLabs {r.status_code}: {r.text[:400]}")
d = r.json()
out = Path(a.out)
(out / "assets").mkdir(parents=True, exist_ok=True)
(out / "assets" / "vo.mp3").write_bytes(base64.b64decode(d["audio_base64"]))

al = d.get("alignment") or d["normalized_alignment"]
chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
words, cur, s0, e0 = [], "", None, None
for c, s, e in zip(chars, st, en):
    if c.isspace():
        if cur:
            words.append({"text": cur, "start": round(s0, 3), "end": round(e0, 3)})
        cur, s0 = "", None
        continue
    if s0 is None:
        s0 = s
    cur += c
    e0 = e
if cur:
    words.append({"text": cur, "start": round(s0, 3), "end": round(e0, 3)})
(out / "transcript.json").write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding="utf-8")
print(f"OK {len(words)} mots, fin voix {words[-1]['end']:.2f}s, {len(text)} caractères")
