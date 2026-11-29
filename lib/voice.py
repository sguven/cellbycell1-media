"""Spoken voiceover for Reels: natural neural voice, generated offline, mixed over the music.

Engine: Kokoro-82M (Apache-2.0 open model) through the `kokoro-onnx` package. Runs on CPU in a few seconds per Reel,
needs no account or API key, and the same text always gives the same audio (so a Reel can be re-rendered).
Setup (once per machine/session):  pip install kokoro-onnx pyloudnorm
The model files (~350 MB) are downloaded on first use into ~/.cache/kokoro (never commit them).

Usage in a Reel's render.py (see tools/voice_demo.py for a full example):

    import voice
    VO = {"01_hook": "All caps names? Fix them in one second.", "02_fix": "...", ...}   # scene name -> spoken line
    SCENES = voice.fit_scenes(SCENES, VO)             # stretch a scene when its line needs more time
    starts, total = scene_starts(SCENES)
    ...make the music track as usual -> music.wav
    voice.mix(music_wav, voice.track(SCENES, VO), out_wav)    # ducks the music under the voice
    render_all(SCENES, work, mp4, out_wav)

Write lines the way they are SPOKEN ("equals PROPER", "Control Shift V"), not the way they are typed.
python3 lib/voice.py "Some text" out.wav [voice]   -> quick audition of a line
"""
import os, sys, hashlib, wave, urllib.request
import numpy as np

SR = 44100                       # same as lib/music_clean.py
VOICE = "af_heart"               # default: warm American English female. Male alternative: "am_michael"
SPEED = 1.08                     # slightly brisk, Reel pacing; keep within 1.0-1.15 or it stops sounding natural
LEAD = 0.12                      # silence before a line inside its scene (the hook starts at 0.0)
TAIL = 0.22                      # breathing room after a line before the next scene
CACHE = os.path.expanduser("~/.cache/kokoro")
BASE_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = ("kokoro-v1.0.onnx", "voices-v1.0.bin")
_K = None


def _model():
    global _K
    if _K is None:
        from kokoro_onnx import Kokoro
        os.makedirs(CACHE, exist_ok=True)
        for f in FILES:
            p = os.path.join(CACHE, f)
            if not os.path.exists(p):
                print("downloading", f, flush=True)
                urllib.request.urlretrieve(BASE_URL + f, p + ".part"); os.replace(p + ".part", p)
        _K = Kokoro(*(os.path.join(CACHE, f) for f in FILES))
    return _K


def _resample(x, sr):
    if sr == SR: return x
    from scipy.signal import resample_poly
    from math import gcd
    g = gcd(SR, sr)
    return resample_poly(x, SR // g, sr // g)


def _trim(x, thr=0.004, pad=0.02):
    """Cut leading/trailing silence so timing is exact."""
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0: return x
    p = int(pad * SR)
    return x[max(0, idx[0] - p): idx[-1] + p]


VOICES = {"F": "af_heart", "M": "am_michael"}          # female / male narrator
PATTERN = "FMFFMM"                                      # owner's request 2026-11-29: mixed, single days and pairs
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "content", "voice_state.json")


def pick_voice(slug, state_path=STATE):
    """Narrator for this Reel, remembered in content/voice_state.json (commit it with the Reel). Idempotent per slug.
    Follows PATTERN (female, male, female, female, male, male, repeat) so both voices get single days and two-day runs.
    Pass the result to fit_scenes / track as voice=..., and log it in content/posted.csv (column `voice`)."""
    import json
    state = {"log": []}
    if os.path.exists(state_path):
        with open(state_path) as f: state = json.load(f)
    for e in state["log"]:
        if e["slug"] == slug: return e["voice"]
    v = VOICES[PATTERN[len(state["log"]) % len(PATTERN)]]
    state["log"].append({"slug": slug, "voice": v})
    with open(state_path, "w") as f: json.dump(state, f, indent=1)
    return v


LENGTH_PATTERN = "LSLSS"                                # owner's request 2026-11-29: mixed short and long Reels
LENGTHS = {"L": "long", "S": "short"}                   # long = 35-60 s, short = 15-20 s (STYLE.md "Length mix")
MAX_TOTAL = {"long": 60.0, "short": 22.0}               # pass to fit_scenes(max_total=...)
MIN_TOTAL = {"long": 35.0, "short": 15.0}
LENGTH_STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "content", "length_state.json")


def pick_length(slug, state_path=LENGTH_STATE):
    """"short" or "long" for this Reel, remembered in content/length_state.json (commit it with the Reel). Idempotent
    per slug. LENGTH_PATTERN has 5 steps and the voice PATTERN 6, so every length meets every voice over time.
    Log the result in content/posted.csv (column `length`)."""
    import json
    state = {"log": []}
    if os.path.exists(state_path):
        with open(state_path) as f: state = json.load(f)
    for e in state["log"]:
        if e["slug"] == slug: return e["length"]
    v = LENGTHS[LENGTH_PATTERN[len(state["log"]) % len(LENGTH_PATTERN)]]
    state["log"].append({"slug": slug, "length": v})
    with open(state_path, "w") as f: json.dump(state, f, indent=1)
    return v


def say(text, voice=None, speed=None):
    """One spoken line -> mono float array at SR (cached on disk by text/voice/speed)."""
    voice, speed = voice or VOICE, speed or SPEED
    key = hashlib.sha1(f"{voice}|{speed}|{text}".encode()).hexdigest()[:16]
    p = os.path.join(CACHE, "lines", key + ".npy")
    if os.path.exists(p): return np.load(p)
    x, sr = _model().create(text, voice=voice, speed=speed, lang="en-us")
    x = _trim(_resample(np.asarray(x, dtype=np.float64), sr))
    n = int(0.01 * SR)                                   # 10 ms fades, no clicks
    x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    os.makedirs(os.path.dirname(p), exist_ok=True); np.save(p, x)
    return x


def duration(text, **kw): return len(say(text, **kw)) / SR


def _lead(i): return 0.0 if i == 0 else LEAD            # the very first line starts on frame 0 (hook)


def fit_scenes(scenes, vo, max_total=60.0, **kw):
    """Return scenes with D stretched (to the next 0.1 s) where the spoken line is longer than the scene.
    Raises if the Reel would pass max_total (STYLE.md: max 60 s): shorten the lines instead."""
    unknown = set(vo) - {n for n, *_ in scenes}
    if unknown: raise ValueError(f"voiceover for unknown scenes: {sorted(unknown)}")
    out = []
    for i, (name, fn, D) in enumerate(scenes):
        if vo.get(name):
            need = _lead(i) + duration(vo[name], **kw) + TAIL
            D = max(D, np.ceil(need * 10 - 1e-6) / 10)
        out.append((name, fn, float(D)))
    total = sum(D for *_, D in out)
    if total > max_total: raise ValueError(f"Reel is {total:.1f} s with voiceover (max {max_total}); shorten the lines")
    return out


def track(scenes, vo, **kw):
    """Voice-only mono track for the whole Reel + the (start, end) of every line. Call after fit_scenes."""
    total = sum(D for *_, D in scenes)
    out = np.zeros(int(total * SR) + SR)
    spans, t = [], 0.0
    for i, (name, _, D) in enumerate(scenes):
        if vo.get(name):
            x = say(vo[name], **kw)
            t0 = t + _lead(i)
            if t0 + len(x) / SR > t + D + 1e-6:
                raise ValueError(f"{name}: line is {len(x) / SR:.2f} s, scene is {D:.2f} s; run fit_scenes first")
            a = int(t0 * SR); out[a:a + len(x)] += x
            spans.append((t0, t0 + len(x) / SR))
        t += D
    return out, spans


def _duck_env(n, spans, depth_db, attack=0.08, release=0.30):
    """Gain curve for the music: 1.0 normally, down by depth_db while someone is speaking."""
    target = np.ones(n)
    for a, b in spans:
        target[max(0, int((a - attack) * SR)): int((b + 0.05) * SR)] = 0.0
    k = int(release * SR)                                 # smooth both edges
    sm = np.convolve(target, np.hanning(k) / np.hanning(k).sum(), mode="same")
    lo = 10 ** (depth_db / 20)
    return lo + (1 - lo) * sm


def mix(music_wav, voice_track, out_wav, duck_db=-11.0, voice_lufs=-16.0, lufs=-15.0, ceil_db=-2.5):
    """Music (stereo WAV from make_track) + voice -> out_wav. The music drops by duck_db under every line and comes
    back between lines; the result is ~lufs integrated with sample peaks <= ceil_db (AAC adds ~1 dB of true peak). Returns (LUFS, peak dB)."""
    import pyloudnorm as pyln
    v, spans = voice_track
    with wave.open(music_wav) as w:
        assert w.getframerate() == SR and w.getsampwidth() == 2
        ch = w.getnchannels()
        m = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    m = m.reshape(-1, ch)
    if ch == 1: m = np.repeat(m, 2, axis=1)
    n = len(m)
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    meter = pyln.Meter(SR)
    spoken = np.concatenate([v[int(a * SR):int(b * SR)] for a, b in spans])    # loudness of speech only, gaps excluded
    v = v * 10 ** ((voice_lufs - meter.integrated_loudness(spoken)) / 20)
    out = m * _duck_env(n, spans, duck_db)[:, None] + v[:, None]
    out = out * 10 ** ((lufs - meter.integrated_loudness(out)) / 20)
    peak = np.abs(out).max(); ceil = 10 ** (ceil_db / 20)
    if peak > ceil:                                        # soft-knee so speech peaks never clip
        thr = ceil * 0.7
        big = np.abs(out) > thr
        out[big] = np.sign(out[big]) * (thr + (ceil - thr) * np.tanh((np.abs(out[big]) - thr) / (ceil - thr)))
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    return float(meter.integrated_loudness(out)), float(20 * np.log10(np.abs(out).max()))


if __name__ == "__main__":
    text, path = sys.argv[1], sys.argv[2]
    x = say(text, voice=sys.argv[3] if len(sys.argv) > 3 else None)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x * 0.9, -1, 1) * 32767).astype(np.int16).tobytes())
    print(f"{len(x) / SR:.2f} s -> {path}")
