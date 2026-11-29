"""Reel: IF with AND / OR in plain English (formula, chat_open hook, with voice-over).

Excel (Microsoft Support "Using IF with AND, OR, and NOT functions in Excel"; "AND function"): IF(logical_test,
value_if_true, value_if_false); AND returns TRUE only if all its arguments are TRUE, OR returns TRUE if any is TRUE.
Google Sheets (Docs Editors Help 3093364 IF, 3093301 AND, 3093306 OR): same syntax and behavior.
Every result on screen is computed below from the table with the same logic.

Long format (STYLE.md "Long format"): hook -> roadmap + open loop (the #1 mistake) -> 3 numbered steps -> twist (OR)
-> the promised mistake -> recap -> question. One spoken line per scene (VO, lib/voice.py); scene lengths follow the speech.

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


LY = 330                                   # label_card y on navy scenes (room for the progress bar above)

def progress(base, i, frac, n=10):
    """Segmented story bar under the top safe line: finished scenes filled, the current one filling up."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, x1, y, gap = 70, W - 70, 262, 10
    w = (x1 - x0 - gap * (n - 1)) / n
    for k in range(n):
        xa = x0 + k * (w + gap)
        d.rounded_rectangle([xa, y, xa + w, y + 8], 4, fill=rgba(WHITE, 0.22))
        f = 1.0 if k < i else clamp(frac) if k == i else 0.0
        if f > 0: d.rounded_rectangle([xa, y, xa + max(8, w * f), y + 8], 4, fill=rgba(AMBER, 1.0))
    base.alpha_composite(lay)
    return base

# ---------- 2. roadmap + open loop ----------
def sc_promise(t, D):
    base = background()
    label_card(base, t, 0.0, "ONE FORMULA", AMBER, "3 quick steps", y=LY)
    info_rows(base, t, 0.45, [("1  The rule", None), ("2  AND checks both", None), ("3  IF gives the answer", None)],
              y0=760, step=150, gap=0.3, size=48)
    a = back(seg(t, 1.7, 2.0))
    if a > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pill(ImageDraw.Draw(lay), W / 2, 1290, "+ THE #1 MISTAKE", RED, size=max(10, int(52 * min(a, 1.08))), a=clamp(a))
        base.alpha_composite(lay)
    return shake(base, t, 1.7, 0.2, 10)

# ---------- 3. step 1: the rule in plain English ----------
C1, C2 = f"B2>={MIN_SCORE}", 'C2="Yes"'
def sc_rule(t, D):
    base = background()
    label_card(base, t, 0.0, "STEP 1 OF 3", AMBER, "Pass needs 2 things", y=LY)
    arg_rows(base, t, 1.0, [(C1, BLUE, f"Score {MIN_SCORE} or more"), (C2, DKAMBER, "They showed up")],
             y0=780, step=250, gap=1.2, size=46, tok_size=44)
    a = back(seg(t, 1.9, 2.2))
    if a > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pill(ImageDraw.Draw(lay), W / 2, 905, "AND", GREEN, size=max(10, int(46 * min(a, 1.1))), a=clamp(a))
        base.alpha_composite(lay)
    return base

# ---------- 4. step 2: AND checks both ----------
T1 = [sc >= MIN_SCORE for _, sc, _ in ROWS]
T2 = [came == "Yes" for _, _, came in ROWS]
BOTH = [x and y for x, y in zip(T1, T2)]
assert BOTH == [True, False, True, False]
def tf(b): return "TRUE" if b else "FALSE"
T_C1, T_C2, T_AND = 1.0, 2.0, 3.6
def sc_and(t, D):
    base = background()
    label_card(base, t, 0.0, "STEP 2 OF 3", AMBER, "AND checks both", y=LY)
    data = [["Name", "70+?", "Came?", "AND"]]
    fills, cols = {}, {}
    for i, (n, _, _) in enumerate(ROWS):
        row = [n, "", "", ""]
        for c, (vals, t0) in enumerate(((T1, T_C1), (T2, T_C2), (BOTH, T_AND)), start=1):
            if t >= t0 + i * 0.1:
                row[c] = tf(vals[i]); fills[(i + 1, c)] = GREEN_T if vals[i] else RED_T
                cols[(i + 1, c)] = DKGREEN if vals[i] else DKRED
        data.append(row)
    s = Sheet(0, 620 + int(24 * (1 - ease(seg(t, 0, 0.4)))), [210, 220, 220, 220], data, row_h=120)
    s.x = (W - s.width()) // 2
    s.draw(base, font_size=46, fills=fills, text_cols=cols)
    if t >= T_AND:
        s.outline(base, s.col_box(3), GREEN, width=7)
        b0, b1 = s.cell_box(2, 0), s.cell_box(2, 3)
        s.outline(base, [b0[0], b0[1], b1[2], b1[3]], AMBER, width=8)     # Ben: 91 but did not come
    return shake(base, t, T_AND, 0.25, 12)

# ---------- 5. step 3: IF turns TRUE/FALSE into words ----------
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

def sc_if(t, D):
    base = background()
    label_card(base, t, 0.0, "STEP 3 OF 3", AMBER, "IF gives the answer", y=LY)
    arg_rows(base, t, 0.8, [("TRUE", DKGREEN, 'becomes "Pass"'), ("FALSE", DKRED, 'becomes "Fail"')],
             y0=760, step=170, gap=1.0, size=48, tok_size=46)
    a = ease(seg(t, 2.2, 2.5))
    if a > 0: formula_box(base, 1180, [FX1, FX2], t, 2.4, cps=24, colors=FIX_COLORS, a=a)
    return base

# ---------- 6. fill down ----------
T_FIX_RES = 0.5
def sc_fill(t, D):
    base = background()
    label_card(base, t, 0.0, "DONE", GREEN, "Fill it down", y=LY)
    shown = [t >= T_FIX_RES + i * 0.22 for i in range(len(ROWS))]
    fills, cols = res_style(RES_AND, shown)
    s = Sheet(0, 600, [200, 190, 210, 230], table([r if sh else "" for r, sh in zip(RES_AND, shown)]), row_h=110)
    s.x = (W - s.width()) // 2
    s.draw(base, font_size=46, fills=fills, text_cols=cols)
    k = sum(shown)
    if k:
        b0, b1 = s.cell_box(1, 3), s.cell_box(k, 3)
        s.outline(base, [b0[0], b0[1], b1[2], b1[3]], GREEN, width=7)
    formula_box(base, 1260, [FX1, FX2], t, -9, colors=FIX_COLORS)
    return shake(base, t, T_FIX_RES + 3 * 0.22, 0.2, 10)

# ---------- 7. twist on the light canvas: OR ----------
T_SWAP = 3.4
def sc_or(t, D):
    base = screen_bg()
    sw = t >= T_SWAP
    res = RES_OR if sw else RES_AND
    fills, cols = res_style(res, [True] * len(ROWS))
    s = big_sheet(table(res), [9, 8, 8, 9], y=620, row_h=128)
    s.draw(base, font_size=46, fills=fills, text_cols=cols)
    if sw:
        for i in FLIP: s.outline(base, s.cell_box(i + 1, 3), AMBER, width=10)
    sticker(base, ["Only ONE needs", "to be true?"], 420, t, 0.1, size=66)
    sticker(base, ["Swap AND for OR"], 1440, t, 2.4, size=70, bg=AMBER)
    fr = camera(base, t, 0.0, 1.0, 1.06, 1.0, focus=(0.5, 0.45))
    return shake_bg(fr, t, T_SWAP, 0.3, 14)

# ---------- 8. the promised mistake ----------
BAD, GOOD = f'{C1} AND {C2}', f'AND({C1},{C2})'
def sc_mistake(t, D):
    base = background()
    label_card(base, t, 0.0, "THE #1 MISTAKE", RED, "AND in the middle", y=LY)
    value_row(base, t, 1.0, 860, BAD, ok=False, label="LIKE A SENTENCE", hot=" AND ", size=50)
    value_row(base, t, 3.2, 1190, GOOD, ok=True, label="AND GOES FIRST", size=50)
    return shake(base, t, 1.25, 0.25, 12)

# ---------- 9. recap ----------
def sc_recap(t, D):
    base = background()
    label_card(base, t, 0.0, "REMEMBER", AMBER, "AND vs OR", y=LY)
    info_rows(base, t, 0.6, [("AND = all are true", None), ("OR = at least one", None), ("Excel & Google Sheets", True)],
              y0=780, step=170, gap=1.3, size=48)
    return base

QUESTION = "AND or OR?"
def sc_outro(t, D):
    return loop_back(outro(t, question=QUESTION), sc_hook(0.0, D_HOOK), t, D, dur=0.35)

class staged:
    """Navy scene + the story bar (scene i of the Reel). A class so multiprocessing can pickle it."""
    def __init__(self, i, fn): self.i, self.fn = i, fn
    def __call__(self, t, D): return progress(self.fn(t, D), self.i, t / D)

SCENES = [
    ("01_hook", sc_hook, D_HOOK),
    ("02_promise", staged(1, sc_promise), 3.0),
    ("03_rule", staged(2, sc_rule), 3.4),
    ("04_and", staged(3, sc_and), 4.6),
    ("05_if", staged(4, sc_if), 4.4),
    ("06_fill", staged(5, sc_fill), 3.0),
    ("07_or", sc_or, 4.6),
    ("08_mistake", staged(7, sc_mistake), 4.8),
    ("09_recap", staged(8, sc_recap), 4.2),
    ("10_outro", sc_outro, 3.4),
]

# One spoken line per scene, written for the ear (no formula read aloud). Durations above are minimums:
# voice.fit_scenes stretches a scene when its line needs longer (STYLE.md "Voiceover").
VO = {
    "01_hook": "Who passed? Don't check it row by row.",
    "02_promise": "One formula does it. And stay for the mistake almost everyone makes.",
    "03_rule": "Step one, the rule. Seventy or higher, and they showed up.",
    "04_and": "Step two. AND checks both. Ben scored ninety-one, but didn't show up. So that's false.",
    "05_if": "Step three. IF turns true into Pass, and false into Fail.",
    "06_fill": "Fill it down, and the whole list is done.",
    "07_or": "Now change the rule. Only one needs to be true? Swap AND for OR, and Ben passes.",
    "08_mistake": "And the mistake? Writing AND in the middle, like a sentence. It goes first, with both tests inside.",
    "09_recap": "So. AND means all of them. OR means any of them. Same in Excel and Google Sheets.",
    "10_outro": "AND, or OR: which do you use more? Tell me in the comments.",
}

if __name__ == "__main__":
    import voice
    narrator = voice.pick_voice(f"{DATE}-{SLUG}")
    scenes = voice.fit_scenes(SCENES, VO, voice=narrator)
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        out = os.path.join(HERE, "stills"); os.makedirs(out, exist_ok=True)
        stills(scenes, out, fracs=(0.0, 0.5, 0.95))
        print(narrator, [(n, round(D, 2)) for n, _, D in scenes], sum(D for *_, D in scenes))
        sys.exit()
    starts, total = scene_starts(scenes)
    music = os.path.join(HERE, "music.wav"); mix = os.path.join(HERE, "work", "audio.wav")
    os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
    style, seed = music_styles.pick_style(f"{DATE}-{SLUG}")
    lufs = music_upbeat.make_track(total, cuts=starts[1:], out_wav=music, style=style, seed=seed,
                                   impacts=[0.0, T_ANS, starts[3] + T_AND, starts[5] + T_FIX_RES, starts[6] + T_SWAP,
                                            starts[7] + 1.25])
    print("music", style, seed, "LUFS", round(lufs, 2), "duration", total, "voice", narrator)
    print("mix", voice.mix(music, voice.track(scenes, VO, voice=narrator), mix))
    render_all(scenes, os.path.join(HERE, "work"), os.path.join(HERE, f"{SLUG}.mp4"), mix)
    sc_hook(2.0, D_HOOK).convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)
