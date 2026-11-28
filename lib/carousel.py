"""@cellbycell1 carousel slides: 1080x1350 (4:5) JPEGs in the brand look, for Instagram carousel posts.

A carousel is a list of slides:  cover(...)  ->  3-6 x tip(...)  ->  last(...).
Build them, then save(slides, outdir) writes 01.jpg, 02.jpg, ... (JPEG, RGB, well under the 8 MB limit).
Worked example: tools/carousel_demo.py. Rules: STYLE.md "Carousels".
"""
import os
from engine import F, needs_sym, NAVY, NAVY2, AMBER, WHITE, MUTED, GREEN, fit_font
from PIL import Image, ImageDraw

CW, CH = 1080, 1350
GRID = (28, 46, 78)
SEPS = ("+", "then", "or")


def _canvas():
    im = Image.new("RGB", (CW, CH), NAVY)
    d = ImageDraw.Draw(im)
    for x in range(0, CW, 120): d.line([(x, 0), (x, CH)], fill=GRID, width=2)
    for y in range(0, CH, 60): d.line([(0, y), (CW, y)], fill=GRID, width=2)
    return im, d


def _pill(d, cx, cy, s, bg, fg=NAVY, size=38):
    f = F("Bold", size); w = f.getlength(s) + size * 1.4; h = size * 1.9
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], h / 2, fill=bg)
    d.text((cx, cy), s, font=f, fill=fg, anchor="mm")


def _wrap(text, font, max_w):
    out, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if font.getlength(trial) <= max_w or not line: line = trial
        else: out.append(line); line = word
    if line: out.append(line)
    return out


def _footer(d, i, n, handle):
    d.text((70, CH - 70), handle, font=F("Bold", 34), fill=MUTED, anchor="lm")
    if n:
        r, gap = 9, 34
        x0 = CW - 70 - (n - 1) * gap
        for k in range(n):
            d.ellipse([x0 + k * gap - r, CH - 70 - r, x0 + k * gap + r, CH - 70 + r], fill=AMBER if k == i else NAVY2)


def _keys_width(keys, size):
    f, fs = F("Bold", size), F("Medium", int(size * 0.78))
    return sum((fs.getlength(k) + size * 0.7) if k in SEPS else max(size * 2.0, f.getlength(k) + size * 1.4) for k in keys)


def keys_row(d, keys, cy, size=52, cx=CW / 2, max_w=CW - 140):
    """Static keycaps, e.g. ["Ctrl", "+", "Shift", "+", "V"]; "+", "then" and "or" are plain separators."""
    while _keys_width(keys, size) > max_w and size > 30: size -= 2
    f, fs = F("Bold", size), F("Medium", int(size * 0.78))
    ch = size * 2.0
    x = cx - _keys_width(keys, size) / 2
    for k in keys:
        if k in SEPS:
            w = fs.getlength(k) + size * 0.7
            d.text((x + w / 2, cy + 4), k, font=fs, fill=MUTED, anchor="mm")
        else:
            w = max(ch, f.getlength(k) + size * 1.4)
            d.rounded_rectangle([x, cy - ch / 2 + 12, x + w, cy + ch / 2 + 12], 18, fill=(150, 104, 10))
            d.rounded_rectangle([x, cy - ch / 2, x + w, cy + ch / 2], 18, fill=AMBER)
            d.text((x + w / 2, cy), k, font=F("Sym", int(size * 1.15)) if needs_sym(k) else f, fill=NAVY, anchor="mm")
        x += w


def cover(title_lines, kicker, n_slides, handle="@cellbycell1", sub=None):
    """Slide 1. title_lines: 2-3 short lines (max ~14 characters each), kicker: pill like "CHEAT SHEET"."""
    im, d = _canvas()
    _pill(d, CW / 2, 250, kicker, AMBER)
    size = min(fit_font("Bold", l, CW - 140, 170, 80).size for l in title_lines)
    f = F("Bold", size); lh = int(size * 1.12)
    y = 620 - lh * (len(title_lines) - 1) / 2
    for i, l in enumerate(title_lines):
        d.text((CW / 2, y + i * lh), l, font=f, fill=AMBER if i == len(title_lines) - 1 else WHITE, anchor="mm")
    if sub:
        d.text((CW / 2, y + len(title_lines) * lh + 10), sub, font=F("Medium", 44), fill=MUTED, anchor="mm")
    d.rounded_rectangle([CW / 2 - 210, 1060, CW / 2 + 210, 1160], 50, fill=NAVY2)
    d.text((CW / 2 - 24, 1110), "Swipe", font=F("Bold", 46), fill=WHITE, anchor="mm")
    d.text((CW / 2 + 96, 1108), "→", font=F("Sym", 54), fill=AMBER, anchor="mm")
    _footer(d, 0, n_slides, handle)
    return im


def tip(i, n_slides, number, title, rows, note=None, handle="@cellbycell1"):
    """One tip per slide. number: "1/5". rows: list of (label, keys_or_text): a list is drawn as keycaps,
    a string as a mono formula line. note: one short "works in" / heads-up line."""
    im, d = _canvas()
    _pill(d, 150, 170, number, AMBER, size=40)
    ft = fit_font("Bold", title, CW - 140, 96, 54)
    lines = _wrap(title, ft, CW - 140)[:2]
    for k, l in enumerate(lines):
        d.text((70, 310 + k * int(ft.size * 1.15)), l, font=ft, fill=WHITE, anchor="lm")
    top = 310 + len(lines) * int(ft.size * 1.15) + 40
    bottom = CH - 250 if note else CH - 170
    slot = (bottom - top) / max(1, len(rows))
    for k, (label, val) in enumerate(rows):
        y0 = top + k * slot
        d.rounded_rectangle([70, y0 + 10, CW - 70, y0 + slot - 10], 36, fill=NAVY2)
        d.text((CW / 2, y0 + slot * 0.27), label, font=F("Medium", 40), fill=MUTED, anchor="mm")
        if isinstance(val, (list, tuple)):
            keys_row(d, list(val), y0 + slot * 0.62, size=52 if slot > 300 else 44, max_w=CW - 220)
        else:
            fm = F("Mono", 48)
            while fm.getlength(val) > CW - 220 and fm.size > 28: fm = F("Mono", fm.size - 2)
            d.text((CW / 2, y0 + slot * 0.62), val, font=fm, fill=AMBER, anchor="mm")
    if note:
        fn = F("Medium", 36)
        for k, l in enumerate(_wrap(note, fn, CW - 160)[:2]):
            d.text((CW / 2, CH - 215 + k * 46), l, font=fn, fill=MUTED, anchor="mm")
    _footer(d, i, n_slides, handle)
    return im


def last(n_slides, question, handle="@cellbycell1", line1="Save this", line2="for your next spreadsheet"):
    """Final slide: save prompt, follow pill and the same either/or question as the caption."""
    im, d = _canvas()
    fq = fit_font("Bold", question, CW - 160, 80, 46)
    d.text((CW / 2, 250), question, font=fq, fill=WHITE, anchor="mm")
    d.text((CW / 2, 250 + fq.size * 0.5 + 44), "Answer in the comments", font=F("Medium", 40), fill=AMBER, anchor="mm")
    d.rounded_rectangle([70, 440, CW - 70, 1000], 56, fill=AMBER)
    bx, by = CW / 2, 570
    d.polygon([(bx - 48, by - 70), (bx + 48, by - 70), (bx + 48, by + 70), (bx, by + 30), (bx - 48, by + 70)], fill=NAVY)
    d.text((CW / 2, 740), line1, font=F("Bold", 84), fill=NAVY, anchor="mm")
    d.text((CW / 2, 840), line2, font=fit_font("Bold", line2, CW - 240, 60, 40), fill=NAVY, anchor="mm")
    d.rounded_rectangle([CW / 2 - 320, 1070, CW / 2 + 320, 1180], 55, fill=NAVY2)
    d.text((CW / 2, 1125), f"Follow {handle}", font=F("Bold", 46), fill=WHITE, anchor="mm")
    _footer(d, n_slides - 1, n_slides, "")
    return im


def save(slides, outdir):
    """Write 01.jpg, 02.jpg, ... and return the file paths (order = carousel order)."""
    os.makedirs(outdir, exist_ok=True)
    paths = []
    for k, im in enumerate(slides):
        p = os.path.join(outdir, f"{k + 1:02d}.jpg")
        im.convert("RGB").save(p, "JPEG", quality=92, optimize=True)
        paths.append(p)
    return paths
