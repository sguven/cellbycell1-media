"""Reel: Dağınık telefon numaralarını tek formülle temizle (cleaning, cold_open, long + calm).

Excel TR: YERİNEKOY = SUBSTITUTE ("Bir metin dizesinde, eski metnin yerine yeni metin koyar",
support.microsoft.com/tr-tr/excel/text-functions-reference, checked 2026-12-03). Turkish Excel uses ';'.
=YERİNEKOY(B2;" ";"") removes every space; wrapping it in a second YERİNEKOY removes the dashes too:
=YERİNEKOY(YERİNEKOY(B2;" ";"");"-";""). The result is text, so the leading 0 stays.
Google E-Tablolar: same formula with the English name SUBSTITUTE.
The mistake: one YERİNEKOY only replaces one character, the dashed numbers stay as they are.

python3 render.py stills   -> preview frames in ./stills
python3 render.py          -> clean-phone-numbers.mp4 + cover.jpg
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
from engine import *
from hooks import *
from PIL import Image, ImageDraw
import music_upbeat, music_styles, voice

SLUG = "clean-phone-numbers"
DATE = "2026-12-03"
PINK = (252, 214, 214)
MINT = (214, 240, 222)
BLUE = (52, 120, 220)
PURPLE = (150, 80, 200)

NAMES = ["Ayşe", "Mehmet", "Zeynep", "Can", "Elif"]
RAW = ["0532 111 22 33", "0532-444-55-66", "0 532 777 88 99", "0532 222-33-44", "0532 999 88 77"]
NOSPACE = [s.replace(" ", "") for s in RAW]                 # =YERİNEKOY(B2;" ";"")
CLEAN = [s.replace("-", "") for s in NOSPACE]               # =YERİNEKOY(YERİNEKOY(B2;" ";"");"-";"")
assert all(c.isdigit() and len(c) == 11 and c[0] == "0" for c in CLEAN)
STILL_DASH = [i for i, s in enumerate(NOSPACE) if "-" in s]
assert [NAMES[i] for i in STILL_DASH] == ["Mehmet", "Can"] and STILL_DASH == [1, 3]
assert NOSPACE[0] == "05321112233" and NOSPACE[1] == "0532-444-55-66"

HEAD = ["Telefon", "Temiz"]
CW = (470, 470)
FS = 46

def data(col_c=None, upto=0):
    col_c = col_c or CLEAN
    return [HEAD] + [[r, col_c[i] if i < upto else ""] for i, r in enumerate(RAW)]

LY = 330
N_NAVY = 7

def progress(base, i, frac, n=N_NAVY):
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

def sheet_at(y, rows, row_h=90):
    s = Sheet(0, y, list(CW), rows, row_h=row_h, letters=["B", "C"])
    s.x = (W - s.width()) // 2
    return s

def note(base, t, t0, y, s, col=MUTED, size=44):
    a = ease(seg(t, t0, t0 + 0.3))
    if a > 0:
        ImageDraw.Draw(base).text((W / 2, y), s, font=F("Medium", size), fill=rgba(col, a), anchor="mm")

FCOL = [("B2", BLUE), ('" "', AMBER), ('"-"', PURPLE)]

def formula_box(base, y, lines, t=None, t0=0.0, cps=12, size=56, a=1.0):
    """Multi-line formula box (white, 'fx' tag) that types on line by line; keeps formulas >= 50 px."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = F("Mono", size); lh = int(size * 1.35)
    tw = max(f.getlength(l) for l in lines)
    w = int(tw + 118 + 40); x = (W - w) // 2; h = lh * len(lines) + 44
    d.rounded_rectangle([x, y, x + w, y + h], 24, fill=rgba(WHITE, a))
    d.rounded_rectangle([x + 14, y + 16, x + 92, y + 16 + 72], 16, fill=rgba(NAVY2, a))
    d.text((x + 53, y + 52), "fx", font=F("Bold", 34), fill=rgba(AMBER, a), anchor="mm")
    n = 10 ** 6 if t is None else int(max(0, (t - t0) * cps))
    for i, line in enumerate(lines):
        cy = y + 22 + i * lh + lh / 2
        shown = line[:max(0, n)]; n -= len(line)
        marks = sorted((line.find(s), line.find(s) + len(s), c) for s, c in FCOL if line.find(s) >= 0)
        cx, k = x + 118, 0
        for k0, k1, col in marks + [(len(line), len(line), None)]:
            for s0, s1, cc in ((k, k0, (30, 40, 60)), (k0, k1, col)):
                if s1 > s0:
                    part = shown[s0:s1]
                    if part: d.text((cx, cy), part, font=f, fill=rgba(cc, a), anchor="lm")
                    cx += f.getlength(line[s0:s1])
            k = k1
    base.alpha_composite(lay)
    return h

F1 = ['=YERİNEKOY(B2;" ";"")']
F2 = ['=YERİNEKOY(', '  YERİNEKOY(B2;" ";"");', '  "-";"")']

# ---------- 1. hook: cold_open ----------
D_HOOK = 2.8
T_CUT = 1.25

def sc_hook(t, D):
    base = screen_bg()
    rows = [["Ad", "Telefon"]] + [[n, (RAW if t < T_CUT else CLEAN)[i]] for i, n in enumerate(NAMES)]
    s = big_sheet(rows, [5, 10], y=560, row_h=124)
    if t < T_CUT:
        flash = 0.5 + 0.5 * math.sin(t * 14)
        s.draw(base, font_size=54, fills={(r, 1): tuple(int(255 - (255 - c) * flash) for c in RED) for r in range(1, 6)})
    else:
        k = min(5, 1 + int((t - T_CUT) / 0.15))            # rows tick green one by one after the reveal
        s.draw(base, font_size=56, fills={(r, 1): MINT for r in range(1, k + 1)})
        b0, b1 = s.cell_box(1, 1), s.cell_box(k, 1)
        s.outline(base, [b0[0], b0[1], b1[2], b1[3]], GREEN, width=9)
        if D > 3.2:
            a = ease(seg(t, 0.72 * D, 0.72 * D + 0.3))
            if a > 0: pill(ImageDraw.Draw(base), W / 2, 1450, "Hepsi tek tip: 11 hane", GREEN, size=46, a=a)
    sticker(base, ["Dağınık numaralar?", "Tek formülle düzelt"], 400, t, 0.3, size=66, hot="Dağınık")
    fr = camera(base, t, 0.0, max(1.1, D), 1.10, 1.0, focus=(0.5, 0.45))
    return shake_bg(fr, t, T_CUT, 0.25, 12)

# ---------- 2. roadmap + open loop ----------
def sc_road(t, D):
    base = background(); progress(base, 0, t / D)
    label_card(base, t, 0.0, "PLAN", AMBER, "Tek formül, 3 adım", y=LY)
    info_rows(base, t, 0.22 * D, [("1. Boşlukları sil", None), ("2. Tireleri sil", None), ("3. Aşağı doldur", None)],
              y0=720, step=150, gap=0.13 * D, size=50)
    a = ease(seg(t, 0.7 * D, 0.7 * D + 0.35))
    if a > 0:
        d = ImageDraw.Draw(base)
        d.rounded_rectangle([140, 1250, W - 140, 1370], 40, fill=rgba(RED, a))
        d.text((W / 2, 1310), "+ EN SIK YAPILAN HATA", font=F("Bold", 50), fill=rgba(WHITE, a), anchor="mm")
    return shake(base, t, 0.7 * D, 0.2, 10)

# ---------- 3. step 1: remove spaces ----------
def sc_space(t, D):
    base = background(); progress(base, 1, t / D)
    label_card(base, t, 0.0, "1. ADIM / 3", AMBER, "Boşlukları sil", y=LY)
    formula_box(base, 560, F1, t=t, t0=0.12 * D, cps=12)
    s = sheet_at(760, data())
    up = t >= 0.62 * D
    s.draw(base, font_size=FS, fills={(1, 1): MINT} if up else None)
    if t >= 0.4 * D: s.outline(base, s.cell_box(1, 0), BLUE, width=6, a=ease(seg(t, 0.4 * D, 0.5 * D)))
    if up:
        s.outline(base, s.cell_box(1, 1), AMBER, width=8)
        d = ImageDraw.Draw(base); b = s.cell_box(1, 1)
        d.text((b[0] + 18, (b[1] + b[3]) / 2), NOSPACE[0], font=F("Medium", FS), fill=INK, anchor="lm")
    value_row(base, t, 0.75 * D, 1460, f"{RAW[0]}  →  {NOSPACE[0]}", ok=True, size=40)
    return shake(base, t, 0.62 * D, 0.2, 10)

# ---------- 4. step 2: wrap it, remove dashes ----------
def sc_dash(t, D):
    base = background(); progress(base, 2, t / D)
    label_card(base, t, 0.0, "2. ADIM / 3", GREEN, "Tireleri de sil", y=LY)
    value_row(base, t, 0.08 * D, 700, NOSPACE[1], ok=False, hot="-", size=48, label="B3: tireler duruyor")
    formula_box(base, 840, F2, t=t, t0=0.3 * D, cps=14)
    value_row(base, t, 0.78 * D, 1380, CLEAN[1], ok=True, size=48, label="Şimdi temiz")
    return shake(base, t, 0.78 * D, 0.2, 10)

# ---------- 5. step 3: fill down ----------
def sc_fill(t, D):
    base = background(); progress(base, 3, t / D)
    label_card(base, t, 0.0, "3. ADIM / 3", AMBER, "Aşağı doldur", y=LY)
    k = 1 + int(round(clamp(seg(t, 0.3 * D, 0.55 * D)) * 4))
    s = sheet_at(560, data(upto=k))
    s.draw(base, font_size=FS, fills={(r, 1): MINT for r in range(1, k + 1)})
    b0, b1 = s.cell_box(1, 1), s.cell_box(k, 1)
    s.outline(base, [b0[0], b0[1], b1[2], b1[3]], AMBER, width=8)
    keycaps(base, t, 0.12 * D, ["Çift tık", "veya", "Ctrl", "+", "D"], 1270, size=46, gap=0.15)
    note(base, t, 0.7 * D, 1430, "Baştaki 0 da yerinde kalır", col=AMBER, size=46)
    return shake(base, t, 0.55 * D, 0.2, 10)

# ---------- 6. Google E-Tablolar (light canvas) ----------
def step_pills(base, t, D, items, y0=640, step=140, t0f=0.12, gapf=0.2, size=52):
    d = ImageDraw.Draw(base)
    for i, (txt, hot) in enumerate(items):
        t0 = t0f * D + i * gapf * D; a = ease(seg(t, t0, t0 + 0.3))
        if a > 0:
            y = y0 + i * step + (1 - a) * 24
            col = AMBER if hot else NAVY2
            d.rounded_rectangle([110, y - 56, W - 110, y + 56], 30, fill=rgba(col, a))
            d.text((W / 2, y), txt, font=F("Bold", size), fill=rgba(NAVY if hot else WHITE, a), anchor="mm")

def sc_sheets(t, D):
    base = screen_bg()
    sticker(base, ["Google E-Tablolar'da?"], 330, t, 0.0, size=66)
    step_pills(base, t, D, [("Formül aynı", False), ("Adı İngilizce", False), ("YERİNEKOY = SUBSTITUTE", True)],
               y0=620, t0f=0.12, gapf=0.2)
    a = ease(seg(t, 0.75 * D, 0.75 * D + 0.3))
    if a > 0:
        d = ImageDraw.Draw(base)
        d.rounded_rectangle([110, 1100, W - 110, 1250], 30, fill=rgba(WHITE, a))
        d.text((W / 2, 1175), '=SUBSTITUTE(B2;" ";"")', font=F("Mono", 52), fill=rgba(INK, a), anchor="mm")
    return camera(base, t, 0.0, D, 1.0, 1.04, focus=(0.5, 0.45))

# ---------- 7. the promised mistake ----------
def sc_mistake(t, D):
    base = background(); progress(base, 5, t / D)
    label_card(base, t, 0.0, "HATA", RED, "Tek YERİNEKOY yetmez", y=LY)
    T_FIX = 0.62 * D
    col = NOSPACE if t < T_FIX else CLEAN
    s = sheet_at(560, data(col_c=col, upto=5))
    if t < T_FIX:
        fills = {(r + 1, 1): PINK for r in STILL_DASH} if t >= 0.2 * D else {}
        s.draw(base, font_size=FS, fills=fills)
        if t >= 0.3 * D:
            for r in STILL_DASH: s.outline(base, s.cell_box(r + 1, 1), RED, width=7)
        value_row(base, t, 0.35 * D, 1300, "Tireli numaralar aynen kaldı", ok=False, size=42)
    else:
        s.draw(base, font_size=FS, fills={(r, 1): MINT for r in range(1, 6)})
        value_row(base, t, T_FIX + 0.1, 1300, "İkinci YERİNEKOY: tire de gider", ok=True, size=40)
    return shake(base, t, T_FIX, 0.25, 12)

# ---------- 8. recap ----------
def sc_recap(t, D):
    base = background(); progress(base, 6, t / D)
    label_card(base, t, 0.0, "ÖZET", AMBER, "Ekran görüntüsü al", y=LY)
    info_rows(base, t, 0.12 * D, [("Önce boşluğu sil", True), ("Sonra tireyi sil", True),
                                  ("İki YERİNEKOY iç içe", True)], y0=720, step=160, gap=0.16 * D, size=46)
    note(base, t, 0.7 * D, 1300, "Excel ve Google E-Tablolar", col=AMBER, size=48)
    return base

QUESTION = "Tire mi, boşluk mu?"
def sc_outro(t, D):
    fr = camera(outro(t, question=QUESTION), t, 0.0, D, 1.0, 1.05, focus=(0.5, 0.45))   # slow push, no static frames
    return loop_back(fr, sc_hook(0.0, D_HOOK), t, D, dur=0.35)

SCENES = [
    ("01_hook", sc_hook, D_HOOK),
    ("02_road", sc_road, 4.0),
    ("03_space", sc_space, 4.5),
    ("04_dash", sc_dash, 5.0),
    ("05_fill", sc_fill, 4.5),
    ("06_sheets", sc_sheets, 4.0),
    ("07_mistake", sc_mistake, 5.0),
    ("08_recap", sc_recap, 4.0),
    ("09_outro", sc_outro, 3.5),
]

VO = {
    "01_hook":    "Numaralar dağınık mı? Tek formül yeter.",
    "02_road":    "Üç adımda temizliyoruz. Sonda da sık yapılan bir hatayı göstereceğim.",
    "03_space":   "Önce boşlukları sil. YERİNEKOY yaz, boşluğun yerine hiçbir şey koy.",
    "04_dash":    "Tireler hâlâ duruyor. Formülü ikinci bir YERİNEKOY'un içine al. Bu kez tireyi sil.",
    "05_fill":    "Şimdi köşeye çift tıkla. Bütün numaralar aynı biçime girdi.",
    "06_sheets":  "E-Tablolar'da formül aynı. Sadece adı İngilizce yazılıyor.",
    "07_mistake": "Çoğu kişi tek YERİNEKOY yazıp bırakıyor. O zaman tireli numaralar aynen kalıyor.",
    "08_recap":   "Kısacası önce boşluğu, sonra tireyi sil. İki YERİNEKOY iç içe.",
    "09_outro":   "Senin listende hangisi var, tire mi boşluk mu? Yorumlara yaz.",
}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        out = os.path.join(HERE, "stills"); os.makedirs(out, exist_ok=True)
        stills(SCENES, out, fracs=(0.0, 0.5, 0.95))
        print(sum(D for *_, D in SCENES))
        sys.exit()
    key = f"{DATE}-{SLUG}"
    narrator = voice.pick_voice(key)
    length = voice.pick_length(key)
    voice.request(HERE, VO, narrator)
    SCENES = voice.fit_scenes(SCENES, VO, voice=narrator, max_total=voice.MAX_TOTAL[length])
    starts, total = scene_starts(SCENES)
    work = os.path.join(HERE, "work"); os.makedirs(work, exist_ok=True)
    music, audio = os.path.join(work, "music.wav"), os.path.join(work, "audio.wav")
    style, seed = music_styles.pick_style(key)
    D = dict((n, d) for n, _, d in SCENES)
    music_upbeat.make_track(total, cuts=starts[1:], out_wav=music, style=style, seed=seed,
                            impacts=[0.0, T_CUT, starts[3] + 0.78 * D["04_dash"], starts[6] + 0.62 * D["07_mistake"]])
    vt = voice.track(SCENES, VO, voice=narrator)
    lufs, peak = voice.mix(music, vt, audio)
    for (name, _, Dn), (a, b) in zip(SCENES, vt[1]): print(f"{name}: scene {Dn:.1f} s, voice {a:.2f}-{b:.2f}")
    print(f"{length}, total {total:.1f} s, {lufs:.1f} LUFS, peak {peak:.1f} dB, voice {narrator}, music {style}")
    render_all(SCENES, work, os.path.join(HERE, f"{SLUG}.mp4"), audio)
    sc_hook(2.0, D_HOOK).convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)
