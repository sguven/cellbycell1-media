# Formula library website

Static Turkish website where every formula from the Reels can be copied with one click.
Published by `.github/workflows/site.yml` on GitHub Pages: https://sguven.github.io/cellbycell1-media/

- `site/formulas/<YYYY-MM-DD>-<slug>.json`: one file per Reel (the only thing the daily task adds)
- `site/functions.json`: English → Turkish Excel function names, each checked on support.microsoft.com/tr-tr
- `site/static/`: CSS, JS (copy buttons, search), favicon
- `tools/build_site.py`: builds `_site/` (`--check` validates only). Run it before every commit that touches `site/`.

## Entry format

Write formulas ONCE in English Excel syntax (`"en"`, commas). The build makes the other variants:
Turkish Excel (Turkish names from `functions.json`, `;`) and Google E-Tablolar in the Türkiye locale (English names, `;`).
If a formula uses a function that is not in `functions.json`, the build fails: look up its Turkish name on
support.microsoft.com/tr-tr and add it there first. Never translate a function name yourself.

```json
{
 "slug": "if-and-or",
 "date": "2026-11-29",
 "category": "formula",
 "title": "EĞER + VE / YADA: sade anlatım",
 "summary": "One or two Turkish sentences: what it does and why.",
 "items": [
  {"kind": "formula", "en": "=IF(AND(B2>=70,C2=\"Evet\"),\"Geçti\",\"Kaldı\")", "label": "İki koşul da doğruysa: VE", "note": "optional"},
  {"kind": "formula", "en": "=SORT(A2:B6,2,FALSE)", "app": "sheets"},
  {"kind": "menu", "text": "Giriş > Koşullu Biçimlendirme > Renk Ölçekleri", "variant": "Excel menü yolu"},
  {"kind": "shortcut", "text": "Ctrl + E", "variant": "Excel: Hızlı Doldurma"}
 ],
 "steps": ["optional numbered steps, `code` and **bold** allowed"],
 "example": {"headers": ["Ad", "Puan"], "rows": [["Ali", "82"]], "result": "optional, **bold** allowed", "highlight_cols": [1]},
 "pitfall": "optional: the common mistake from the Reel",
 "works_in": "Excel ve Google E-Tablolar, aynı formül.",
 "tags": ["english name", "synonyms people search for"],
 "reel": {"permalink": "https://www.instagram.com/reel/.../", "video": "raw.githubusercontent.com URL of the mp4"}
}
```

- `category`: formula · cleaning · shortcut · visual · wow · ai (same as `content/posted.csv`)
- `app`: `both` (default) · `excel` (Excel only, e.g. GROUPBY, SORT with -1) · `sheets` (E-Tablolar only, e.g. SPARKLINE, QUERY)
- `kind`: `formula` (needs `en`) · `menu` / `shortcut` / `text` (need `text`)
- Example tables use Turkish data: Turkish names and cities, `1.250,50` number format, `GG.AA.YYYY` dates, ₺.
  Every result shown must be computed from the table (check it with Python).
- Array constants like `{"color","red"}` are only allowed in `sheets` formulas (the build writes `\` as the column separator).
