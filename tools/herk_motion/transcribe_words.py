# -*- coding: utf-8 -*-
"""Transcription mot à mot locale et gratuite (faster-whisper small, français) pour /herk-motion.

  python transcribe_words.py <audio.mp3> <projet_dir>            # transcrit + contrôle des trous
  python transcribe_words.py <audio.mp3> <projet_dir> --check    # contrôle seul du transcript.json existant
  python transcribe_words.py <audio.mp3> <projet_dir> --lang en  # autre langue que le français
Écrit <projet_dir>/transcript.json ([{text, start, end}]) et affiche le texte avec les temps.
Réencode d'abord en WAV 16 kHz mono (sinon hallucinations sur les MP3 ElevenLabs).

Contrôle « phrase oubliée » (repris de Persa Shorts) : Whisper saute parfois un bout de voix sans
erreur, et toute la typo se décale. Chaque trou de plus de 0,7 s sans mot est mesuré : si l'audio
y est fort (voix, pas silence), la fenêtre est retranscrite seule et les mots sont réinsérés.
Ce qui reste suspect est signalé en ALERTE.

Calage après les pauses (repris de snap-onsets d'Editor V1, 2026-10-22) : Whisper place le 1er mot
après un vrai silence 60 à 220 ms trop tôt, donc la typo arrive avant le son. On mesure les pauses
(ffmpeg silencedetect, -38 dB, 0,12 s mini) et seul ce 1er mot est recalé sur la fin de la pause.
Les creux plus courts (plosives dans un mot) ne bougent pas. --sans-calage pour couper.
"""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

SR = 16000
LANG = sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else "fr"  # --lang en pour une voix anglaise
GAP = 0.7          # secondes sans mot qui méritent un contrôle
SPEECH_DB = -38.0  # volume moyen au-dessus = probablement de la voix, pas du silence


def load_audio(src, proj):
    wav = proj / "_vo16k.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(wav)], check=True)
    with wave.open(str(wav)) as f:  # tableau direct : faster-whisper 1.2 + PyAV 19 plantent sur decode_audio
        audio = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    wav.unlink()
    return audio


def mean_db(audio, a, b):
    seg = audio[int(a * SR):int(b * SR)]
    if not len(seg):
        return -99.0
    rms = float(np.sqrt(np.mean(seg ** 2)))
    return 20 * np.log10(rms) if rms > 0 else -99.0


def words_of(model, audio, offset=0.0):
    segs, _ = model.transcribe(audio, language=LANG, word_timestamps=True, vad_filter=False)
    return [{"text": w.word.strip(), "start": round(w.start + offset, 3), "end": round(w.end + offset, 3)}
            for s in segs for w in s.words if w.word.strip()]


def snap_onsets(words, src, db=-38, mini=0.12):
    """Recale le 1er mot après chaque vraie pause sur la fin de la pause. Renvoie la liste des mots bougés."""
    err = subprocess.run(["ffmpeg", "-nostdin", "-i", str(src), "-af", f"silencedetect=noise={db}dB:d={mini}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    sil = list(zip([float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)],
                   [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", err)]))
    used, moved = set(), []
    for s, e in sil:
        for i, w in enumerate(words):
            if w["start"] >= s - 0.05 and i not in used:
                if w["start"] < e < w["end"] - 0.04 and (i + 1 == len(words) or e < words[i + 1]["start"]):
                    moved.append((w["text"], w["start"], e))
                    w["start"] = round(e, 3)
                used.add(i)
                break
    return moved


def gaps(words, dur):
    out, prev = [], 0.0
    for w in words:
        if w["start"] - prev > GAP:
            out.append((prev, w["start"]))
        prev = max(prev, w["end"])
    if dur - prev > GAP:
        out.append((prev, dur))
    return out


def main():
    src, proj = Path(sys.argv[1]), Path(sys.argv[2])
    check_only = "--check" in sys.argv
    no_gap = "--sans-controle" in sys.argv  # short-depuis-long : vidéo longue avec musique, pas de contrôle
    audio = load_audio(src, proj)
    dur = len(audio) / SR
    out = proj / "transcript.json"

    if check_only:
        words = json.loads(out.read_text(encoding="utf-8"))
    else:
        model = WhisperModel("small", device="cpu", compute_type="int8")
        words = words_of(model, audio)
        for g0, g1 in ([] if no_gap else gaps(words, dur)):  # retranscrit seul chaque trou où il y a du son
            if mean_db(audio, g0, g1) < SPEECH_DB:
                continue
            w0, w1 = max(0.0, g0 - 0.4), min(dur, g1 + 0.4)
            added = [w for w in words_of(model, audio[int(w0 * SR):int(w1 * SR)], w0)
                     if g0 - 0.05 <= w["start"] <= g1 + 0.05]
            if added:
                print(f"RÉCUPÉRÉ : {len(added)} mot(s) oublié(s) entre {g0:.2f} et {g1:.2f} s")
                words.extend(added)
        words.sort(key=lambda w: w["start"])
        if "--sans-calage" not in sys.argv:
            moved = snap_onsets(words, src)
            print(f"Calage après pause : {len(moved)} mot(s) recalé(s)")
            for t, a, b in moved:
                print(f"  {t:<16} {a:7.3f} -> {b:7.3f}  (+{(b - a) * 1000:.0f} ms)")
        out.write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding="utf-8")

    line = []
    for w in words:  # une phrase par ligne, mot@temps : sert à caler les scènes
        line.append(f"{w['text']}@{w['start']:.2f}")
        if w["text"][-1] in ".?!,":
            print(" ".join(line)); line = []
    if line:
        print(" ".join(line))

    if not words:
        sys.exit("ALERTE : aucun mot. Il y a bien de la voix dans le MP3 ?")
    if no_gap:
        return
    loud = [(g0, g1, mean_db(audio, g0, g1)) for g0, g1 in gaps(words, dur)]
    loud = [x for x in loud if x[2] >= SPEECH_DB]
    print(f"\n{len(words)} mots, de {words[0]['start']:.2f} à {words[-1]['end']:.2f} s sur {dur:.2f} s")
    for g0, g1, db in loud:
        print(f"ALERTE : {g0:.2f}-{g1:.2f} s sans aucun mot mais le son est à {db:.1f} dB. "
              f"Écouter ce passage : la transcription a peut-être sauté une phrase.")
    if not loud:
        print("Contrôle phrase oubliée : OK")


if __name__ == "__main__":
    main()
