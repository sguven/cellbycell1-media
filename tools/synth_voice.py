"""Synthesize the spoken lines of every reels/*/voiceover.json (and samples/*/voiceover.json) that has no audio yet.
Run by .github/workflows/voiceover.yml (GitHub runners can reach the voice service, cloud sessions usually cannot);
also works locally:  pip install edge-tts numpy && python3 tools/synth_voice.py [folder ...]
"""
import os, sys, glob
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "lib"))
import voice

dirs = sys.argv[1:] or sorted(os.path.dirname(p) for pat in ("reels/*/voiceover.json", "samples/*/voiceover.json")
                              for p in glob.glob(os.path.join(ROOT, pat)))
failed = 0
for d in dirs:
    missing = voice.build(d)
    print(f"{os.path.relpath(d, ROOT)}: {'ok' if not missing else f'{len(missing)} line(s) FAILED'}")
    failed += len(missing)
sys.exit(1 if failed else 0)
