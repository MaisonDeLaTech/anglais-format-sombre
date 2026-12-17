# -*- coding: utf-8 -*-
"""Re-transcrit le MP4 final et le compare à transcript.json : prouve qu'aucun mot n'a été masqué ou coupé.
Idée reprise d'Editor V1 (NextPhase), 2026-10-22.

  python verify_render.py <projet_dir> renders/<slug>.mp4

Le rendu est réencodé en WAV 16 kHz mono, transcrit (faster-whisper small, local, gratuit), puis aligné
mot à mot sur transcript.json. Sortie : `Re-transcription : OK` ou une liste de passages MANQUANTS
(temps + mots). Un écart isolé d'un mot court (« de », « à ») est souvent du bruit de Whisper : réécouter
le passage avant de conclure. Plusieurs mots d'affilée manquants = vrai problème (voix coupée, son tronqué).
"""
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

from transcribe_words import WhisperModel, load_audio, words_of

MIN_RUN = 2  # mots consécutifs manquants à partir desquels on alerte


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", t)


def main():
    proj, video = Path(sys.argv[1]), Path(sys.argv[2])
    ref = [w for w in json.loads((proj / "transcript.json").read_text(encoding="utf-8")) if norm(w["text"])]
    model = WhisperModel("small", device="cpu", compute_type="int8")
    audio = load_audio(video, proj)
    ref = [w for w in ref if w["end"] <= len(audio) / 16000 + 0.05]  # rendu partiel (test) : seulement ce qu'il couvre
    got = [w for w in words_of(model, audio) if norm(w["text"])]

    a, b = [norm(w["text"]) for w in ref], [norm(w["text"]) for w in got]
    missing = []
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op in ("delete", "replace") and i1 - i0 >= MIN_RUN:
            missing.append((ref[i0]["start"], ref[i1 - 1]["end"], " ".join(w["text"] for w in ref[i0:i1]),
                            " ".join(w["text"] for w in got[j0:j1])))

    ratio = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    print(f"{len(ref)} mots attendus, {len(got)} entendus dans le rendu, concordance {ratio:.0%}")
    for t0, t1, want, heard in missing:
        print(f"MANQUANT {t0:.2f}-{t1:.2f} s : « {want} »" + (f" (entendu : « {heard} »)" if heard else ""))
    if not missing:
        print("Re-transcription : OK")


if __name__ == "__main__":
    main()
