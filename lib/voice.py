"""Spoken voiceover for Reels: natural neural voice mixed over the music. TURKISH since 2026-11-30 (owner's request).

Engine: Microsoft Edge neural voices through the free `edge-tts` package (no account or API key):
tr-TR-EmelNeural (female) and tr-TR-AhmetNeural (male). Kokoro, used for the English Reels until 2026-11-29, has no
Turkish voice; it is kept only so that old Reels can be re-rendered (voices af_heart / am_michael).

The Edge voices are synthesized online. Cloud sessions usually cannot reach that host, so the lines are synthesized by
the GitHub workflow .github/workflows/voiceover.yml instead and committed as small mp3 files next to the Reel:

    reels/<date>-<slug>/voiceover.json      what to say (written by voice.request, commit + push it)
    reels/<date>-<slug>/vo/<key>.mp3        one file per line (committed back by the workflow about a minute later)

Usage in a Reel's render.py (full example: reels/2026-11-30-color-scale-heatmap/render.py):

    import voice
    VO = {"01_hook": "Tablo mu, ısı haritası mı?", "02_fix": "...", ...}      # scene name -> spoken Turkish line
    narrator = voice.pick_voice(f"{DATE}-{SLUG}")                             # female/male rotation
    length = voice.pick_length(f"{DATE}-{SLUG}")                              # short/long rotation
    voice.request(HERE, VO, narrator)       # writes voiceover.json, synthesizes directly when the network allows it;
                                            # otherwise raises VoiceNotReady with the exact git steps (push, wait, pull)
    SCENES = voice.fit_scenes(SCENES, VO, voice=narrator, max_total=voice.MAX_TOTAL[length])
    starts, total = scene_starts(SCENES)
    ...make the music track as usual -> music.wav
    voice.mix(music_wav, voice.track(SCENES, VO, voice=narrator), out_wav)    # ducks the music under the voice
    render_all(SCENES, work, mp4, out_wav)

Write lines the way they are SPOKEN ("eşittir EĞER", "Kontrol Shift V", "A iki"), not the way they are typed.
python3 lib/voice.py "Bir cümle" out.wav [voice]   -> quick audition of a line (needs network access to the voice service)
"""
import os, sys, json, glob, hashlib, wave, subprocess, tempfile, urllib.request
import numpy as np

SR = 44100                       # same as lib/music_clean.py
VOICE = "tr-TR-EmelNeural"       # default narrator (female). Male: "tr-TR-AhmetNeural"
RATE = "-4%"                     # Edge voices: calm, unhurried (owner 2026-11-30: "hızlı hızlı anlatmasın"); keep within -10%..+0%
SPEED = 1.08                     # Kokoro only (old English Reels)
VO_DIRS = []                     # folders with synthesized lines (<key>.mp3); voice.request adds the Reel's vo/ folder
LEAD = 0.30                      # silence before a line inside its scene (the hook starts at 0.0)
TAIL = 0.70                      # breathing room after a line before the next scene (calm pacing, 2026-11-30)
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


VOICES = {"F": "tr-TR-EmelNeural", "M": "tr-TR-AhmetNeural"}   # female / male narrator (Turkish)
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


LENGTH_PATTERN = "L"                                    # owner 2026-11-30: every Reel long (35-60 s), calm; was "LSLSS"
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


class VoiceNotReady(RuntimeError):
    """The spoken lines are not synthesized yet and the voice service cannot be reached from here."""


def is_edge(voice): return "Neural" in voice            # Edge voice names look like tr-TR-EmelNeural


def line_key(text, voice, rate=None):
    return hashlib.sha1(f"{voice}|{rate or RATE}|{text}".encode()).hexdigest()[:16]


def synth_file(text, voice, path, rate=None):
    """One line -> mp3 at `path` with the Edge voice (needs network; raises on failure)."""
    import asyncio, edge_tts
    tmp = path + ".part"
    try:
        asyncio.run(edge_tts.Communicate(text, voice, rate=rate or RATE).save(tmp))
        if os.path.getsize(tmp) < 2000: raise RuntimeError(f"voice service returned no audio for: {text!r}")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.remove(tmp)


def _find(key):
    for d in VO_DIRS + [os.path.join(CACHE, "edge")]:
        p = os.path.join(d, key + ".mp3")
        if os.path.exists(p): return p


def build(reel_dir, direct=True):
    """Synthesize every line of reel_dir/voiceover.json that has no mp3 yet into reel_dir/vo/. Returns the missing
    (scene, text) pairs: empty = all there. Used by voice.request and by tools/synth_voice.py (the GitHub workflow)."""
    with open(os.path.join(reel_dir, "voiceover.json"), encoding="utf-8") as f: spec = json.load(f)
    vo_dir = os.path.join(reel_dir, "vo"); os.makedirs(vo_dir, exist_ok=True)
    voices = spec["voice"] if isinstance(spec["voice"], list) else [spec["voice"]]
    missing, keep = [], set()
    for v in voices:
        for name, text in spec["lines"].items():
            key = line_key(text, v, spec.get("rate")); keep.add(key + ".mp3")
            p = os.path.join(vo_dir, key + ".mp3")
            if os.path.exists(p): continue
            if direct:
                try: synth_file(text, v, p, spec.get("rate")); continue
                except Exception as e: print(f"voice: could not synthesize {name} directly ({type(e).__name__})", flush=True); direct = False
            missing.append((name, text))
    if not missing:                                       # drop files of lines that were rewritten
        for f in os.listdir(vo_dir):
            if f.endswith(".mp3") and f not in keep: os.remove(os.path.join(vo_dir, f))
    return missing


def request(reel_dir, vo, voice=None, rate=None):
    """Make sure every line of `vo` is synthesized for this Reel. Writes reel_dir/voiceover.json, then tries the voice
    service directly; when it cannot be reached raises VoiceNotReady: commit + push voiceover.json, wait for the
    "Voice-over" GitHub workflow to commit reel_dir/vo/*.mp3 (about a minute), `git pull`, run again."""
    voice = voice or VOICE
    spec = {"voice": voice, "rate": rate or RATE, "lines": {k: v for k, v in vo.items() if v}}
    p = os.path.join(reel_dir, "voiceover.json")
    old = None
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f: old = json.load(f)
    if old != spec:
        with open(p, "w", encoding="utf-8") as f: json.dump(spec, f, ensure_ascii=False, indent=1); f.write("\n")
    vo_dir = os.path.join(reel_dir, "vo")
    if vo_dir not in VO_DIRS: VO_DIRS.insert(0, vo_dir)
    missing = build(reel_dir)
    if missing:
        rel = os.path.relpath(reel_dir, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
        raise VoiceNotReady(
            f"{len(missing)} spoken line(s) are not synthesized yet and the voice service is not reachable from here.\n"
            f"  git add {rel}/voiceover.json && git commit -m 'Voiceover lines' && git push\n"
            f"  wait until the 'Voice-over' GitHub workflow commits {rel}/vo/*.mp3 (check with `git pull` every 20 s, up to 5 min)\n"
            f"  then run this script again. Missing: {[n for n, _ in missing]}")


def _decode(path):
    """mp3 -> mono float array at SR (ffmpeg)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f64le", "-ac", "1", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float64).copy()


def _fade(x):
    n = int(0.01 * SR)                                   # 10 ms fades, no clicks
    x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x


_MEM = {}


def say(text, voice=None, speed=None, rate=None):
    """One spoken line -> mono float array at SR. Edge (Turkish) voices: read from the Reel's vo/ folder or synthesize
    online. Kokoro voices (old English Reels): generated offline as before."""
    voice = voice or VOICE
    if not is_edge(voice): return _say_kokoro(text, voice, speed)
    key = line_key(text, voice, rate)
    if key in _MEM: return _MEM[key]
    p = _find(key)
    if p is None:
        p = os.path.join(CACHE, "edge", key + ".mp3"); os.makedirs(os.path.dirname(p), exist_ok=True)
        try: synth_file(text, voice, p, rate)
        except Exception as e:
            raise VoiceNotReady(f"no audio for {text!r} ({voice}) and the voice service is not reachable "
                                f"({type(e).__name__}); call voice.request(reel_dir, VO, narrator) first") from e
    _MEM[key] = _fade(_trim(_decode(p)))
    return _MEM[key]


def _say_kokoro(text, voice, speed=None):
    speed = speed or SPEED
    key = hashlib.sha1(f"{voice}|{speed}|{text}".encode()).hexdigest()[:16]
    p = os.path.join(CACHE, "lines", key + ".npy")
    if os.path.exists(p): return np.load(p)
    x, sr = _model().create(text, voice=voice, speed=speed, lang="en-us")
    x = _fade(_trim(_resample(np.asarray(x, dtype=np.float64), sr)))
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
