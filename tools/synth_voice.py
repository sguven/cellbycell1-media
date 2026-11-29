"""Voice-over synthesis for Reels (runs in GitHub Actions, see .github/workflows/voiceover.yml).

Reads every reels/*/voiceover.json:
  {"voice": "af_heart", "speed": 1.0, "lang": "en-us", "alt_voices": ["am_michael"],
   "lines": [{"id": "01_hook", "text": "Who passed? ..."}]}
and writes reels/<dir>/vo/<id>.wav (24 kHz mono, silence trimmed) + vo/manifest.json (text hash + duration per line).
Lines whose text, voice and speed did not change are skipped. alt_voices go to vo/alt/<voice>/<id>.wav.

Engine: Kokoro-82M (Apache-2.0 open weights) through kokoro-onnx, CPU only. The model files are downloaded by the
workflow, not committed. Usage: python3 tools/synth_voice.py <model.onnx> <voices.bin> [reel_dir ...]
"""
import glob, hashlib, json, os, sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def trim(x, sr, thr=0.012, pad=0.04):
    """Cut leading/trailing silence, keep a short pad, add 5 ms fades."""
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0: return x
    a, b = max(0, idx[0] - int(pad * sr)), min(len(x), idx[-1] + int(pad * 2 * sr))
    y = x[a:b].astype(np.float32).copy()
    n = int(0.005 * sr)
    y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n)
    return y


def key(text, voice, speed, lang):
    return hashlib.sha1(f"{voice}|{speed}|{lang}|{text}".encode()).hexdigest()[:16]


def run(kokoro, reel):
    cfg = json.load(open(os.path.join(reel, "voiceover.json")))
    lang, speed = cfg.get("lang", "en-us"), float(cfg.get("speed", 1.0))
    for vi, voice in enumerate([cfg["voice"]] + list(cfg.get("alt_voices", []))):
        out = os.path.join(reel, "vo") if vi == 0 else os.path.join(reel, "vo", "alt", voice)
        os.makedirs(out, exist_ok=True)
        mpath = os.path.join(out, "manifest.json")
        man = json.load(open(mpath)) if os.path.exists(mpath) else {}
        lines = man.get("lines", {})
        new = {}
        for ln in cfg["lines"]:
            k = key(ln["text"], voice, speed, lang)
            wav = os.path.join(out, ln["id"] + ".wav")
            if lines.get(ln["id"], {}).get("sha") == k and os.path.exists(wav):
                new[ln["id"]] = lines[ln["id"]]; continue
            samples, sr = kokoro.create(ln["text"], voice=voice, speed=speed, lang=lang)
            y = trim(np.asarray(samples, dtype=np.float32), sr)
            sf.write(wav, y, sr, subtype="PCM_16")
            new[ln["id"]] = {"text": ln["text"], "sha": k, "dur": round(len(y) / sr, 3)}
            print(f"{os.path.basename(reel)} {voice} {ln['id']}: {new[ln['id']]['dur']} s", flush=True)
        for f in glob.glob(os.path.join(out, "*.wav")):          # drop lines that no longer exist
            if os.path.basename(f)[:-4] not in new: os.remove(f)
        json.dump({"engine": "kokoro-onnx / Kokoro-82M v1.0", "voice": voice, "speed": speed, "lang": lang, "lines": new},
                  open(mpath, "w"), indent=1)


if __name__ == "__main__":
    k = Kokoro(sys.argv[1], sys.argv[2])
    reels = sys.argv[3:] or sorted(os.path.dirname(p) for p in glob.glob(os.path.join(ROOT, "reels", "*", "voiceover.json")))
    for r in reels: run(k, r)
