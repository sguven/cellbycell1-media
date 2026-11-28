"""Worked carousel example for lib/carousel.py: "5 shortcuts that save you an hour a week".

python3 tools/carousel_demo.py <outdir>   -> 01.jpg ... 07.jpg (1080x1350) + contact.jpg (all slides side by side)

Copy this file to carousels/YYYY-MM-DD-<slug>/render.py and adapt the slides. Only use tips that were already
verified for a posted Reel (see the docstring of that Reel's render.py) or verify them the same way first.
Sources for this one: the Reels of 2026-11-08 (date/time), 11-11 (Ctrl+Arrow), 11-16 (F4), 11-20 (paste values)
and 11-22 (Flash Fill).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import carousel as C
from PIL import Image

QUESTION = "Which one is new to you?"
TIPS = [
    ("Today's date, no typing",
     [("Date (Excel + Sheets)", ["Ctrl", "+", ";"]), ("Time (Excel + Sheets)", ["Ctrl", "+", "Shift", "+", ";"])],
     "A fixed value: it never changes, unlike =TODAY()."),
    ("Jump to the last row",
     [("Jump to the edge of your data", ["Ctrl", "+", "↓"]), ("Select down to the end", ["Ctrl", "+", "Shift", "+", "↓"])],
     "Excel + Sheets, any arrow key. Cmd on Mac."),
    ("Lock a cell with $",
     [("While editing a formula", ["F4"]), ("It cycles through", "$D$2  D$2  $D2  D2")],
     "Excel on Mac: Cmd+T. Sheets on Mac: Fn+F4."),
    ("Paste values only",
     [("Google Sheets", ["Ctrl", "+", "Shift", "+", "V"]), ("Excel for Windows", ["Ctrl", "+", "Alt", "+", "V", "then", "V", "then", "Enter"])],
     "Plain numbers: no formulas, no broken references."),
    ("Split names with Flash Fill",
     [("Type the first one, then press", ["Ctrl", "+", "E"]), ("Google Sheets instead", '=SPLIT(A2," ")')],
     "Flash Fill: Excel 2016+ / Microsoft 365."),
]


def build():
    n = len(TIPS) + 2
    slides = [C.cover(["5 SHORTCUTS", "THAT SAVE YOU", "AN HOUR A WEEK"], "EXCEL + SHEETS CHEAT SHEET", n)]
    for k, (title, rows, note) in enumerate(TIPS):
        slides.append(C.tip(k + 1, n, f"{k + 1}/{len(TIPS)}", title, rows, note))
    slides.append(C.last(n, QUESTION))
    return slides


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "stills")
    slides = build()
    C.save(slides, out)
    sheet = Image.new("RGB", (len(slides) * 360, 450), (0, 0, 0))
    for k, im in enumerate(slides):
        sheet.paste(im.resize((360, 450), Image.LANCZOS), (k * 360, 0))
    sheet.save(os.path.join(out, "contact.jpg"), quality=88)
    print(f"{len(slides)} slides -> {out}")
