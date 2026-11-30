"""Reel: Tabloyu ısı haritasına çevir (visual, cold_open, long + calm). Reference for the Turkish long format.

Owner 2026-11-30: "daha ilgi çekici bir giriş ve devamında daha sakince anlatım, video süresi daha uzun olsun, süre kısa
diye hızlı hızlı anlatmasın". So: a fast, striking hook (0-3 s), then one idea per scene, a calm voice with pauses
(voice.RATE / LEAD / TAIL), 35-60 s.

Excel TR (support.microsoft.com/tr-tr, "Excel'de bilgileri vurgulamak için koşullu biçimlendirme kullanma"):
Giriş sekmesi > Koşullu Biçimlendirme > Renk Ölçekleri > bir ölçek seç. Default green-yellow-red scale: lowest value red
(F8696B), 50th percentile yellow (FFEB84), highest value green (63BE7B), linear in between.
Google E-Tablolar (support.google.com/drive/answer/78413?hl=tr): Biçim > Koşullu biçimlendirme > "Renk skalası" sekmesi.
The mistake: selecting the "Toplam" row too. The totals become the highest values and take the green, so even the
best month stays yellow and the strong months can no longer be told apart. Every color on screen is computed with scale_color() below.

python3 render.py stills   -> preview frames in ./stills
python3 render.py          -> color-scale-heatmap.mp4 + cover.jpg
"""
import os, sys, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
from engine import *
from hooks import *
from PIL import Image, ImageDraw
import music_upbeat, music_styles, voice

SLUG = "color-scale-heatmap"
DATE = "2026-11-30"
RED_S, YEL_S, GRN_S = (248, 105, 107), (255, 235, 132), (99, 190, 123)     # Excel's green-yellow-red scale
INKD = (30, 40, 60)

HEAD = ["Ay", "Ankara", "İzmir", "Bursa"]
ROWS = [("Ocak", 42, 61, 18), ("Şubat", 55, 48, 23), ("Mart", 71, 39, 35), ("Nisan", 64, 80, 12), ("Mayıs", 93, 57, 46)]
VALS = [v for r in ROWS for v in r[1:]]
TOT = [sum(r[c] for r in ROWS) for c in (1, 2, 3)]
assert TOT == [325, 285, 134]

def make_scale(vals):
    """3-color scale over vals: min red, median (50th percentile) yellow, max green, linear in between."""
    lo, mid, hi = min(vals), statistics.median(vals), max(vals)
    def col(v):
        a, b, p = (RED_S, YEL_S, (v - lo) / (mid - lo)) if v <= mid else (YEL_S, GRN_S, (v - mid) / (hi - mid))
        return tuple(round(a[i] + (b[i] - a[i]) * p) for i in range(3))
    return col, (lo, mid, hi)

scale_color, (LO, MID, HI) = make_scale(VALS)
assert (LO, MID, HI) == (12, 48, 93)
assert scale_color(LO) == RED_S and scale_color(HI) == GRN_S and scale_color(48) == YEL_S
bad_color, BAD = make_scale(VALS + TOT)                   # the mistake: Toplam row selected too
assert BAD == (12, 56, 325)
# with the totals in, no monthly cell turns green: even the best month (93) stays yellowish
assert all(bad_color(v)[0] >= 230 for v in VALS), [bad_color(v) for v in VALS]

CELLS = [(r + 1, c + 1) for r in range(len(ROWS)) for c in range(3)]
DATA = [HEAD] + [[m] + [str(v) for v in vs] for m, *vs in ROWS]
BEST = next(rc for rc in CELLS if ROWS[rc[0] - 1][rc[1]] == HI)                # Mayıs / Ankara = 93
WORST = next(rc for rc in CELLS if ROWS[rc[0] - 1][rc[1]] == LO)               # Nisan / Bursa = 12
def val(rc): return ROWS[rc[0] - 1][rc[1]]

def heat(t, t0, gap=0.035, col=scale_color, cells=CELLS):
    return {rc: col(val(rc)) for i, rc in enumerate(cells) if t >= t0 + i * gap}

LY = 330                                                  # label_card y on navy scenes (story bar above)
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

def sheet_at(y, rows=None, row_h=100, cw=(210, 200, 200, 200)):
    s = Sheet(0, y, list(cw), rows or [r[:] for r in DATA], row_h=row_h)
    s.x = (W - s.width()) // 2
    return s

def step_pills(base, t, D, items, y0=640, step=140, t0f=0.12, gapf=0.2):
    d = ImageDraw.Draw(base)
    for i, (txt, hot) in enumerate(items):
        t0 = t0f * D + i * gapf * D; a = ease(seg(t, t0, t0 + 0.3))
        if a > 0:
            y = y0 + i * step + (1 - a) * 24
            col = AMBER if hot else NAVY2
            d.rounded_rectangle([110, y - 56, W - 110, y + 56], 30, fill=rgba(col, a))
            d.text((W / 2, y), txt, font=F("Bold", 52), fill=rgba(NAVY if hot else WHITE, a), anchor="mm")

# ---------- 1. hook: cold_open (fast, striking) ----------
D_HOOK = 2.8
T_DONE = 0.10 + len(CELLS) * 0.035

def sc_hook(t, D):
    base = screen_bg()
    s = big_sheet([r[:] for r in DATA], [9, 10, 10, 10], y=400, row_h=138)
    s.draw(base, font_size=52, fills=heat(t, 0.10), text_cols={rc: INKD for rc in CELLS})
    if t >= T_DONE:
        s.outline(base, s.cell_box(*BEST), GREEN, width=9); s.outline(base, s.cell_box(*WORST), RED, width=9)
    sticker(base, ["Hangi ay battı?", "1 saniyede gör"], 1440, t, 0.35, size=68, hot="battı?")
    fr = camera(base, t, 0.0, 1.1, 1.10, 1.0, focus=(0.5, 0.42))
    return shake_bg(fr, t, T_DONE, 0.25, 12)

# ---------- 2. roadmap + open loop ----------
def sc_road(t, D):
    base = background(); progress(base, 0, t / D)
    label_card(base, t, 0.0, "PLAN", AMBER, "3 adım, tek menü", y=LY)
    info_rows(base, t, 0.25 * D, [("1. Sayıları seç", None), ("2. Renk Ölçekleri", None), ("3. Haritayı oku", None)],
              y0=720, step=150, gap=0.12 * D, size=50)
    a = ease(seg(t, 0.7 * D, 0.7 * D + 0.35))
    if a > 0:
        d = ImageDraw.Draw(base)
        d.rounded_rectangle([140, 1250, W - 140, 1370], 40, fill=rgba(RED, a))
        d.text((W / 2, 1310), "+ EN SIK YAPILAN HATA", font=F("Bold", 50), fill=rgba(WHITE, a), anchor="mm")
    return shake(base, t, 0.7 * D, 0.2, 10)

# ---------- 3. step 1: select only the numbers ----------
def sc_select(t, D):
    base = background(); progress(base, 1, t / D)
    label_card(base, t, 0.0, "1. ADIM / 3", AMBER, "Sadece sayıları seç", y=LY)
    s = sheet_at(640, row_h=104)
    s.draw(base, font_size=44)
    k = int(clamp(seg(t, 0.2 * D, 0.6 * D)) * (len(ROWS) - 1)) + 1 if t >= 0.2 * D else 0
    if k:
        b0, b1 = s.cell_box(1, 1), s.cell_box(k, 3)
        s.outline(base, [b0[0], b0[1], b1[2], b1[3]], AMBER, width=8)
    a = ease(seg(t, 0.68 * D, 0.68 * D + 0.3))
    if a > 0:
        d = ImageDraw.Draw(base)
        d.text((W / 2, 1360), "Başlıklar ve ay adları dışarıda", font=F("Medium", 44), fill=rgba(MUTED, a), anchor="mm")
    return base

# ---------- 4. step 2: the menu path ----------
def sc_menu(t, D):
    base = background(); progress(base, 2, t / D)
    label_card(base, t, 0.0, "2. ADIM / 3", GREEN, "Excel'de menü yolu", y=LY)
    step_pills(base, t, D, [("Giriş", False), ("Koşullu Biçimlendirme", False), ("Renk Ölçekleri", True)], y0=680,
               t0f=0.1, gapf=0.22)
    a = ease(seg(t, 0.78 * D, 0.78 * D + 0.3))
    if a > 0:
        d = ImageDraw.Draw(base)
        for i, c in enumerate([GRN_S, YEL_S, RED_S]):
            d.rounded_rectangle([300 + i * 170, 1120, 450 + i * 170, 1200], 16, fill=rgba(c, a))
        d.text((W / 2, 1260), "Yeşil - Sarı - Kırmızı", font=F("Medium", 44), fill=rgba(WHITE, a), anchor="mm")
    return shake(base, t, 0.56 * D, 0.2, 10)

# ---------- 5. step 3: read the map ----------
def sc_read(t, D):
    base = background(); progress(base, 3, t / D)
    label_card(base, t, 0.0, "3. ADIM / 3", AMBER, "Haritayı oku", y=LY)
    s = sheet_at(600)
    s.draw(base, font_size=44, fills=heat(t, 0.05 * D, 0.012 * D), text_cols={rc: INKD for rc in CELLS})
    tb, tw = 0.38 * D, 0.62 * D
    if t >= tb: s.outline(base, s.cell_box(*BEST), GREEN, width=9)
    if t >= tw: s.outline(base, s.cell_box(*WORST), RED, width=9)
    value_row(base, t, tb, 1330, f"En yüksek: {ROWS[BEST[0] - 1][0]}, {HEAD[BEST[1]]} ({HI})", ok=True, size=44)
    value_row(base, t, tw, 1470, f"En düşük: {ROWS[WORST[0] - 1][0]}, {HEAD[WORST[1]]} ({LO})", ok=False, size=44)
    fr = shake(base, t, tb, 0.2, 10)
    return shake(fr, t, tw, 0.2, 10)

# ---------- 6. twist: Google E-Tablolar (light canvas) ----------
def sc_sheets(t, D):
    base = screen_bg()
    sticker(base, ["Google E-Tablolar'da?"], 330, t, 0.0, size=66)
    step_pills(base, t, D, [("Biçim", False), ("Koşullu biçimlendirme", False), ("Renk skalası", True)], y0=640,
               t0f=0.12, gapf=0.2)
    a = ease(seg(t, 0.75 * D, 0.75 * D + 0.3))
    if a > 0:
        s = sheet_at(1050, rows=[r[:] for r in DATA[:3]], row_h=90)
        cells = [rc for rc in CELLS if rc[0] <= 2]
        s.draw(base, font_size=40, a=a, fills={rc: scale_color(val(rc)) for rc in cells}, text_cols={rc: INKD for rc in cells})
    return camera(base, t, 0.0, D, 1.0, 1.04, focus=(0.5, 0.45))

# ---------- 7. the promised mistake ----------
def sc_mistake(t, D):
    base = background(); progress(base, 5, t / D)
    label_card(base, t, 0.0, "HATA", RED, "Toplamı da seçme", y=LY)
    rows = [r[:] for r in DATA] + [["Toplam"] + [str(v) for v in TOT]]
    s = sheet_at(520, rows=rows, row_h=82)
    right = t >= 0.62 * D
    fills = {}
    if t >= 0.12 * D:
        col = scale_color if right else bad_color
        fills = {rc: col(val(rc)) for rc in CELLS}
        if not right: fills.update({(6, c + 1): bad_color(TOT[c]) for c in range(3)})
    s.draw(base, font_size=38, fills=fills, text_cols={rc: INKD for rc in fills})
    if t >= 0.12 * D and not right:
        b0, b1 = s.cell_box(1, 1), s.cell_box(6, 3)
        s.outline(base, [b0[0], b0[1], b1[2], b1[3]], RED, width=8)
    if right:
        b0, b1 = s.cell_box(1, 1), s.cell_box(5, 3)
        s.outline(base, [b0[0], b0[1], b1[2], b1[3]], GREEN, width=8)
    value_row(base, t, 0.3 * D, 1300, "Toplam dahil: en iyi ay sarı", ok=False, size=42)
    value_row(base, t, 0.62 * D, 1430, "Toplam hariç: fark net", ok=True, size=42)
    fr = shake(base, t, 0.3 * D, 0.2, 10)
    return shake(fr, t, 0.62 * D, 0.2, 10)

# ---------- 8. recap ----------
def sc_recap(t, D):
    base = background(); progress(base, 6, t / D)
    label_card(base, t, 0.0, "ÖZET", AMBER, "Ekran görüntüsü al", y=LY)
    info_rows(base, t, 0.12 * D, [("Sadece sayıları seç", True), ("Renk Ölçekleri / Renk skalası", True),
                                  ("Toplam satırını seçme", False)], y0=720, step=160, gap=0.16 * D, size=46)
    a = ease(seg(t, 0.7 * D, 0.7 * D + 0.3))
    if a > 0:
        d = ImageDraw.Draw(base)
        d.text((W / 2, 1300), "Excel ve Google E-Tablolar", font=F("Bold", 48), fill=rgba(AMBER, a), anchor="mm")
    return base

QUESTION = "Excel mi, E-Tablolar mı?"
def sc_outro(t, D):
    return loop_back(outro(t, question=QUESTION), sc_hook(0.0, D_HOOK), t, D, dur=0.35)

SCENES = [
    ("01_hook", sc_hook, D_HOOK),
    ("02_road", sc_road, 4.0),
    ("03_select", sc_select, 4.0),
    ("04_menu", sc_menu, 4.5),
    ("05_read", sc_read, 4.5),
    ("06_sheets", sc_sheets, 4.0),
    ("07_mistake", sc_mistake, 5.0),
    ("08_recap", sc_recap, 4.0),
    ("09_outro", sc_outro, 3.5),
]

# scene name -> what the voice says: calm, one idea per line, short sentences (pauses come from the punctuation)
VO = {
    "01_hook":    "Hangi ay battı? Tek bakışta gör.",
    "02_road":    "Üç adımda bir ısı haritası yapacağız. Sona kadar kal, en sık yapılan hatayı da göstereceğim.",
    "03_select":  "Önce sadece sayıları seç. Başlıkları ve ay adlarını dışarıda bırak.",
    "04_menu":    "Sonra Giriş sekmesine gel. Koşullu Biçimlendirme'yi aç, Renk Ölçekleri'nden yeşil, sarı, kırmızıyı seç.",
    "05_read":    "Şimdi tabloya bak. En yüksek satış yeşil, en düşük kırmızı. Nisan'da Bursa'nın düştüğünü hemen görüyorsun.",
    "06_sheets":  "Google E-Tablolar'da da aynısı var. Biçim menüsünden Koşullu biçimlendirme, sonra Renk skalası.",
    "07_mistake": "En sık yapılan hata şu: toplam satırını da seçmek. Yeşili toplamlar kapar, en iyi ay bile sarı kalır.",
    "08_recap":   "Kısaca: sayıları seç, renk ölçeğini uygula, toplamı dışarıda bırak.",
    "09_outro":   "Sen hangisini kullanıyorsun, Excel mi, E-Tablolar mı? Yorumlara yaz.",
}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        out = os.path.join(HERE, "stills"); os.makedirs(out, exist_ok=True)
        stills(SCENES, out, fracs=(0.0, 0.5, 0.95))
        print(sum(D for *_, D in SCENES))
        sys.exit()
    key = f"{DATE}-{SLUG}"
    narrator = voice.pick_voice(key)                           # female/male rotation
    length = voice.pick_length(key)                            # every Reel long since 2026-11-30
    voice.request(HERE, VO, narrator)                          # lines -> vo/*.mp3 (directly, or via the GitHub workflow)
    SCENES = voice.fit_scenes(SCENES, VO, voice=narrator, max_total=voice.MAX_TOTAL[length])
    starts, total = scene_starts(SCENES)
    work = os.path.join(HERE, "work"); os.makedirs(work, exist_ok=True)
    music, audio = os.path.join(work, "music.wav"), os.path.join(work, "audio.wav")
    style, seed = music_styles.pick_style(key)
    D = dict((n, d) for n, _, d in SCENES)
    music_upbeat.make_track(total, cuts=starts[1:], out_wav=music, style=style, seed=seed,
                            impacts=[0.0, T_DONE, starts[4] + 0.38 * D["05_read"], starts[6] + 0.62 * D["07_mistake"]])
    vt = voice.track(SCENES, VO, voice=narrator)
    lufs, peak = voice.mix(music, vt, audio)
    for (name, _, Dn), (a, b) in zip(SCENES, vt[1]): print(f"{name}: scene {Dn:.1f} s, voice {a:.2f}-{b:.2f}")
    print(f"{length}, total {total:.1f} s, {lufs:.1f} LUFS, peak {peak:.1f} dB, voice {narrator}, music {style}")
    render_all(SCENES, work, os.path.join(HERE, f"{SLUG}.mp4"), audio)
    sc_hook(2.0, D_HOOK).convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)
