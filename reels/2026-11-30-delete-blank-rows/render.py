"""Reel: Boş satırları tek seferde sil (cleaning, cold_open, long + calm). Second Reel of 2026-11-30 (owner asked for
one more that day).

Excel TR (support.microsoft.com/tr-tr/excel/find-and-select-cells-that-meet-specific-conditions-in-excel): Giriş >
Git (CTRL+G) > Özel > blank cells option (Microsoft's page says "Boş olanlar", older UIs and blogs say "Boşluklar", so
the Reel describes it as "boş hücreler" instead of quoting a label). Then right click > Sil > Tüm satır.
Google E-Tablolar (support.google.com/docs/answer/3540681?hl=tr): Veri > Filtre oluştur, Değerlere göre filtrele,
Filtreyi kaldır.
The mistake: selecting the whole table. A row with a single empty cell (Zeynep, no Tutar yet) gets its blank cell
selected too, and "Tüm satır" deletes Zeynep. Selecting one always-filled column (Ad) only finds fully blank rows.

python3 render.py stills   -> preview frames in ./stills
python3 render.py          -> delete-blank-rows.mp4 + cover.jpg
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
from engine import *
from hooks import *
from PIL import Image, ImageDraw
import music_upbeat, music_styles, voice

SLUG = "delete-blank-rows"
DATE = "2026-11-30"
PINK = (252, 214, 214)

HEAD = ["Ad", "Şehir", "Tutar"]
ROWS = [["Ayşe", "Ankara", "120"], ["", "", ""], ["Mehmet", "İzmir", "85"], ["Zeynep", "Bursa", ""],
        ["", "", ""], ["Can", "Antalya", "240"], ["", "", ""], ["Elif", "Konya", "60"]]
DATA = [HEAD] + ROWS
BLANK = [i + 1 for i, r in enumerate(ROWS) if not any(r)]                      # fully blank rows
assert BLANK == [2, 5, 7]
GAPS = [(i + 1, c) for i, r in enumerate(ROWS) for c in range(3) if not r[c]]   # every empty cell (whole table selected)
PARTIAL = sorted({r for r, _ in GAPS} - set(BLANK))                             # rows with only some cells empty
assert PARTIAL == [4]                                                           # Zeynep
CLEAN = [HEAD] + [r for r in ROWS if any(r)]
assert [r[0] for r in CLEAN[1:]] == ["Ayşe", "Mehmet", "Zeynep", "Can", "Elif"]
WRONG = [HEAD] + [r for i, r in enumerate(ROWS) if i + 1 not in {g for g, _ in GAPS}]
assert "Zeynep" not in [r[0] for r in WRONG]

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

def sheet_at(y, rows, row_h=84, cw=(240, 240, 200)):
    s = Sheet(0, y, list(cw), [r[:] for r in rows], row_h=row_h)
    s.x = (W - s.width()) // 2
    return s

def row_fill(rows, col=PINK, ncol=3): return {(r, c): col for r in rows for c in range(ncol)}

def step_pills(base, t, D, items, y0=640, step=140, t0f=0.12, gapf=0.2, size=52):
    d = ImageDraw.Draw(base)
    for i, (txt, hot) in enumerate(items):
        t0 = t0f * D + i * gapf * D; a = ease(seg(t, t0, t0 + 0.3))
        if a > 0:
            y = y0 + i * step + (1 - a) * 24
            col = AMBER if hot else NAVY2
            d.rounded_rectangle([110, y - 56, W - 110, y + 56], 30, fill=rgba(col, a))
            d.text((W / 2, y), txt, font=F("Bold", size), fill=rgba(NAVY if hot else WHITE, a), anchor="mm")

def note(base, t, t0, y, s, col=MUTED, size=44):
    a = ease(seg(t, t0, t0 + 0.3))
    if a > 0:
        ImageDraw.Draw(base).text((W / 2, y), s, font=F("Medium", size), fill=rgba(col, a), anchor="mm")

# ---------- 1. hook: cold_open ----------
D_HOOK = 2.8
T_CUT = 1.25

def sc_hook(t, D):
    base = screen_bg()
    if t < T_CUT:
        flash = 0.5 + 0.5 * math.sin(t * 14)
        s = big_sheet([r[:] for r in DATA], [10, 10, 8], y=330, row_h=118)
        s.draw(base, font_size=50, fills=row_fill(BLANK, tuple(int(255 - (255 - c) * flash) for c in RED)))
    else:
        s = big_sheet([r[:] for r in CLEAN], [10, 10, 8], y=420, row_h=130)
        s.draw(base, font_size=52)
        s.outline(base, [s.x, s.y, s.x + s.width(), s.y + s.height()], GREEN, width=9)
    sticker(base, ["Boş satırlar?", "Tek seferde sil"], 1500, t, 0.3, size=68, hot="Boş")
    fr = camera(base, t, 0.0, 1.1, 1.10, 1.0, focus=(0.5, 0.42))
    return shake_bg(fr, t, T_CUT, 0.25, 12)

# ---------- 2. roadmap + open loop ----------
def sc_road(t, D):
    base = background(); progress(base, 0, t / D)
    label_card(base, t, 0.0, "PLAN", AMBER, "3 adım, 10 saniye", y=LY)
    info_rows(base, t, 0.25 * D, [("1. Tek sütun seç", None), ("2. Boş hücreleri bul", None), ("3. Tüm satırı sil", None)],
              y0=720, step=150, gap=0.12 * D, size=50)
    a = ease(seg(t, 0.7 * D, 0.7 * D + 0.35))
    if a > 0:
        d = ImageDraw.Draw(base)
        d.rounded_rectangle([140, 1250, W - 140, 1370], 40, fill=rgba(RED, a))
        d.text((W / 2, 1310), "+ EN SIK YAPILAN HATA", font=F("Bold", 50), fill=rgba(WHITE, a), anchor="mm")
    return shake(base, t, 0.7 * D, 0.2, 10)

# ---------- 3. step 1: select one always-filled column ----------
def sc_select(t, D):
    base = background(); progress(base, 1, t / D)
    label_card(base, t, 0.0, "1. ADIM / 3", AMBER, "Ad sütununu seç", y=LY)
    s = sheet_at(560, DATA)
    s.draw(base, font_size=42)
    k = int(clamp(seg(t, 0.2 * D, 0.6 * D)) * (len(ROWS) - 1)) + 1 if t >= 0.2 * D else 0
    if k:
        b0, b1 = s.cell_box(1, 0), s.cell_box(k, 0)
        s.outline(base, [b0[0], b0[1], b1[2], b1[3]], AMBER, width=8)
    note(base, t, 0.68 * D, 1450, "Dolu satırlarda hep dolu olan sütun")
    return base

# ---------- 4. step 2: Ctrl+G > Özel > blank cells ----------
def sc_goto(t, D):
    base = background(); progress(base, 2, t / D)
    label_card(base, t, 0.0, "2. ADIM / 3", GREEN, "Boş hücreleri bul", y=LY)
    keycaps(base, t, 0.12 * D, ["Ctrl", "+", "G"], 660, size=56, gap=0.3)
    step_pills(base, t, D, [("Özel", False), ("Boş hücreleri işaretle", True), ("Tamam", False)], y0=900,
               t0f=0.32, gapf=0.17, step=150)
    return shake(base, t, 0.66 * D, 0.2, 10)

# ---------- 5. step 3: delete entire rows ----------
def sc_delete(t, D):
    base = background(); progress(base, 3, t / D)
    label_card(base, t, 0.0, "3. ADIM / 3", AMBER, "Tüm satırı sil", y=LY)
    T_GONE = 0.66 * D
    if t < T_GONE:
        s = sheet_at(500, DATA, row_h=80)
        s.draw(base, font_size=40, fills=row_fill(BLANK) if t >= 0.05 * D else None)
        for r in BLANK: s.outline(base, s.cell_box(r, 0), RED, width=6)
        menu_path(base, t, 0.18 * D, ["Sağ tık", "Sil", "Tüm satır"], 1400, size=44)
    else:
        s = sheet_at(560, CLEAN, row_h=96)
        s.draw(base, font_size=44)
        value_row(base, t, T_GONE + 0.1, 1350, "8 satır yerine 5, hepsi dolu", ok=True, size=44)
    return shake(base, t, T_GONE, 0.25, 12)

# ---------- 6. Google E-Tablolar (light canvas) ----------
def sc_sheets(t, D):
    base = screen_bg()
    sticker(base, ["Google E-Tablolar'da?"], 330, t, 0.0, size=66)
    step_pills(base, t, D, [("Veri", False), ("Filtre oluştur", False), ("Sadece boşları göster", True)], y0=620,
               t0f=0.12, gapf=0.18)
    a = ease(seg(t, 0.72 * D, 0.72 * D + 0.3))
    if a > 0:
        d = ImageDraw.Draw(base)
        d.rounded_rectangle([110, 1100, W - 110, 1250], 30, fill=rgba(WHITE, a))
        d.text((W / 2, 1175), "Satırları sil, filtreyi kaldır", font=F("Bold", 48), fill=rgba(INK, a), anchor="mm")
    return camera(base, t, 0.0, D, 1.0, 1.04, focus=(0.5, 0.45))

# ---------- 7. the promised mistake ----------
def sc_mistake(t, D):
    base = background(); progress(base, 5, t / D)
    label_card(base, t, 0.0, "HATA", RED, "Bütün tabloyu seçme", y=LY)
    T_GONE = 0.42 * D
    if t < T_GONE:
        s = sheet_at(500, DATA, row_h=80)
        fills = {g: PINK for g in GAPS} if t >= 0.12 * D else None
        s.draw(base, font_size=40, fills=fills)
        b0, b1 = s.cell_box(1, 0), s.cell_box(len(ROWS), 2)
        s.outline(base, [b0[0], b0[1], b1[2], b1[3]], RED, width=8)
        if t >= 0.22 * D: s.outline(base, s.cell_box(PARTIAL[0], 2), RED, width=8)
    else:
        s = sheet_at(560, WRONG, row_h=96)
        s.draw(base, font_size=44)
        value_row(base, t, T_GONE + 0.1, 1240, "Zeynep de silindi!", ok=False, size=46)
        value_row(base, t, 0.7 * D, 1390, "Çözüm: sadece Ad sütununu seç", ok=True, size=42)
    fr = shake(base, t, T_GONE, 0.25, 12)
    return shake(fr, t, 0.7 * D, 0.2, 10)

# ---------- 8. recap ----------
def sc_recap(t, D):
    base = background(); progress(base, 6, t / D)
    label_card(base, t, 0.0, "ÖZET", AMBER, "Ekran görüntüsü al", y=LY)
    info_rows(base, t, 0.12 * D, [("Tek sütun seç (Ad)", True), ("Ctrl+G > Özel > boşlar", True),
                                  ("Sil > Tüm satır", True)], y0=720, step=160, gap=0.16 * D, size=46)
    note(base, t, 0.7 * D, 1300, "Excel ve Google E-Tablolar", col=AMBER, size=48)
    return base

QUESTION = "Elle mi siliyordun?"
def sc_outro(t, D):
    return loop_back(outro(t, question=QUESTION), sc_hook(0.0, D_HOOK), t, D, dur=0.35)

SCENES = [
    ("01_hook", sc_hook, D_HOOK),
    ("02_road", sc_road, 4.0),
    ("03_select", sc_select, 4.0),
    ("04_goto", sc_goto, 4.5),
    ("05_delete", sc_delete, 4.5),
    ("06_sheets", sc_sheets, 4.5),
    ("07_mistake", sc_mistake, 5.0),
    ("08_recap", sc_recap, 4.0),
    ("09_outro", sc_outro, 3.5),
]

VO = {
    "01_hook":    "Boş satırlar mı? Tek seferde sil.",
    "02_road":    "Üç adımda boş satırları temizleyelim. Sona kadar kal, bir de hata göstereceğim.",
    "03_select":  "Önce her dolu satırda hep dolu olan bir sütunu seç. Burada Ad sütunu.",
    "04_goto":    "Kontrol ve G'ye bas. Özel'e tıkla, boş hücreleri işaretle, Tamam de.",
    "05_delete":  "Şimdi sağ tıkla. Sil, sonra Tüm satır. Boş satırlar bir anda gitti.",
    "06_sheets":  "Google E-Tablolar'da: Veri menüsünden filtre oluştur, sadece boşları göster, o satırları sil.",
    "07_mistake": "En sık hata: bütün tabloyu seçmek. Tek boş hücresi olan satır da gider. Zeynep silindi!",
    "08_recap":   "Kısaca: tek sütun seç, boş hücreleri bul, tüm satırı sil.",
    "09_outro":   "Boş satırları elle mi siliyordun? Yorumlara yaz.",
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
                            impacts=[0.0, T_CUT, starts[4] + 0.66 * D["05_delete"], starts[6] + 0.42 * D["07_mistake"]])
    vt = voice.track(SCENES, VO, voice=narrator)
    lufs, peak = voice.mix(music, vt, audio)
    for (name, _, Dn), (a, b) in zip(SCENES, vt[1]): print(f"{name}: scene {Dn:.1f} s, voice {a:.2f}-{b:.2f}")
    print(f"{length}, total {total:.1f} s, {lufs:.1f} LUFS, peak {peak:.1f} dB, voice {narrator}, music {style}")
    render_all(SCENES, work, os.path.join(HERE, f"{SLUG}.mp4"), audio)
    sc_hook(2.0, D_HOOK).convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)
