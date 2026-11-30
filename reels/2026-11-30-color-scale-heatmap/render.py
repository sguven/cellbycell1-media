"""Reel: Tabloyu ısı haritasına çevir (visual, cold_open, short). First Turkish Reel: reference for the Turkish pipeline.

Excel TR (support.microsoft.com/tr-tr, "Excel'de bilgileri vurgulamak için koşullu biçimlendirme kullanma"):
Giriş sekmesi > Koşullu Biçimlendirme > Renk Ölçekleri > bir ölçek seç. Default green-yellow-red scale: lowest value red
(F8696B), 50th percentile yellow (FFEB84), highest value green (63BE7B), linear in between.
Google E-Tablolar (support.google.com/drive/answer/78413?hl=tr): Biçim > Koşullu biçimlendirme > "Renk skalası" sekmesi.
Every color on screen is computed from the table with scale_color() below.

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

HEAD = ["Ay", "Ankara", "İzmir", "Bursa"]
ROWS = [("Ocak", 42, 61, 18), ("Şubat", 55, 48, 23), ("Mart", 71, 39, 35), ("Nisan", 64, 80, 12), ("Mayıs", 93, 57, 46)]
VALS = [v for r in ROWS for v in r[1:]]
LO, MID, HI = min(VALS), statistics.median(VALS), max(VALS)
assert (LO, MID, HI) == (12, 48, 93)

def scale_color(v):
    """3-color scale: min red, median (50th percentile) yellow, max green, linear in between."""
    a, b, p = (RED_S, YEL_S, (v - LO) / (MID - LO)) if v <= MID else (YEL_S, GRN_S, (v - MID) / (HI - MID))
    return tuple(round(a[i] + (b[i] - a[i]) * p) for i in range(3))

assert scale_color(LO) == RED_S and scale_color(HI) == GRN_S and scale_color(48) == YEL_S
CELLS = [(r + 1, c + 1) for r in range(len(ROWS)) for c in range(3)]          # sheet coordinates of the numbers
DATA = [HEAD] + [[m] + [str(v) for v in vs] for m, *vs in ROWS]
BEST = next(rc for rc in CELLS if ROWS[rc[0] - 1][rc[1]] == HI)                # Mayıs / Ankara = 93
WORST = next(rc for rc in CELLS if ROWS[rc[0] - 1][rc[1]] == LO)               # Nisan / Bursa = 12
INKD = (30, 40, 60)

def heat(t, t0, gap=0.035):
    """Cells colored one by one from t0 (reading order)."""
    return {rc: scale_color(ROWS[rc[0] - 1][rc[1]]) for i, rc in enumerate(CELLS) if t >= t0 + i * gap}

# ---------- 1. hook: cold_open ----------
D_HOOK = 2.4
T_DONE = 0.10 + len(CELLS) * 0.035

def sc_hook(t, D):
    base = screen_bg()
    s = big_sheet([r[:] for r in DATA], [9, 10, 10, 10], y=400, row_h=138)
    s.draw(base, font_size=52, fills=heat(t, 0.10), text_cols={rc: INKD for rc in CELLS})
    if t >= T_DONE:
        s.outline(base, s.cell_box(*BEST), GREEN, width=9); s.outline(base, s.cell_box(*WORST), RED, width=9)
    sticker(base, ["Rakam yığını mı?", "Isı haritası yap"], 1440, t, 0.35, size=66)
    fr = camera(base, t, 0.0, 1.1, 1.10, 1.0, focus=(0.5, 0.42))
    return shake_bg(fr, t, T_DONE, 0.25, 12)

# ---------- 2. the fix: menu path in Excel ----------
def small_sheet(base, t, t0, y, a=1.0):
    s = Sheet(0, y, [210, 200, 200, 200], [r[:] for r in DATA[:4]], row_h=96)
    s.x = (W - s.width()) // 2
    cells = [rc for rc in CELLS if rc[0] <= 3]
    fills = {rc: scale_color(ROWS[rc[0] - 1][rc[1]]) for i, rc in enumerate(cells) if t >= t0 + i * 0.07}
    s.draw(base, font_size=44, a=a, fills=fills, text_cols={rc: INKD for rc in cells})
    return s

def sc_fix(t, D):
    base = background()
    label_card(base, t, 0.0, "EXCEL", GREEN, "3 tıkla ısı haritası", y=290)
    d = ImageDraw.Draw(base)
    for i, (txt, col) in enumerate([("1  Giriş", NAVY2), ("2  Koşullu Biçimlendirme", NAVY2), ("3  Renk Ölçekleri", AMBER)]):
        t0 = 0.3 + i * 0.24 * D; a = ease(seg(t, t0, t0 + 0.25))
        if a > 0:
            y = 640 + i * 140 + (1 - a) * 24
            d.rounded_rectangle([110, y - 56, W - 110, y + 56], 30, fill=rgba(col, a))
            d.text((W / 2, y), txt, font=F("Bold", 52), fill=rgba(NAVY if col == AMBER else WHITE, a), anchor="mm")
    s = small_sheet(base, t, 0.76 * D, 1090, a=ease(seg(t, 0.2, 0.6)))
    if t >= 0.5: s.outline(base, [s.cell_box(1, 1)[0], s.cell_box(1, 1)[1], s.cell_box(3, 3)[2], s.cell_box(3, 3)[3]], AMBER, width=6)
    return shake(base, t, 0.76 * D, 0.2, 10)

# ---------- 3. the result: what the colors say ----------
def sc_result(t, D):
    base = background()
    label_card(base, t, 0.0, "SONUÇ", AMBER, "Renkler konuşuyor", y=290)
    s = Sheet(0, 600, [210, 200, 200, 200], [r[:] for r in DATA], row_h=100)
    s.x = (W - s.width()) // 2
    s.draw(base, font_size=44, fills={rc: scale_color(ROWS[rc[0] - 1][rc[1]]) for rc in CELLS}, text_cols={rc: INKD for rc in CELLS})
    tb, tw = 0.12 * D, 0.42 * D                      # land with "en yüksek" / "en düşük" in the spoken line
    if t >= tb: s.outline(base, s.cell_box(*BEST), GREEN, width=9)
    if t >= tw: s.outline(base, s.cell_box(*WORST), RED, width=9)
    value_row(base, t, tb, 1330, f"En yüksek: {ROWS[BEST[0] - 1][0]}, {HEAD[BEST[1]]} ({HI})", ok=True, size=44)
    value_row(base, t, tw, 1470, f"En düşük: {ROWS[WORST[0] - 1][0]}, {HEAD[WORST[1]]} ({LO})", ok=False, size=44)
    if t >= 0.72 * D:                                # third beat: the whole worst column pulses
        s.outline(base, s.col_box(WORST[1]), RED, width=6, a=ease(seg(t, 0.72 * D, 0.72 * D + 0.3)))
    fr = shake(base, t, tb, 0.2, 10)
    return shake(fr, t, tw, 0.2, 10)

# ---------- 4. Google E-Tablolar ----------
def sc_sheets(t, D):
    base = background()
    label_card(base, t, 0.0, "GOOGLE E-TABLOLAR", BLUE, "Orada da var", y=290)
    d = ImageDraw.Draw(base)
    for i, (txt, col) in enumerate([("1  Biçim", NAVY2), ("2  Koşullu biçimlendirme", NAVY2), ("3  Renk skalası", AMBER)]):
        t0 = 0.3 + i * 0.22 * D; a = ease(seg(t, t0, t0 + 0.25))
        if a > 0:
            y = 680 + i * 140 + (1 - a) * 24
            d.rounded_rectangle([110, y - 56, W - 110, y + 56], 30, fill=rgba(col, a))
            d.text((W / 2, y), txt, font=F("Bold", 52), fill=rgba(NAVY if col == AMBER else WHITE, a), anchor="mm")
    info_rows(base, t, 0.75 * D, [("İkisinde de aynı sonuç", True)], y0=1200, step=160, size=42)
    return base

QUESTION = "Excel mi, E-Tablolar mı?"
def sc_outro(t, D):
    return loop_back(outro(t, question=QUESTION), sc_hook(0.0, D_HOOK), t, D, dur=0.35)

SCENES = [
    ("01_hook", sc_hook, D_HOOK),
    ("02_fix", sc_fix, 3.6),
    ("03_result", sc_result, 3.2),
    ("04_sheets", sc_sheets, 3.2),
    ("05_outro", sc_outro, 3.0),
]

# scene name -> what the voice says (spoken Turkish, not the on-screen text word for word)
VO = {
    "01_hook":   "Bu rakam yığınını ısı haritasına çevir.",
    "02_fix":    "Sayıları seç. Giriş, Koşullu Biçimlendirme, Renk Ölçekleri.",
    "03_result": "En yüksek yeşil, en düşük kırmızı. Sorun ortada.",
    "04_sheets": "Google E-Tablolar'da Biçim menüsünden Renk skalası'nı seç.",
    "05_outro":  "Excel mi, E-Tablolar mı? Yorumlara yaz.",
}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        out = os.path.join(HERE, "stills"); os.makedirs(out, exist_ok=True)
        stills(SCENES, out, fracs=(0.0, 0.5, 0.95))
        print(sum(D for *_, D in SCENES))
        sys.exit()
    key = f"{DATE}-{SLUG}"
    sample = None
    narrator = sample or voice.pick_voice(key)                 # female/male rotation
    length = voice.pick_length(key)                            # short/long rotation
    voice.request(HERE, VO, narrator)                          # lines -> vo/*.mp3 (directly, or via the GitHub workflow)
    SCENES = voice.fit_scenes(SCENES, VO, voice=narrator, max_total=voice.MAX_TOTAL[length])
    starts, total = scene_starts(SCENES)
    work = os.path.join(HERE, "work"); os.makedirs(work, exist_ok=True)
    music, audio = os.path.join(work, "music.wav"), os.path.join(work, "audio.wav")
    style, seed = music_styles.pick_style(key)
    music_upbeat.make_track(total, cuts=starts[1:], out_wav=music, style=style, seed=seed,
                            impacts=[0.0, T_DONE, starts[1] + 0.76 * SCENES[1][2], starts[2] + 0.12 * SCENES[2][2], starts[2] + 0.42 * SCENES[2][2]])
    vt = voice.track(SCENES, VO, voice=narrator)
    lufs, peak = voice.mix(music, vt, audio)
    for (name, _, D), (a, b) in zip(SCENES, vt[1]): print(f"{name}: scene {D:.1f} s, voice {a:.2f}-{b:.2f}")
    print(f"{length}, total {total:.1f} s, {lufs:.1f} LUFS, peak {peak:.1f} dB, voice {narrator}, music {style}")
    out = os.path.join(HERE, f"{SLUG}.mp4") if not sample else os.path.join(work, f"{SLUG}-{sample}.mp4")
    render_all(SCENES, work, out, audio)
    if not sample: sc_hook(2.0, D_HOOK).convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)
