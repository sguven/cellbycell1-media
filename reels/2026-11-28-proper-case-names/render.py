"""Reel: Fix ALL CAPS names in one go (cleaning, cold_open hook).

Excel (Microsoft Support "PROPER function"): PROPER(text) capitalizes the first letter and any letter that follows a
non-letter character; all other letters become lowercase. UPPER(text) / LOWER(text) convert all letters.
Google Sheets (Docs Editors Help 3094133): PROPER(text_to_capitalize), first letter of each word uppercase, the rest
lowercase; its own note: PROPER("mcLeod") returns "Mcleod" (letters not at the start of a word go lowercase).
Keep the result: paste as values. Sheets Ctrl+Shift+V (Cmd+Shift+V on Mac); Excel for Windows Ctrl+Alt+V, then V, Enter
(verified for the 2026-11-20 paste-values Reel).
Every value on screen is computed below with proper() = the Microsoft rule.

python3 render.py stills   -> preview frames in ./stills
python3 render.py          -> proper-case-names.mp4 + cover.jpg
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
from engine import *
from hooks import *
from PIL import Image, ImageDraw
import music_upbeat, music_styles

SLUG = "proper-case-names"
DATE = "2026-11-28"
GREEN_T, RED_T, AMBER_T = (214, 242, 228), (253, 222, 223), (255, 240, 206)
DKGREEN, DKRED = (16, 120, 74), (190, 50, 56)


def proper(s):
    """Excel PROPER: uppercase a letter at the start or after a non-letter, lowercase every other letter."""
    out, prev = [], False
    for ch in s:
        out.append((ch.upper() if not prev else ch.lower()) if ch.isalpha() else ch)
        prev = ch.isalpha()
    return "".join(out)


NAMES = ["MARIA LOPEZ", "DAVID CHEN", "SARA KHAN", "TOM BAKER", "NINA PATEL"]
FIXED = [proper(n) for n in NAMES]
assert FIXED == ["Maria Lopez", "David Chen", "Sara Khan", "Tom Baker", "Nina Patel"]

# ---------- 1. hook: cold_open ----------
D_HOOK = 2.4
T_STEP = 0.16
T_DONE = 0.10 + len(NAMES) * T_STEP

def sc_hook(t, D):
    base = screen_bg()
    data = [["Name", "Clean"]] + [[n, ""] for n in NAMES]
    fills, cols = {}, {}
    for i in range(len(NAMES)):
        t0 = 0.10 + i * T_STEP                 # the fix is already running at frame 3
        if t >= t0:
            data[i + 1][1] = FIXED[i]; fills[(i + 1, 1)] = GREEN_T; cols[(i + 1, 1)] = DKGREEN
        fills[(i + 1, 0)] = RED_T
    s = big_sheet(data, [10, 10], y=400, row_h=138)
    s.draw(base, font_size=50, fills=fills, text_cols=cols)
    k = min(len(NAMES), int(max(0, t - 0.10) / T_STEP) + 1)
    if t >= 0.10:
        b0, b1 = s.cell_box(1, 1), s.cell_box(k, 1)
        s.outline(base, [b0[0], b0[1], b1[2], b1[3]], GREEN, width=8)
    sticker(base, ["ALL CAPS names?", "Fixed in 1 second"], 1440, t, 0.35, size=66)
    fr = camera(base, t, 0.0, 1.1, 1.10, 1.0, focus=(0.5, 0.42))
    return shake_bg(fr, t, T_DONE, 0.25, 12)

# ---------- 2. the formula (after the result) ----------
FX = "=PROPER(A2)"
def sc_fix(t, D):
    base = background()
    label_card(base, t, 0.0, "THE FIX", GREEN, "One formula: PROPER", y=290)
    rows = NAMES[:3]
    data = [["Name", "Clean"]] + [[n, ""] for n in rows]
    fills, cols = {}, {}
    for i in range(len(rows)):
        if t >= 1.35 + i * 0.15:
            data[i + 1][1] = FIXED[i]; fills[(i + 1, 1)] = GREEN_T; cols[(i + 1, 1)] = DKGREEN
    s = Sheet(0, 620 + int(24 * (1 - ease(seg(t, 0, 0.4)))), [400, 400], data, row_h=110)
    s.x = (W - s.width()) // 2
    s.draw(base, font_size=46, fills=fills, text_cols=cols)
    s.outline(base, s.cell_box(1, 0), AMBER, width=6)
    if t >= 1.35: s.outline(base, s.col_box(1), GREEN, width=7)
    formula_bar(base, 170, 1270, W - 340, FX, t=t, t0=0.35, cps=14,
                colors=[("A2", (200, 130, 0))], size=70)
    return shake(base, t, 1.35, 0.2, 10)

# ---------- 3. the family ----------
SRC = "maria LOPEZ"
FAM = [("=UPPER", BLUE, SRC.upper()), ("=LOWER", (200, 120, 0), SRC.lower()), ("=PROPER", GREEN, proper(SRC))]
assert [v for *_, v in FAM] == ["MARIA LOPEZ", "maria lopez", "Maria Lopez"]
def sc_family(t, D):
    base = background()
    label_card(base, t, 0.0, "PICK A CASE", AMBER, "3 formulas, 1 name", y=290)
    arg_rows(base, t, 0.3, FAM, y0=800, step=170, gap=0.32, size=50, tok_size=44)
    return base

# ---------- 4. watch out ----------
MC = "MCLEOD"
MC_P = proper(MC)
assert MC_P == "Mcleod"
def sc_watch(t, D):
    base = background()
    label_card(base, t, 0.0, "WATCH OUT", RED, "Mc names need a touch", y=290)
    value_row(base, t, 0.3, 840, f"{MC} → {MC_P}", ok=False, label="PROPER", hot=MC_P, size=58)
    value_row(base, t, 1.0, 1150, "Fix by hand: McLeod", ok=True, label="ONE CELL", size=58)
    return shake(base, t, 0.55, 0.2, 10)

# ---------- 5. keep it: paste values ----------
T_KEY = 0.35 + 2 * 0.22
def sc_keep(t, D):
    base = background()
    label_card(base, t, 0.0, "KEEP IT", AMBER, "Paste as values", y=290)
    d = ImageDraw.Draw(base)
    a1 = ease(seg(t, 0.2, 0.45))
    if a1 > 0: pill(d, W / 2, 760, "SHEETS", BLUE, size=34, a=a1)
    keycaps(base, t, 0.35, ["Ctrl", "+", "Shift", "+", "V"], 880, size=48)
    a2 = ease(seg(t, 1.1, 1.35))
    if a2 > 0: pill(d, W / 2, 1080, "EXCEL", GREEN, size=34, a=a2)
    keycaps(base, t, 1.2, ["Ctrl", "+", "Alt", "+", "V", "then", "V"], 1200, size=44, gap=0.18)
    return shake(base, t, T_KEY, 0.2, 10)

# ---------- 6. works in ----------
def sc_both(t, D):
    base = background()
    label_card(base, t, 0.0, "WORKS IN", AMBER, "Excel & Google Sheets", y=300)
    info_rows(base, t, 0.25, [("Same PROPER formula", True),
                              ("Mac Sheets: Cmd+Shift+V", None)], y0=780, step=160, size=46)
    a = ease(seg(t, 0.8, 1.1))
    if a > 0:
        s = Sheet(0, 1080, [330, 330], [["Name", "Clean"]] + [[n, f] for n, f in zip(NAMES[2:], FIXED[2:])], row_h=72)
        s.x = (W - s.width()) // 2
        s.draw(base, font_size=34, a=a, fills={(i + 1, 1): GREEN_T for i in range(3)},
               text_cols={(i + 1, 1): DKGREEN for i in range(3)})
    return base

QUESTION = "Formula or retype by hand?"
def sc_outro(t, D):
    return loop_back(outro(t, question=QUESTION), sc_hook(0.0, D_HOOK), t, D, dur=0.35)

SCENES = [
    ("01_hook", sc_hook, D_HOOK),
    ("02_fix", sc_fix, 2.6),
    ("03_family", sc_family, 2.4),
    ("04_watch", sc_watch, 2.2),
    ("05_keep", sc_keep, 2.4),
    ("06_both", sc_both, 2.0),
    ("07_outro", sc_outro, 3.0),
]

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        out = os.path.join(HERE, "stills"); os.makedirs(out, exist_ok=True)
        stills(SCENES, out, fracs=(0.0, 0.5, 0.95))
        print(sum(D for *_, D in SCENES))
        sys.exit()
    starts, total = scene_starts(SCENES)
    wav = os.path.join(HERE, "music.wav")
    style, seed = music_styles.pick_style(f"{DATE}-{SLUG}")
    lufs = music_upbeat.make_track(total, cuts=starts[1:], out_wav=wav, style=style, seed=seed,
                                   impacts=[0.0, T_DONE, starts[1] + 1.35, starts[3] + 0.55])
    print("music", style, seed, "LUFS", round(lufs, 2), "duration", total)
    render_all(SCENES, os.path.join(HERE, "work"), os.path.join(HERE, f"{SLUG}.mp4"), wav)
    sc_hook(2.0, D_HOOK).convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)
