"""Reel: Formülü binlerce satıra anında doldur (shortcut, chat_open, long + calm).

Sources (checked 2026-12-02):
- Excel TR, "Excel'de klavye kısayolları" (support.microsoft.com/tr-TR/Accessibility/excel/keyboard-shortcuts-in-excel):
  Ctrl+D = "Aşağı Doldur": copies the top cell of the selection into the cells below.
- Excel TR, "Excel'de bir yüzde oranıyla çarpma" (support.microsoft.com/tr-tr/Excel/multiply-by-a-percentage-in-excel):
  double-click the small green square at the bottom-right of the cell ("doldurma tutamacı") to copy the formula down
  the column.
- Google E-Tablolar, "Google E-Tablolar için klavye kısayolları" (support.google.com/docs/answer/181110?hl=tr):
  "Aşağı doldur" Ctrl + d (PC), Cmd + d (Mac). We do not claim anything about the fill handle in E-Tablolar.
- Pitfall: the double-click fills only as far as the neighbouring column has data, so a blank cell there stops it
  (Microsoft Tech Community / MrExcel threads). Fix: select down to the last row, then Ctrl+D.
Formula =B2*C2 (no function names, same in Turkish Excel and E-Tablolar). All amounts computed below.

python3 render.py stills   -> preview frames in ./stills
python3 render.py          -> fill-down.mp4 + cover.jpg
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
from engine import *
from hooks import *
from PIL import Image, ImageDraw
import music_upbeat, music_styles, voice

SLUG = "fill-down"
DATE = "2026-12-02"

ROWS = [("Kalem", 25, 12), ("Defter", 40, 35), ("Silgi", 60, 8), ("Cetvel", 15, 22), ("Makas", 10, 45), ("Boya", 30, 18)]
LAST = ("Dosya", 20, 15)                                   # hook: row 10001

def tl(n): return f"{n:,}".replace(",", ".")              # Turkish thousands separator
TOT = [a * p for _, a, p in ROWS]
assert TOT == [300, 1400, 480, 330, 450, 540]
GAP = 3                                                    # data index of the row whose Fiyat is blank (Cetvel, sheet row 5)
TOT_GAP = [a * (0 if i == GAP else p) for i, (_, a, p) in enumerate(ROWS)]   # Excel treats the blank as 0
assert TOT_GAP == [300, 1400, 480, 0, 450, 540]
STOP = GAP                                                 # double-click fills while column C is filled: rows 1..GAP

HEAD = ["Ürün", "Adet", "Fiyat", "Tutar"]
CW = (250, 190, 190, 240)
F_TR = "=B2*C2"
FCOL = [("B2", (52, 120, 220)), ("C2", (150, 80, 200))]

def data(upto=0, gap=False, tots=None):
    tots = tots or TOT
    rows = [HEAD]
    for i, (n, a, p) in enumerate(ROWS):
        rows.append([n, str(a), "" if gap and i == GAP else f"{p} ₺", tl(tots[i]) + " ₺" if i < upto else ""])
    return rows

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

def sheet_at(y, rows, row_h=96):
    s = Sheet(0, y, list(CW), rows, row_h=row_h)
    s.x = (W - s.width()) // 2
    return s

def bar(base, y, text, t=None, t0=0.0, cps=10, a=1.0):
    w = 700
    formula_bar(base, (W - w) // 2, y, w, text, t=t, t0=t0, cps=cps, colors=FCOL, size=56, a=a)

def handle_sq(base, s, r, a=1.0, pulse=0.0):
    """The fill handle: small green square on the bottom-right corner of cell (r, 3)."""
    b = s.cell_box(r, 3); k = 13 + 5 * pulse
    d = ImageDraw.Draw(base)
    d.rectangle([b[2] - k, b[3] - k, b[2] + k, b[3] + k], fill=rgba(WHITE, a))
    d.rectangle([b[2] - k + 4, b[3] - k + 4, b[2] + k - 4, b[3] + k - 4], fill=rgba((16, 124, 65), a))

def cross_cursor(base, x, y, click=0.0, click2=0.0):
    """Thin black plus cursor (what the pointer turns into over the fill handle) + double-click rings."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for c in (click, click2):
        if 0 < c < 1:
            r = 16 + 60 * ease(c)
            d.ellipse([x - r, y - r, x + r, y + r], outline=rgba(AMBER, 1 - c), width=7)
    L = 30
    d.line([(x - L, y), (x + L, y)], fill=WHITE + (255,), width=12); d.line([(x, y - L), (x, y + L)], fill=WHITE + (255,), width=12)
    d.line([(x - L + 2, y), (x + L - 2, y)], fill=NAVY + (255,), width=6); d.line([(x, y - L + 2), (x, y + L - 2)], fill=NAVY + (255,), width=6)
    base.alpha_composite(lay)

def note(base, t, t0, y, s, col=MUTED, size=44):
    a = ease(seg(t, t0, t0 + 0.3))
    if a > 0: ImageDraw.Draw(base).text((W / 2, y), s, font=F("Medium", size), fill=rgba(col, a), anchor="mm")

FILL_T = {}
def fill_count(t, t0, t1, n):
    """How many rows have been filled at time t (staggered so a new row lands every few frames)."""
    return int(round(clamp(seg(t, t0, t1)) * n))

# ---------- 1. hook: chat_open ----------
D_HOOK = 3.0
T_FILL = 1.15

def sc_hook(t, D):
    base = screen_bg()
    yb = chat_bubble(base, "10.000 satıra tutar lazım. Acil!", 290, t, -0.3, who="Müdür")
    typing_dots(base, yb + 30, t, 0.0, 0.7)
    chat_bubble(base, "5 saniye ver.", yb + 30, t, 0.7, side="right")
    labels = ["1", "2", "3", "4", "5", "⋮", "10001"]
    vis = ROWS[:4] + [LAST]
    k = fill_count(t, T_FILL, T_FILL + 0.6, 6)
    rows = [HEAD] + [[n, str(a), f"{p} ₺", tl(a * p) + " ₺" if i < k else ""] for i, (n, a, p) in enumerate(vis[:4])]
    rows += [["", "", "", ""], [LAST[0], str(LAST[1]), f"{LAST[2]} ₺", tl(LAST[1] * LAST[2]) + " ₺" if k >= 6 else ""]]
    p = ease(seg(t, 0.0, 0.5))
    s = big_sheet(rows, [9, 7, 7, 9], y=700 + int((1 - p) * 90), row_h=108)
    s.row_labels = labels
    fills = {(r, 3): (214, 240, 222) for r in range(1, 7) if r != 5 and (r if r < 5 else 6) <= k}
    s.draw(base, font_size=46, fills=fills)
    if t >= T_FILL: s.outline(base, s.col_box(3), AMBER, width=8)
    if t >= T_FILL + 0.7:
        b = s.cell_box(5, 0); result_chip(base, W / 2, (b[1] + b[3]) / 2, "10.000 satır", True, t, T_FILL + 0.7)
    fr = camera(base, t, 0.0, 1.2, 1.08, 1.0, focus=(0.5, 0.35))
    return shake_bg(fr, t, T_FILL + 0.6, 0.25, 12)

# ---------- 2. roadmap + open loop ----------
def sc_road(t, D):
    base = background(); progress(base, 0, t / D)
    label_card(base, t, 0.0, "PLAN", AMBER, "Tek formül, 3 adım", y=LY)
    info_rows(base, t, 0.2 * D, [("1. Formülü yaz", None), ("2. Köşeye çift tıkla", None), ("3. Seç, Ctrl + D", None)],
              y0=720, step=150, gap=0.12 * D, size=50)
    a = ease(seg(t, 0.68 * D, 0.68 * D + 0.35))
    if a > 0:
        d = ImageDraw.Draw(base)
        d.rounded_rectangle([140, 1250, W - 140, 1370], 40, fill=rgba(RED, a))
        d.text((W / 2, 1310), "+ EN SIK YAPILAN HATA", font=F("Bold", 50), fill=rgba(WHITE, a), anchor="mm")
    return shake(base, t, 0.68 * D, 0.2, 10)

# ---------- 3. step 1: the formula ----------
def sc_formula(t, D):
    base = background(); progress(base, 1, t / D)
    label_card(base, t, 0.0, "1. ADIM / 3", AMBER, "D2'ye yaz", y=LY)
    bar(base, 560, F_TR, t=t, t0=0.15 * D, cps=8)
    up = 1 if t >= 0.55 * D else 0
    s = sheet_at(740, data(up))
    s.draw(base, font_size=42, fills={(1, 3): (214, 240, 222)} if up else None)
    s.outline(base, s.cell_box(1, 3), AMBER, width=8)
    if t >= 0.3 * D:
        s.outline(base, s.cell_box(1, 1), (52, 120, 220), width=6, a=ease(seg(t, 0.3 * D, 0.4 * D)))
        s.outline(base, s.cell_box(1, 2), (150, 80, 200), width=6, a=ease(seg(t, 0.38 * D, 0.48 * D)))
    result_chip(base, W / 2, 1530, f"Kalem: {TOT[0]} ₺", True, t, 0.72 * D)
    return shake(base, t, 0.55 * D, 0.2, 10)

# ---------- 4. step 2: double-click the fill handle ----------
def sc_handle(t, D):
    base = background(); progress(base, 2, t / D)
    label_card(base, t, 0.0, "2. ADIM / 3", GREEN, "Köşeye çift tıkla", y=LY)
    tc = 0.5 * D
    k = 1 + fill_count(t, tc + 0.1, tc + 0.1 + 0.25 * D, len(ROWS) - 1)
    s = sheet_at(560, data(k))
    s.draw(base, font_size=42, fills={(r, 3): (214, 240, 222) for r in range(1, k + 1)})
    b0, b1 = s.cell_box(1, 3), s.cell_box(k, 3)
    s.outline(base, [b0[0], b0[1], b1[2], b1[3]], AMBER, width=8)
    if t < tc + 0.1:
        handle_sq(base, s, 1, pulse=0.5 + 0.5 * math.sin(t * 8) if t > 0.15 * D else 0.0)
    hx, hy = b0[2], b0[3]
    p = ease_io(seg(t, 0.2 * D, 0.42 * D))
    x, y = 300 + (hx - 300) * p, 1500 + (hy - 1500) * p
    if t < 0.42 * D: pointer(base, x, y)
    elif t < tc + 0.9:
        cross_cursor(base, hx, hy, click=seg(t, tc, tc + 0.35), click2=seg(t, tc + 0.18, tc + 0.53))
    pill(ImageDraw.Draw(base), W / 2, 1370, "Doldurma tutamacı", NAVY2, size=40, a=ease(seg(t, 0.25 * D, 0.35 * D)))
    if t >= 0.8 * D: result_chip(base, W / 2, 1490, "Tablonun sonuna kadar", True, t, 0.8 * D)
    return shake(base, t, tc, 0.2, 10)

# ---------- 5. step 3: select + Ctrl+D ----------
def sc_ctrld(t, D):
    base = background(); progress(base, 3, t / D)
    label_card(base, t, 0.0, "3. ADIM / 3", AMBER, "Seç, Ctrl + D", y=LY)
    sel = 1 + fill_count(t, 0.12 * D, 0.38 * D, len(ROWS) - 1)
    tp = 0.5 * D
    done = t >= tp + 0.25
    s = sheet_at(560, data(len(ROWS) if done else 1))
    fills = {(r, 3): (255, 236, 196) for r in range(2, sel + 1)}
    if done: fills = {(r, 3): (214, 240, 222) for r in range(1, len(ROWS) + 1)}
    s.draw(base, font_size=42, fills=fills)
    b0, b1 = s.cell_box(1, 3), s.cell_box(sel, 3)
    s.outline(base, [b0[0], b0[1], b1[2], b1[3]], AMBER, width=8)
    keycaps(base, t, tp - 0.22, ["Ctrl", "+", "D"], 1390, size=54)
    if t >= 0.75 * D: note(base, t, 0.75 * D, 1520, "Hepsi aynı anda dolar", col=WHITE, size=46)
    return shake(base, t, tp + 0.25, 0.2, 10)

# ---------- 6. Google E-Tablolar (light canvas) ----------
def kc_light(base, t, t0, keys, cy, size=54):
    """Keycaps on the light canvas: draw a navy plate behind them so the white caps read."""
    a = ease(seg(t, t0 - 0.15, t0 + 0.1))
    if a <= 0: return
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([170, cy - 95, W - 170, cy + 105], 50, fill=rgba(NAVY, a))
    keycaps(base, t, t0, keys, cy, size=size)

def sc_sheets(t, D):
    base = screen_bg()
    sticker(base, ["Google E-Tablolar'da?"], 330, t, 0.0, size=66)
    d = ImageDraw.Draw(base)
    a1 = ease(seg(t, 0.15 * D, 0.15 * D + 0.3))
    if a1 > 0: d.text((W / 2, 620), "Windows", font=F("Bold", 50), fill=rgba(INK, a1), anchor="mm")
    kc_light(base, t, 0.2 * D, ["Ctrl", "+", "D"], 770)
    a2 = ease(seg(t, 0.5 * D, 0.5 * D + 0.3))
    if a2 > 0: d.text((W / 2, 1000), "Mac", font=F("Bold", 50), fill=rgba(INK, a2), anchor="mm")
    kc_light(base, t, 0.55 * D, ["⌘", "+", "D"], 1150)
    a3 = ease(seg(t, 0.78 * D, 0.78 * D + 0.3))
    if a3 > 0:
        d.rounded_rectangle([150, 1330, W - 150, 1450], 30, fill=rgba(WHITE, a3))
        d.text((W / 2, 1390), "Menüde adı: Aşağı doldur", font=F("Bold", 46), fill=rgba(INK, a3), anchor="mm")
    return camera(base, t, 0.0, D, 1.0, 1.04, focus=(0.5, 0.45))

# ---------- 7. the promised mistake ----------
def sc_mistake(t, D):
    base = background(); progress(base, 5, t / D)
    label_card(base, t, 0.0, "HATA", RED, "Boşlukta durur", y=LY)
    tc, tf = 0.12 * D, 0.62 * D
    fixed = t >= tf + 0.25
    k = 1 + fill_count(t, tc + 0.1, tc + 0.5, STOP - 1)
    s = sheet_at(520, data(len(ROWS) if fixed else k, gap=True, tots=TOT_GAP), row_h=92)
    fills = {(GAP + 1, 2): (252, 214, 214)}
    for r in range(1, (len(ROWS) if fixed else k) + 1): fills[(r, 3)] = (214, 240, 222)
    if not fixed and t >= 0.3 * D:
        for r in range(STOP + 1, len(ROWS) + 1): fills[(r, 3)] = (252, 214, 214)
    s.draw(base, font_size=42, fills=fills)
    s.outline(base, s.cell_box(GAP + 1, 2), RED, width=7)
    if t < tc + 0.6:
        b = s.cell_box(1, 3); cross_cursor(base, b[2], b[3], click=seg(t, tc, tc + 0.35), click2=seg(t, tc + 0.18, tc + 0.53))
    if not fixed:
        value_row(base, t, 0.3 * D, 1330, f"Çift tık {STOP + 1}. satırda durdu", ok=False, size=42)
    if t >= tf - 0.5:
        sel = len(ROWS) if t >= tf - 0.2 else STOP
        b0, b1 = s.cell_box(1, 3), s.cell_box(sel, 3)
        s.outline(base, [b0[0], b0[1], b1[2], b1[3]], AMBER, width=8)
        keycaps(base, t, tf, ["Ctrl", "+", "D"], 1330 if fixed else 1460, size=50)
    if fixed: value_row(base, t, tf + 0.6, 1480, "Aşağıya kadar seç + Ctrl+D", ok=True, size=40)
    fr = shake(base, t, 0.3 * D, 0.2, 10)
    return shake(fr, t, tf + 0.25, 0.2, 10)

# ---------- 8. recap ----------
def sc_recap(t, D):
    base = background(); progress(base, 6, t / D)
    label_card(base, t, 0.0, "ÖZET", AMBER, "Ekran görüntüsü al", y=LY)
    info_rows(base, t, 0.12 * D, [("Köşeye çift tık: en hızlı", True), ("Seç + Ctrl+D: her yerde", True),
                                  ("Yan sütunda boşluk: dikkat", False)],
              y0=700, step=160, gap=0.18 * D, size=44)
    return base

QUESTION = "Çift tık mı, Ctrl+D mi?"
def sc_outro(t, D):
    return loop_back(outro(t, question=QUESTION), sc_hook(0.0, D_HOOK), t, D, dur=0.35)

SCENES = [
    ("01_hook", sc_hook, D_HOOK),
    ("02_road", sc_road, 4.0),
    ("03_formula", sc_formula, 4.5),
    ("04_handle", sc_handle, 5.0),
    ("05_ctrld", sc_ctrld, 4.5),
    ("06_sheets", sc_sheets, 4.0),
    ("07_mistake", sc_mistake, 6.0),
    ("08_recap", sc_recap, 4.0),
    ("09_outro", sc_outro, 3.5),
]

# natural and plain (STYLE.md "Konuşma metni: doğal ve sade")
VO = {
    "01_hook":    "On bin satır mı? Beş saniye yeter.",
    "02_road":    "Üç adımda yapıyoruz. Sonda da sık yapılan bir hatayı göstereceğim.",
    "03_formula": "Önce ilk satıra formülü yaz. Adetle fiyatı çarp. Kalem üç yüz lira çıktı.",
    "04_handle":  "Hücrenin sağ alt köşesinde küçük bir kare var. Ona çift tıkla. Formül tablonun sonuna kadar iner.",
    "05_ctrld":   "İkinci yol da var. Doldurmak istediğin hücreleri seç, Kontrol D'ye bas.",
    "06_sheets":  "Google E-Tablolar'da da Kontrol D çalışır. Mac'te Command D'ye bas.",
    "07_mistake": "Yan sütunda boş bir hücre varsa çift tık orada durur. Alt satırlar boş kalır. O zaman aşağıya kadar seç, Kontrol D'ye bas.",
    "08_recap":   "Kısacası: hızlı yol çift tık. Boşluk varsa seç ve Kontrol D.",
    "09_outro":   "Sen hangisini kullanıyorsun, çift tık mı, Kontrol D mi? Yorumlara yaz.",
}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        out = os.path.join(HERE, "stills"); os.makedirs(out, exist_ok=True)
        stills(SCENES, out, fracs=(0.0, 0.3, 0.6, 0.95))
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
                            impacts=[0.0, T_FILL + 0.6, starts[3] + 0.5 * D["04_handle"], starts[6] + 0.62 * D["07_mistake"] + 0.25])
    vt = voice.track(SCENES, VO, voice=narrator)
    lufs, peak = voice.mix(music, vt, audio)
    for (name, _, Dn), (a, b) in zip(SCENES, vt[1]): print(f"{name}: scene {Dn:.1f} s, voice {a:.2f}-{b:.2f}")
    print(f"{length}, total {total:.1f} s, {lufs:.1f} LUFS, peak {peak:.1f} dB, voice {narrator}, music {style}")
    render_all(SCENES, work, os.path.join(HERE, f"{SLUG}.mp4"), audio)
    sc_hook(2.4, D_HOOK).convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)
