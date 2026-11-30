"""Worked example of a Reel with a spoken voiceover (lib/voice.py): the 2026-11-28 proper-case-names Reel, re-rendered
with the same pictures and music plus a natural voice explaining each step. The published mp4 is not touched.

LEGACY (English, Kokoro voices af_heart / am_michael, needs `pip install kokoro-onnx`). Turkish Reels: see
reels/2026-11-30-color-scale-heatmap/render.py.

python3 tools/voice_demo.py [voice] [out.mp4]   -> samples/proper-case-names-voice.mp4 (default voice: af_heart)

To voice a new Reel, copy the VO dict and the four voice lines of main() into the day's render.py.
Rules for the lines are in STYLE.md ("Voiceover").
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "lib"))
import voice, music_upbeat, music_styles
from engine import scene_starts, render_all

REEL = os.path.join(ROOT, "reels", "2026-11-28-proper-case-names")
spec = importlib.util.spec_from_file_location("reel", os.path.join(REEL, "render.py"))
reel = importlib.util.module_from_spec(spec); sys.modules["reel"] = reel; spec.loader.exec_module(reel)

# scene name -> what the voice says (spoken form: "equals PROPER", not "=PROPER(A2)")
VO = {
    "01_hook":   "All caps names? Fixed in one second.",
    "02_fix":    "Type equals PROPER, and point it at the name.",
    "03_family": "Want all caps or lowercase? Use UPPER or LOWER.",
    "04_watch":  "Careful: McLeod comes out wrong. Fix that one by hand.",
    "05_keep":   "Then paste as values to keep it.",
    "06_both":   "Works in Excel and Google Sheets.",
    "07_outro":  "Formula, or retype by hand? Tell me in the comments.",
}

def main(vname="af_heart", out=None):
    out = out or os.path.join(ROOT, "samples", "proper-case-names-voice.mp4")
    work = os.path.join(HERE, "work"); os.makedirs(work, exist_ok=True); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    kw = {"voice": vname} if vname else {}
    scenes = voice.fit_scenes(reel.SCENES, VO, **kw)              # 1. stretch scenes to the spoken lines
    starts, total = scene_starts(scenes)
    music, final = os.path.join(work, "music.wav"), os.path.join(work, "audio.wav")
    style, seed = music_styles.pick_style(f"{reel.DATE}-{reel.SLUG}")
    music_upbeat.make_track(total, cuts=starts[1:], out_wav=music, style=style, seed=seed,
                            impacts=[0.0, reel.T_DONE, starts[1] + 1.35, starts[3] + 0.55])
    vt = voice.track(scenes, VO, **kw)                            # 2. the voice, line by line at the scene starts
    lufs, peak = voice.mix(music, vt, final)                      # 3. music ducks under the voice
    for (name, _, D), (a, b) in zip(scenes, vt[1]): print(f"{name}: scene {D:.1f} s, voice {a:.2f}-{b:.2f}")
    print(f"total {total:.1f} s, {lufs:.1f} LUFS, peak {peak:.1f} dB, voice {vname or voice.VOICE}")
    render_all(scenes, work, out, final)                          # 4. same render as always

if __name__ == "__main__":
    main(*sys.argv[1:3])
