"""Reel: IF with AND / OR in plain English (formula, chat_open hook, with voice-over).

Excel (Microsoft Support "Using IF with AND, OR, and NOT functions in Excel"; "AND function"): IF(logical_test,
value_if_true, value_if_false); AND returns TRUE only if all its arguments are TRUE, OR returns TRUE if any is TRUE.
Google Sheets (Docs Editors Help 3093364 IF, 3093301 AND, 3093306 OR): same syntax and behavior.
Every result on screen is computed below from the table with the same logic.

Voice-over: one short spoken line per scene (VO), synthesized by lib/voice.py; scene lengths follow the speech.

python3 render.py stills   -> preview frames in ./stills
python3 render.py          -> if-and-or.mp4 + cover.jpg
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
from engine import *
from hooks import *
from PIL import Image, ImageDraw
import music_upbeat, music_styles

SLUG = "if-and-or"
DATE = "2026-11-29"
GREEN_T, RED_T, AMBER_T = (214, 242, 228), (253, 222, 223), (255, 240, 206)
DKGREEN, DKRED, DKAMBER = (16, 120, 74), (190, 50, 56), (200, 130, 0)

MIN_SCORE = 70
ROWS = [("Ava", 82, "Yes"), ("Ben", 91, "No"), ("Cara", 75, "Yes"), ("Dev", 58, "No")]
def verdict(ok): return "Pass" if ok else "Fail"
RES_AND = [verdict(sc >= MIN_SCORE and came == "Yes") for _, sc, came in ROWS]   # =IF(AND(B2>=70,C2="Yes"),"Pass","Fail")
RES_OR = [verdict(sc >= MIN_SCORE or came == "Yes") for _, sc, came in ROWS]     # =IF(OR(B2>=70,C2="Yes"),"Pass","Fail")
assert RES_AND == ["Pass", "Fail", "Pass", "Fail"], RES_AND
assert RES_OR == ["Pass", "Pass", "Pass", "Fail"], RES_OR
FLIP = [i for i in range(len(ROWS)) if RES_AND[i] != RES_OR[i]]                  # rows that change with OR
assert FLIP == [1]

def table(res):
    return [["Name", "Score", "Came?", "Result"]] + [[n, str(sc), came, r] for (n, sc, came), r in zip(ROWS, res)]

def res_style(res, shown):
    fills, cols = {}, {}
    for i, r in enumerate(res):
        if shown[i]:
            fills[(i + 1, 3)] = GREEN_T if r == "Pass" else RED_T
            cols[(i + 1, 3)] = DKGREEN if r == "Pass" else DKRED
    return fills, cols

# ---------- 1. hook: chat_open ----------
D_HOOK = 2.4
T_ANS = 1.15
def sc_hook(t, D):
    base = screen_bg()
    yb = chat_bubble(base, "Who passed? I need it in 5 minutes.", 290, t, -0.3, who="Manager")
    typing_dots(base, yb + 30, t, 0.0, 0.75)
    chat_bubble(base, "Give me 5 seconds.", yb + 30, t, 0.75, side="right")
    shown = [t >= T_ANS + i * 0.14 for i in range(len(ROWS))]
    data = table([r if s else "" for r, s in zip(RES_AND, shown)])
    fills, cols = res_style(RES_AND, shown)
    p = ease(seg(t, 0.0, 0.5))
    s = big_sheet(data, [9, 8, 8, 9], y=830 + int((1 - p) * 90), row_h=128)
    s.draw(base, font_size=46, fills=fills, text_cols=cols)
    if t >= T_ANS: s.outline(base, s.col_box(3), AMBER, width=8)
    fr = camera(base, t, 0.0, 1.2, 1.08, 1.0, focus=(0.5, 0.35))
    return shake_bg(fr, t, T_ANS, 0.25, 12)

# ---------- 2. the rule in plain English ----------
C1, C2 = f"B2>={MIN_SCORE}", 'C2="Yes"'
def sc_rule(t, D):
    base = background()
    label_card(base, t, 0.0, "THE RULE", AMBER, "Pass needs 2 things", y=290)
    arg_rows(base, t, 0.55, [(C1, BLUE, f"Score {MIN_SCORE} or more"), (C2, DKAMBER, "They showed up")],
             y0=760, step=250, gap=1.1, size=46, tok_size=44)
    a = back(seg(t, 1.35, 1.65))
    if a > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pill(ImageDraw.Draw(lay), W / 2, 885, "AND", GREEN, size=max(10, int(46 * min(a, 1.1))), a=clamp(a))
        base.alpha_composite(lay)
    a2 = ease(seg(t, 2.3, 2.6))
    if a2 > 0:
        s = Sheet(0, 1210, [200, 180, 200], [r[:3] for r in table(RES_AND)[:3]], row_h=84)
        s.x = (W - s.width()) // 2
        s.draw(base, font_size=38, a=a2, fills={(1, 1): (222, 236, 255), (1, 2): AMBER_T, (2, 1): (222, 236, 255), (2, 2): AMBER_T})
    return base

# ---------- 3. the fix: IF + AND (formula after the result) ----------
FX1, FX2 = f"=IF(AND({C1},{C2}),", '"Pass","Fail")'
FX_OR1 = FX1.replace("AND", "OR")

def formula_box(base, y, lines, t, t0, cps=22, colors=(), size=50, a=1.0):
    """Two-line formula bar for long formulas: white box with an fx tag, mono text typing on from t0."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = F("Mono", size); lh = int(size * 1.5); h = lh * len(lines) + 56
    x0, x1 = 60, W - 60
    d.rounded_rectangle([x0, y, x1, y + h], 28, fill=rgba(WHITE, a))
    d.rounded_rectangle([x0 + 18, y + 18, x0 + 104, y + h - 18], 18, fill=rgba(NAVY, a))
    d.text((x0 + 61, y + h / 2), "fx", font=F("Bold", 40), fill=rgba(AMBER, a), anchor="mm")
    n = int(max(0, t - t0) * cps); cw = f.getlength("M")
    for li, ln in enumerate(lines):
        vis = ln[:max(0, n)]; n -= len(ln)
        cy = y + 28 + li * lh + lh / 2
        cols = [(30, 40, 60)] * len(ln)
        for sub, col in colors:
            k = ln.find(sub)
            if k >= 0: cols[k:k + len(sub)] = [col] * len(sub)
        for i, ch in enumerate(vis):
            d.text((x0 + 132 + i * cw, cy), ch, font=f, fill=rgba(cols[i], a), anchor="lm")
    base.alpha_composite(lay)
    return h

FIX_COLORS = [("AND", GREEN), (C1, (40, 110, 220)), (C2, DKAMBER)]
T_FIX_RES = 0.35
def sc_fix(t, D):
    base = background()
    label_card(base, t, 0.0, "THE FIX", GREEN, "IF + AND", y=290)
    shown = [t >= T_FIX_RES + i * 0.15 for i in range(len(ROWS))]
    fills, cols = res_style(RES_AND, shown)
    s = Sheet(0, 560 + int(24 * (1 - ease(seg(t, 0, 0.4)))), [200, 190, 210, 230],
              table([r if sh else "" for r, sh in zip(RES_AND, shown)]), row_h=104)
    s.x = (W - s.width()) // 2
    s.draw(base, font_size=44, fills=fills, text_cols=cols)
    if t >= T_FIX_RES: s.outline(base, s.col_box(3), GREEN, width=7)
    formula_box(base, 1210, [FX1, FX2], t, 1.0, cps=22, colors=FIX_COLORS)
    return shake(base, t, T_FIX_RES + 3 * 0.15, 0.2, 10)

# ---------- 4. OR: any one is enough ----------
T_SWAP = 1.5
def sc_or(t, D):
    base = background()
    label_card(base, t, 0.0, "JUST ONE?", AMBER, "Swap AND for OR", y=290)
    sw = t >= T_SWAP
    res = RES_OR if sw else RES_AND
    fills, cols = res_style(res, [True] * len(ROWS))
    s = Sheet(0, 560, [200, 190, 210, 230], table(res), row_h=104)
    s.x = (W - s.width()) // 2
    s.draw(base, font_size=44, fills=fills, text_cols=cols)
    if sw:
        for i in FLIP: s.outline(base, s.cell_box(i + 1, 3), AMBER, width=8)
    formula_box(base, 1210, [FX_OR1 if sw else FX1, FX2], t, -9, colors=[("OR", RED), ("AND", GREEN)] + FIX_COLORS[1:])
    return punch(shake(base, t, T_SWAP, 0.25, 12), t, T_SWAP, 0.04, 0.4)

# ---------- 5. works in ----------
def sc_both(t, D):
    base = background()
    label_card(base, t, 0.0, "WORKS IN", AMBER, "Excel & Google Sheets", y=300)
    info_rows(base, t, 0.3, [("Same formula in both", True), ("AND = all are true", None), ("OR = at least one", None)],
              y0=780, step=160, gap=0.55, size=46)
    return base

QUESTION = "AND or OR?"
def sc_outro(t, D):
    return loop_back(outro(t, question=QUESTION), sc_hook(0.0, D_HOOK), t, D, dur=0.35)

SCENES = [
    ("01_hook", sc_hook, D_HOOK),
    ("02_rule", sc_rule, 2.8),
    ("03_fix", sc_fix, 3.0),
    ("04_or", sc_or, 2.8),
    ("05_both", sc_both, 2.4),
    ("06_outro", sc_outro, 3.0),
]

# One spoken line per scene, written for the ear (no formula read aloud). Durations above are minimums:
# voice.fit_scenes stretches a scene when its line needs longer (STYLE.md "Voiceover").
VO = {
    "01_hook": "Who passed? Don't check it row by row.",
    "02_rule": "Two conditions: seventy or higher, and they showed up.",
    "03_fix": "Wrap both in AND, put that inside IF, and fill down.",
    "04_or": "Need just one of them to be true? Swap AND for OR.",
    "05_both": "Same formula in Excel and Google Sheets.",
    "06_outro": "AND, or OR: which do you use more? Tell me in the comments.",
}

if __name__ == "__main__":
    import voice
    scenes = voice.fit_scenes(SCENES, VO)
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        out = os.path.join(HERE, "stills"); os.makedirs(out, exist_ok=True)
        stills(scenes, out, fracs=(0.0, 0.5, 0.95))
        print([(n, round(D, 2)) for n, _, D in scenes], sum(D for *_, D in scenes))
        sys.exit()
    starts, total = scene_starts(scenes)
    music = os.path.join(HERE, "music.wav"); mix = os.path.join(HERE, "work", "audio.wav")
    os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
    style, seed = music_styles.pick_style(f"{DATE}-{SLUG}")
    lufs = music_upbeat.make_track(total, cuts=starts[1:], out_wav=music, style=style, seed=seed,
                                   impacts=[0.0, T_ANS, starts[2] + T_FIX_RES, starts[3] + T_SWAP])
    print("music", style, seed, "LUFS", round(lufs, 2), "duration", total)
    voice.mix(music, voice.track(scenes, VO), mix)
    render_all(scenes, os.path.join(HERE, "work"), os.path.join(HERE, f"{SLUG}.mp4"), mix)
    sc_hook(2.0, D_HOOK).convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)
