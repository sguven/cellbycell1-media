"""Reel: Doğum tarihinden yaş hesapla (formula, quiz_open, long + calm). First Reel written under the "doğal ve sade"
narration rule (STYLE.md, owner 2026-11-30). Made on 2026-11-30, for posting on 2026-12-01 (owner: not today).

Excel TR: ETARİHLİ işlevi (support.microsoft.com/tr-tr/Excel/functions/datedif-function), BUGÜN işlevi
(support.microsoft.com/tr-tr/Excel/functions/today-function); Turkish Excel separates arguments with ";".
=ETARİHLİ(B2;BUGÜN();"Y") = complete years. Google E-Tablolar keeps the English name: =DATEDIF(B2;TODAY();"Y").
The mistake: =TAMSAYI((BUGÜN()-B2)/365). Leap days pile up, so the day before a birthday it already says the new age.
All ages are computed for 2026-12-01 (the posting day) by age() / naive() below and asserted.

python3 render.py stills   -> preview frames in ./stills
python3 render.py          -> datedif-age.mp4 + cover.jpg
"""
import os, sys
from datetime import date
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
from engine import *
from hooks import *
from PIL import Image, ImageDraw
import music_upbeat, music_styles, voice

SLUG = "datedif-age"
DATE = "2026-12-01"
TODAY = date(2026, 12, 1)
PEOPLE = [("Ayşe", date(1990, 3, 15)), ("Mehmet", date(1996, 12, 2)), ("Elif", date(2005, 7, 28)), ("Can", date(1984, 11, 20))]

def age(b): return TODAY.year - b.year - ((TODAY.month, TODAY.day) < (b.month, b.day))   # = ETARİHLİ(...;"Y")
def naive(b): return int((TODAY - b).days / 365)                                          # = TAMSAYI((BUGÜN()-B2)/365)
def tr(d): return d.strftime("%d.%m.%Y")

AGES = [age(b) for _, b in PEOPLE]
assert AGES == [36, 29, 21, 42]
NAIVE = [naive(b) for _, b in PEOPLE]
assert NAIVE == [36, 30, 21, 42]                       # only Mehmet (birthday tomorrow) goes wrong
MEHMET = 2                                             # sheet row of Mehmet

F_TR = '=ETARİHLİ(B2;BUGÜN();"Y")'
F_GS = '=DATEDIF(B2;TODAY();"Y")'
F_BAD = "=TAMSAYI((BUGÜN()-B2)/365)"
BLUE, PURP, GRN_T = (52, 120, 220), (150, 80, 200), (30, 140, 80)
COLS_TR = [("B2", BLUE), ("BUGÜN()", PURP), ('"Y"', GRN_T)]

HEAD = ["Ad", "Doğum", "Yaş"]
def data(ages=None, upto=None):
    rows = [HEAD]
    for i, (n, b) in enumerate(PEOPLE):
        show = ages is not None and (upto is None or i < upto)
        rows.append([n, tr(b), str(ages[i]) if show else ""])
    return rows

LY = 330
N_NAVY = 8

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

def sheet_at(y, rows, row_h=96, cw=(230, 330, 160)):
    s = Sheet(0, y, list(cw), rows, row_h=row_h)
    s.x = (W - s.width()) // 2
    return s

def bar(base, y, text, t=None, t0=0.0, cps=16, colors=None, a=1.0):
    w = 940; size = fit_formula_size(text, w, max_size=50)
    formula_bar(base, (W - w) // 2, y, w, text, t=t, t0=t0, cps=cps, colors=colors, size=size, a=a)

def note(base, t, t0, y, s, col=MUTED, size=44):
    a = ease(seg(t, t0, t0 + 0.3))
    if a > 0: ImageDraw.Draw(base).text((W / 2, y), s, font=F("Medium", size), fill=rgba(col, a), anchor="mm")

# ---------- 1. hook: quiz_open ----------
D_HOOK = 3.0
T_REVEAL = 1.9

def sc_hook(t, D):
    base = screen_bg()
    sticker(base, ["Mehmet kaç yaşında?"], 330, t, 0.0, size=70, hot="kaç")
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([140, 470, W - 140, 760], 36, fill=WHITE)
    d.text((W / 2, 545), "Doğum: " + tr(PEOPLE[1][1]), font=F("Bold", 56), fill=INK, anchor="mm")
    d.text((W / 2, 660), "Bugün: " + tr(TODAY), font=F("Medium", 52), fill=MUTED, anchor="mm")
    quiz_cards(base, t, "29", "30", "a", y=900, t_in=0.15, t_reveal=T_REVEAL)
    if t >= T_REVEAL + 0.2:
        sticker(base, ["Doğum günü yarın!"], 1360, t, T_REVEAL + 0.2, size=58)
    fr = camera(base, t, 0.0, 1.0, 1.08, 1.0, focus=(0.5, 0.4))
    return shake_bg(fr, t, T_REVEAL, 0.25, 12)

# ---------- 2. roadmap + open loop ----------
def sc_road(t, D):
    base = background(); progress(base, 0, t / D)
    label_card(base, t, 0.0, "PLAN", AMBER, "Tek formül: ETARİHLİ", y=LY)
    info_rows(base, t, 0.25 * D, [("1. Formülü yaz", None), ("2. Parçaları tanı", None), ("3. Aşağı çek", None)],
              y0=720, step=150, gap=0.12 * D, size=50)
    a = ease(seg(t, 0.7 * D, 0.7 * D + 0.35))
    if a > 0:
        d = ImageDraw.Draw(base)
        d.rounded_rectangle([140, 1250, W - 140, 1370], 40, fill=rgba(RED, a))
        d.text((W / 2, 1310), "+ ÇOK YAPILAN HATA", font=F("Bold", 50), fill=rgba(WHITE, a), anchor="mm")
    return shake(base, t, 0.7 * D, 0.2, 10)

# ---------- 3. step 1: type the formula ----------
def sc_formula(t, D):
    base = background(); progress(base, 1, t / D)
    label_card(base, t, 0.0, "1. ADIM / 3", AMBER, "C2'ye yaz", y=LY)
    bar(base, 560, F_TR, t=t, t0=0.15 * D, cps=14, colors=COLS_TR)
    s = sheet_at(780, data(AGES, upto=1 if t >= 0.72 * D else 0))
    s.draw(base, font_size=42)
    s.outline(base, s.cell_box(1, 2), AMBER, width=8)
    result_chip(base, W / 2, 1420, f"Ayşe: {AGES[0]}", True, t, 0.72 * D)
    return shake(base, t, 0.72 * D, 0.2, 10)

# ---------- 4. step 2: the three parts ----------
def sc_parts(t, D):
    base = background(); progress(base, 2, t / D)
    label_card(base, t, 0.0, "2. ADIM / 3", GREEN, "Üç parça", y=LY)
    bar(base, 520, F_TR, colors=COLS_TR)
    arg_rows(base, t, 0.15 * D, [("B2", BLUE, "doğum tarihi"), ("BUGÜN()", PURP, "bugünün tarihi"),
                                  ('"Y"', GRN_T, "tam yıl")], y0=800, step=160, gap=0.22 * D, size=46)
    note(base, t, 0.8 * D, 1360, "Ayraç noktalı virgül ;")
    return base

# ---------- 5. step 3: fill down ----------
def sc_fill(t, D):
    base = background(); progress(base, 3, t / D)
    label_card(base, t, 0.0, "3. ADIM / 3", AMBER, "Aşağı çek", y=LY)
    k = 1 + int(clamp(seg(t, 0.15 * D, 0.55 * D)) * (len(PEOPLE) - 1))
    s = sheet_at(560, data(AGES, upto=k))
    fills = {(MEHMET, 2): (214, 240, 222)} if t >= 0.6 * D else None
    s.draw(base, font_size=44, fills=fills)
    b0, b1 = s.cell_box(1, 2), s.cell_box(k, 2)
    s.outline(base, [b0[0], b0[1], b1[2], b1[3]], AMBER, width=8)
    value_row(base, t, 0.6 * D, 1300, f"Mehmet: {AGES[1]} (doğum günü yarın)", ok=True, size=42)
    return shake(base, t, 0.6 * D, 0.2, 10)

# ---------- 6. Google E-Tablolar (light canvas) ----------
def sc_sheets(t, D):
    base = screen_bg()
    sticker(base, ["Google E-Tablolar'da?"], 330, t, 0.0, size=66)
    a = ease(seg(t, 0.15 * D, 0.15 * D + 0.3))
    if a > 0: bar(base, 620, F_GS, colors=[("B2", BLUE), ("TODAY()", PURP), ('"Y"', GRN_T)], a=a)
    a2 = ease(seg(t, 0.5 * D, 0.5 * D + 0.3))
    if a2 > 0:
        d = ImageDraw.Draw(base)
        d.rounded_rectangle([110, 900, W - 110, 1050], 30, fill=rgba(WHITE, a2))
        d.text((W / 2, 975), "Adı DATEDIF, gerisi aynı", font=F("Bold", 50), fill=rgba(INK, a2), anchor="mm")
    return camera(base, t, 0.0, D, 1.0, 1.04, focus=(0.5, 0.45))

# ---------- 7. the promised mistake ----------
def sc_mistake(t, D):
    base = background(); progress(base, 5, t / D)
    label_card(base, t, 0.0, "HATA", RED, "365'e bölme", y=LY)
    bar(base, 520, F_BAD, colors=[("/365", RED)])
    right = t >= 0.62 * D
    rows = data(AGES if right else NAIVE)
    s = sheet_at(720, rows, row_h=90)
    fills = {(MEHMET, 2): (214, 240, 222) if right else (252, 214, 214)} if t >= 0.15 * D else None
    s.draw(base, font_size=42, fills=fills)
    if t >= 0.15 * D: s.outline(base, s.cell_box(MEHMET, 2), GREEN if right else RED, width=8)
    value_row(base, t, 0.3 * D, 1300, f"Mehmet {NAIVE[1]} çıkıyor, yanlış", ok=False, size=42)
    value_row(base, t, 0.62 * D, 1440, f"ETARİHLİ: {AGES[1]}, doğru", ok=True, size=42)
    fr = shake(base, t, 0.3 * D, 0.2, 10)
    return shake(fr, t, 0.62 * D, 0.2, 10)

# ---------- 8. recap ----------
def sc_recap(t, D):
    base = background(); progress(base, 6, t / D)
    label_card(base, t, 0.0, "ÖZET", AMBER, "Ekran görüntüsü al", y=LY)
    bar(base, 560, F_TR, colors=COLS_TR)
    info_rows(base, t, 0.15 * D, [("E-Tablolar: DATEDIF", True), ("365'e bölme", False)],
              y0=860, step=160, gap=0.2 * D, size=46)
    return base

QUESTION = "Yaşı nasıl hesaplıyordun?"
def sc_outro(t, D):
    return loop_back(outro(t, question=QUESTION), sc_hook(0.0, D_HOOK), t, D, dur=0.35)

SCENES = [
    ("01_hook", sc_hook, D_HOOK),
    ("02_road", sc_road, 4.0),
    ("03_formula", sc_formula, 4.5),
    ("04_parts", sc_parts, 4.5),
    ("05_fill", sc_fill, 4.0),
    ("06_sheets", sc_sheets, 4.0),
    ("07_mistake", sc_mistake, 5.0),
    ("08_recap", sc_recap, 4.0),
    ("09_outro", sc_outro, 3.5),
]

# natural and plain (STYLE.md "Konuşma metni: doğal ve sade"): talk like a friend, one idea per sentence
VO = {
    "01_hook":    "Mehmet kaç yaşında? Doğum günü yarın.",
    "02_road":    "Bunu tek formülle hesaplıyoruz. Sonda da çok yapılan bir hatayı göstereceğim.",
    "03_formula": "Yaş sütununa ETARİHLİ formülünü yaz. Ayşe otuz altı çıktı.",
    "04_parts":   "İlk parça doğum tarihi. İkincisi bugünün tarihi. Y de tam yıl demek.",
    "05_fill":    "Şimdi formülü aşağı çek. Mehmet yirmi dokuz, çünkü doğum günü daha gelmedi.",
    "06_sheets":  "Google E-Tablolar'da formülün adı DATEDIF. Gerisi aynı.",
    "07_mistake": "Çoğu kişi gün farkını üç yüz altmış beşe bölüyor. O zaman Mehmet otuz çıkıyor. Bu yanlış.",
    "08_recap":   "Kısacası: ETARİHLİ kullan, üç yüz altmış beşe bölme.",
    "09_outro":   "Sen yaşı nasıl hesaplıyordun? Yorumlara yaz.",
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
                            impacts=[0.0, T_REVEAL, starts[2] + 0.72 * D["03_formula"], starts[6] + 0.62 * D["07_mistake"]])
    vt = voice.track(SCENES, VO, voice=narrator)
    lufs, peak = voice.mix(music, vt, audio)
    for (name, _, Dn), (a, b) in zip(SCENES, vt[1]): print(f"{name}: scene {Dn:.1f} s, voice {a:.2f}-{b:.2f}")
    print(f"{length}, total {total:.1f} s, {lufs:.1f} LUFS, peak {peak:.1f} dB, voice {narrator}, music {style}")
    render_all(SCENES, work, os.path.join(HERE, f"{SLUG}.mp4"), audio)
    sc_hook(2.4, D_HOOK).convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)
