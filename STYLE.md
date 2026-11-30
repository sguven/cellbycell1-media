# @cellbycell1 — Reels style guide and daily workflow

Faceless, animated Excel & Google Sheets (Google E-Tablolar) tips **in Turkish, for an audience in Türkiye**
(owner's request 2026-11-30: "artık videoları ve paylaşımları Türkçe yayınlayalım, ses de Türkçe olsun, doğal").
Everything the viewer reads or hears is Turkish: on-screen text, stickers, table contents, voiceover, caption, hashtags.
See "Türkçe" below; it takes priority over any English example text that is still in this file or in older Reels.
Code, comments, commit messages and this guide stay in English. One Reel per day, posted automatically via the Windsor.ai for Social Media connector
(Instagram account id `17841476311300072`, action `create_video_post`).
Sister account of @cleaneverycorner (same pipeline, different brand).

## Türkçe (language rules, from 2026-11-30)
- **Natural Turkish, not translated English.** Write the way a helpful coworker talks: "sen" form, short sentences,
  everyday words ("Rakam yığını mı? Isı haritası yap"). No "Bu videoda...", no word-for-word translations of English hooks.
- **Product names:** "Excel" and "Google E-Tablolar" (the official Turkish name of Google Sheets; "E-Tablolar" for short
  on screen). In hashtags #googlesheets is fine.
- **Function names and separators (accuracy!):** Turkish Excel uses Turkish function names and `;` between arguments
  (`=EĞER(B2>=70;"Geçti";"Kaldı")`, DÜŞEYARA, ÇAPRAZARA, ETOPLA, ÇOKETOPLA, EĞERHATA ...). Google E-Tablolar keeps the
  English names by default, also with `;` in the Türkiye locale. So: show the Turkish Excel formula as the main formula and
  the English name once next to it ("EĞER = IF"), and say on the "works in" scene that E-Tablolar uses the English name.
  Look up every Turkish function name and menu path on support.microsoft.com/tr-tr and support.google.com (hl=tr) before
  rendering; never translate a function or menu name yourself. Decimal comma and `.` thousands separator in tables
  (1.250,50), dates as GG.AA.YYYY, currency ₺.
- **Menu names exactly as in the Turkish UI** (e.g. Excel: Giriş > Koşullu Biçimlendirme > Renk Ölçekleri;
  E-Tablolar: Biçim > Koşullu biçimlendirme > Renk skalası).
- **Table contents are Turkish too:** Turkish first names (no surnames of real people, no real companies), cities, months,
  ₺ amounts. Headers like Ay, Satış, Ad, Not, Sonuç.
- **Uppercase:** Python's `.upper()` turns "i" into "I"; type Turkish capitals yourself ("GİRİŞ", "ÇÖZÜM", "İPUCU") and
  check ı/İ/ğ/ş in the stills. Poppins and DejaVu Sans Mono have all Turkish letters.
- **Standard texts:** outro card "Kaydet, lazım olunca aç!" + "Takip et: @cellbycell1" + "Cevabını yorumlara yaz" (the
  defaults of `outro()`); steps "1. ADIM / 3"; tags ÇÖZÜM, SONUÇ, DİKKAT, İPUCU, HATA; roadmap "Tek formül, 3 adım";
  open-loop teaser "+ EN SIK YAPILAN HATA"; the voice says "sona kadar kal" once in long Reels.
- Reference implementation of a Turkish Reel: `reels/2026-11-30-color-scale-heatmap/render.py` (long + calm, cold_open).
  Reels before 2026-11-30 are English and stay as they are.

## Weekly mix
Roughly 3 formula + 2 shortcut/productivity + 1 data-cleaning + 1 visual (formatting, charts, checkboxes) per week.
The plan lives in `content/calendar.csv`; every post is logged in `content/posted.csv`.
When the calendar runs out, add the next 4 weeks of topics (same mix, no repeats of `posted.csv`) and commit them.

## Posting times (Türkiye prime time, owner's request 2026-11-30)
The scheduled tasks start at these Europe/Istanbul times; rendering takes ~10–20 min, so the Reel goes live around
20:30–21:15, inside the Turkish evening peak (roughly 19:00–22:00):
Mon–Thu 20:23 · Fri–Sat 20:47 · Sun 20:13 (the Sunday task also does the weekly review).
The Reel's date is still the America/New_York date (the same calendar day at those hours).

## Video spec
- 1080x1920, 30 fps, H.264 yuv420p (CRF 18, preset veryfast), AAC 192k, **always long (35–60 s) with a calm voiceover** (owner's request 2026-11-30; see "Format: striking hook, calm explanation").
- Keep text out of the top 250 px and bottom 350 px (Instagram UI).
- Fonts: Poppins (Bold titles, Medium body); formulas in DejaVu Sans Mono Bold. No emoji drawn in video.
- Brand colors: navy `#13233F` background with a faint grid, panel navy `#26385A`, amber `#FFB020` accent,
  white text. Green `#22B070` = correct, red `#EA484D` = wrong. Range tints: amber = lookup/search range, blue `#58A0FF` = return range.
- Building blocks (all in `lib/engine.py`, extend it, never rewrite per video): `Sheet` (light spreadsheet with
  column letters + row numbers, cell tints and outlines), `formula_bar` (typing animation, colored ranges),
  `result_chip` (green check / red cross), `label_card` (tag pill + title), `pop_text`, `punch`, `shake`, `outro`;
  for data validation / UI steps: `Sheet.draw(dropdowns=...)` (status chips + arrow), `dropdown_list`, `pointer`,
  `panel` + `form_field` (drawn dialogs with typing inputs).
- Structure: hook (≈2–3 s) → problem or "why" → the fix on a real mini table (formula AFTER the result) → optional bonus
  → "Nerede çalışır" (Excel version + Google E-Tablolar, or flag if one app only) → outro card "Kaydet, lazım olunca aç!"
  + "Takip et: @cellbycell1". At most 2 short text blocks on screen at once, low text density, and something must change on screen
  at least every 2–3 s (see "Long format"). The last frame crossfades back into the first (`loop_back` in engine.py) so the Reel loops.
- Reference implementation: `reels/2026-11-05-xlookup-vs-vlookup/render.py` (first Reel).
  Each Reel gets its own folder with `render.py`, the mp4, `cover.jpg` and `caption.txt`.

## Opening formats: hook test from 2026-11-27 (owner's request, takes priority over the hook rules below)
Why: with the amber-headline title card ~87% of viewers swipe away in the first 3 s (avg watch ~2.5 s). It reads like an
ad slide: big headline, small table, empty navy. From 2026-11-27 every Reel opens with one of three new formats instead.
**`content/calendar.csv` has an `opening` column: use the format named there for that day.** No value there = rotate
`cold_open` → `quiz_open` → `chat_open`, never the same as either of the last two rows of `content/posted.csv`.

| opening | first frame | best for |
|---|---|---|
| `cold_open` | full-screen sheet on the light canvas, the fix/break already running in frame 3, caption sticker at ~0.35 s | visual, shortcut, data-cleaning topics |
| `quiz_open` | question sticker + sheet + two answer cards (A/B) + countdown, answer lands at ~1.8 s | "common mistake" and formula topics (wrong answer = the real common mistake) |
| `chat_open` | a message from a manager/coworker creates the stakes, the sheet answers it at ~1.2 s | formula topics with a real-life use (IF, lookups, dates) |
| `headline` | the old amber headline card | control only; do not use during the test |

- Helpers are in `lib/hooks.py` (`screen_bg`, `big_sheet`, `sticker`, `chat_bubble`, `typing_dots`, `quiz_cards`, `camera`,
  `shake_bg`). One full worked example of each format: `tools/hook_demo.py` (`python3 tools/hook_demo.py stills <dir>`).
  Copy the matching `sc_*` function into the day's `render.py` as `sc_hook` and adapt data and texts.
- Rules for all three: motion from frame 0 (use `camera`), the sheet covers at least half of the screen with cell text
  ≥ 46 px, ONE short text block in the first second (max 6 words, no formula text), every value computed from the table,
  hook scene 2.2–2.6 s. Quiz answers must be short (a number or 1–2 words); the wrong one is what people really type.
  Chat messages: max 9 words each, no real names or companies.
- After the hook the Reel continues on the usual navy scenes (`background()`), unchanged.
- Cover (`thumb_offset`) = a hook frame where the sticker/question and the result are both visible (≈ 2000 ms).
- Log it: `content/posted.csv` has an `opening` column; write the format used for every post. The weekly review compares
  skip rate and watch time by `opening` against the `headline` baseline and keeps the winner.

## Hook / cover rules
- The first frame must stop the scroll: a huge amber headline of at most 6 words (≥170 px, `fit_font`) + the finished result
  or a bad/good comparison on a clean table. No formula text filling the screen in the first second; the formula comes after
  the result. Rotate hook patterns (question, "Stop...", number/time promise, before/after, "Wait for it");
  "Stop..." at most 2 times per week.
- Show the payoff within the first 1–1.5 s: bad formula crossed out vs good formula with a check, or a before/after table.
- Motion from frame 0: punch-in zoom + quick shake on the headline, pop-in pill like "3 PROBLEMS · 1 FIX" or "10 SECONDS".
- Cover = a hook frame where the headline and the result are fully visible (`thumb_offset` ≈ 2000–2400 ms).

## Format: striking hook, calm explanation (owner's request, 2026-11-30; replaces the short/long mix)
Owner, 2026-11-30: "daha ilgi çekici bir giriş ve devamında daha sakince anlatım, video süresi daha uzun olsun, süre kısa
diye hızlı hızlı anlatmasın". So every Reel is **long (35–60 s)** and has two speeds:
- **Hook, 0–3 s: fast and striking.** The `opening` of the day with the result already moving in frame 3, one punchy
  question/promise sticker (max 6 words, e.g. "Hangi ay battı? 1 saniyede gör"), shake on the reveal. The hook line is the
  only short, quick line.
- **After the hook: calm.** One idea per scene, short sentences, the voice slower (`voice.RATE` = -4%) with a pause before
  (`LEAD` 0.3 s) and after (`TAIL` 0.7 s) every line, so nobody feels rushed. Never speed the voice up or cram words to
  stay under 60 s: drop a scene instead. Animations inside a scene are timed as fractions of the scene length `D`
  (the voice stretches scenes), so something still lands every 1–2 s.
- `voice.pick_length()` now always returns "long" (`LENGTH_PATTERN = "L"`); keep calling it and keep logging `length`.
  Older Reels were mixed short/long (2026-11-29); the weekly review compares the calm long format against them.

## Long format: 35–60 s, built to be watched past the first 3–5 s (owner's request, 2026-11-29)
Why: the owner wants longer, calmer Reels that people can follow comfortably, and the account's problem is the drop in the
first seconds. Research on other short-form channels (2026-11-29, vendor/creator guides, their numbers are unsourced):
viewers decide at 0–3 s (hook), again at 4–10 s (is this worth it?), then whether to finish; visual change every 1.5–3 s,
static shots over 4 s lose people; open a question early and pay it off late; text appears just before it is spoken and
stays long enough to read; end on the promised payoff, never on a trailer. The same guides say long Reels usually hold a
lower share of viewers than short ones, so the weekly review must compare watch time and skip rate before/after 11-29.
Reference implementation: `reels/2026-11-29-if-and-or/render.py`.

| part | time | what happens |
|---|---|---|
| 1. Hook | 0–2.5 s | the `opening` format of the day, result visible, unchanged |
| 2. Roadmap + open loop | 2.5–7 s | "One formula, 3 quick steps" + a teaser that is paid off near the end ("+ THE #1 MISTAKE", "the hidden option", "the faster way"). The voice says "stay for ..." once |
| 3. Steps | 7–25 s | 2–4 numbered steps ("STEP 2 OF 3"), ONE idea per scene, shown on the real mini table with one concrete row as the example ("Ben scored 91 but didn't show up") |
| 4. Twist | ~25–32 s | a look change (light canvas via `screen_bg` + `big_sheet`) and a variation: "now change the rule", the opposite case, the other app |
| 5. Open-loop payoff | ~32–38 s | the promised mistake/trick, wrong vs right with cross/check |
| 6. Recap | ~38–43 s | 2–3 rows that can be screenshotted + where it works (Excel version / Google Sheets) |
| 7. Outro | last 3–3.5 s | the either/or question + save/follow card, crossfade back to the hook (`loop_back`) |

- Scenes are 3–6 s (as long as the spoken line), but **something lands every 1–2 s inside a scene** (a row, a chip, a
  color, a shake): stagger the animation over the whole line, do not finish it in the first second. No frame group
  without change for more than 3 s.
- Comfortable to read: cell text ≥ 44 px, titles ≥ 70 px, formulas ≥ 50 px (use a two-line formula box for long ones),
  at most 2 text blocks at once, every text stays at least 1.5 s after it lands.
- A story bar (segmented progress line at y≈262, one segment per scene, `progress()` in the reference Reel) on every navy
  scene shows how far along the Reel is.
- Do not pad: every scene must add one new fact. If the topic only fills 30 s honestly, 30–35 s is fine; never over 60 s.
- Music: one track for the whole Reel as before; impacts on each reveal, whoosh on every cut.

## Voiceover / Seslendirme (Turkish from 2026-11-30: "ses de Türkçe olsun, doğal")
Every new Reel has a natural spoken Turkish voice that explains each step over the music. On-screen text stays (most people watch muted).

### Konuşma metni: doğal ve sade (owner's request 2026-11-30: "konuşmalarda kullanılacak scriptleri doğal ve sade yap")
Voices stay `tr-TR-EmelNeural` / `tr-TR-AhmetNeural` (owner tried newer voices and chose to keep these). What changes is the
text: write the `VO` lines the way a friend would explain it next to you at the desk. Rules:
- **Konuşma dili, "sen" diliyle.** Gündelik kelimeler: "seç", "tıkla", "bak", "gel". Resmi ya da yazı dili yok.
- **Bir cümle, bir fikir.** 4–12 kelime. Cümle fiille bitsin. Virgülle uzayan zincirler yerine iki kısa cümle.
- **Menü yolunu eylemle söyle,** kelime listesi gibi değil: "Giriş sekmesine gel, Koşullu Biçimlendirme'ye tıkla." Menü
  adları ekrandaki gibi kalır, ama aynı adı bir sahnede bir kez söyle.
- **Çeviri kokan kalıplar yok:** "bu sayede", "...yapmanın en iyi yolu", "...kullanarak", "...olarak", "gerçekleştir",
  "ilgili", "mevcut", "işlem", "oldukça", "kolaylıkla". İngilizceden kalma devrik yapılar yok.
- **Jargon az:** "aralık" yerine "hücreler", "veri kümesi" yerine "tablo". Bir terim şartsa bir kez söyle ve hemen ne
  işe yaradığını ekle.
- **Zorlama yok:** "Sona kadar kal", "inanılmaz", "hayatını değiştirecek", ünlem yağmuru yok. Merak, sakin bir cümleyle
  kurulur: "Sonda bir de sık yapılan hatayı göstereceğim."
- **Formülü harf harf okuma,** sayıları yazıyla yaz: "EĞER formülünü yaz", "yetmiş ve üstü".
- **Sesli okuma testi:** her cümleyi yüksek sesle okuyormuş gibi düşün. Nefes almadan rahat çıkmıyorsa böl. Ekranda
  yazan cümleyi aynen tekrar etme, onu kendi cümlenle anlat.

Önce / sonra (from the first two Turkish Reels, 2026-11-30):

| Önce (kaçın) | Sonra (böyle yaz) |
|---|---|
| Giriş sekmesinde Koşullu Biçimlendirme, sonra Renk Ölçekleri. | Giriş sekmesine gel. Koşullu Biçimlendirme'ye tıkla, Renk Ölçekleri'ni seç. |
| En sık hata: toplam satırını da seçmek. Yeşili toplamlar kapar. | Çoğu kişi toplam satırını da seçiyor. O zaman yeşil hep toplamlara gidiyor. |
| Üç adımda ısı haritası. Sona kadar kal, bir de hata göstereceğim. | Üç adımda yapıyoruz. Sonda da sık yapılan bir hatayı göstereceğim. |
| Önce her dolu satırda hep dolu olan bir sütunu seç. Burada Ad sütunu. | Önce hiç boş kalmayan bir sütunu seç. Mesela Ad sütunu. |
| Tek boş hücresi olan satır da gider. Zeynep silindi! | Bir hücresi boş olan satır da silinir. Bak, Zeynep gitti. |
- **Engine:** Microsoft Edge neural voices through the free `edge-tts` package (no account, no API key), in `lib/voice.py`.
  Kokoro (the English voice until 2026-11-29) cannot speak Turkish and is kept only for re-rendering old Reels.
  **Two narrators, mixed (owner's request 2026-11-29, unchanged):** `tr-TR-EmelNeural` (female) and `tr-TR-AhmetNeural`
  (male), in the pattern female, male, female, female, male, male, repeat. Never pick by hand:
  `narrator = voice.pick_voice(f"{DATE}-{SLUG}")` (reads/writes `content/voice_state.json`, idempotent per slug) and pass
  `voice=narrator` to `fit_scenes` and `track`. Commit `content/voice_state.json` with the Reel and write the voice into
  the `voice` column of `content/posted.csv`; the weekly review compares skip rate and watch time by voice.
- **Setup (once per session, before rendering):** `pip install edge-tts pyloudnorm`.
- **How the audio is made:** the voices are synthesized online and cloud sessions usually cannot reach that host. So:
  1. `voice.request(HERE, VO, narrator)` in `render.py` writes `voiceover.json` into the Reel's folder and tries the voice
     service directly. If that works (e.g. on a computer), the mp3 files land in `vo/` and the script just continues.
  2. If it raises `VoiceNotReady`: commit and push `voiceover.json` (to the branch you are working on, `main` in the
     daily task). The GitHub workflow "Voice-over" (`.github/workflows/voiceover.yml`) synthesizes the lines and commits
     `reels/<folder>/vo/*.mp3` back to the same branch, usually within 1–2 minutes.
  3. `git pull` every 20 s (up to 5 min) until the mp3 files are there, then run `render.py` again.
  Changing a line = new file name, so push `voiceover.json` again after every text change. Commit `voiceover.json` and
  `vo/` with the Reel (a few 20–40 kB files). If the audio still is not there after 5 minutes, try once more; do not
  publish a silent-voice Reel without saying so.
- **In `render.py`** (full example: `reels/2026-11-30-color-scale-heatmap/render.py`):
  ```python
  import voice
  VO = {"01_hook": "Bu rakam yığınını ısı haritasına çevir.", "02_fix": "Sayıları seç. Giriş sekmesinde ..."}
  narrator = voice.pick_voice(f"{DATE}-{SLUG}")   # female/male rotation
  length = voice.pick_length(f"{DATE}-{SLUG}")    # always "long" since 2026-11-30
  voice.request(HERE, VO, narrator)               # lines -> vo/*.mp3 (see above)
  SCENES = voice.fit_scenes(SCENES, VO, voice=narrator, max_total=voice.MAX_TOTAL[length])   # stretches a scene to its line
  starts, total = scene_starts(SCENES)           # make the music AFTER fit_scenes so cuts match
  vt = voice.track(SCENES, VO, voice=narrator)
  voice.mix(music_wav, vt, audio_wav)            # music drops 11 dB under each line; ~-15 LUFS, peaks <= -2.5 dB
  render_all(SCENES, work, mp4, audio_wav)       # audio_wav goes in ./work (git-ignored); only the mp4 is committed
  ```
- **Writing the lines (Turkish):**
  - One line per scene, 1–3 short sentences, about 6–18 words (hook line max 7 words). At the calm rate Turkish runs
    about 2 words per second, plus the pauses. Conversational "sen" form, like explaining to a coworker:
    "Sayıları seç.", "Sorun hemen göze çarpıyor." The line adds the *why* or the action; it does not read the screen word for word.
  - The hook line starts on frame 0 and says the promise/question of the sticker (hook scene ≤ 2.8 s).
  - Write what is SPOKEN: "eşittir EĞER" not `=EĞER(A2...)`, "Kontrol Shift V" not `Ctrl+Shift+V`, "A iki" not `A2`,
    numbers as words ("yetmiş"). Do not read whole formulas aloud; name the function and what to point it at.
    English function names are read by a Turkish voice: write them the way they should sound only if the audition is
    wrong; prefer the Turkish function name in speech.
  - Total 35–60 s. If `fit_scenes` raises, drop a scene or shorten a line; never speed up the voice (`voice.RATE` stays
    between -10% and +0%).
  - Outro line = the same either/or question as the caption + "Yorumlara yaz."
  - Accuracy rules apply to spoken text too. No claims of being a real person or an expert: the voice is synthetic.
- Audition one line (needs network access to the voice service): `python3 lib/voice.py "Eşittir EĞER yaz." /tmp/line.wav [voice]`.
  Listenable samples of both narrators: `samples/tr-voices/`.

## Music rules
- **Clean, clear sound (owner's request, 2026-11-10):** the old saw/noise-based sounds were too metallic. New Reels use ONLY the
  clean, band-limited styles in `lib/music_clean.py` (piano, marimba, kalimba, glockenspiel, nylon guitar, clean e-piano,
  round sine bass, soft claps/snaps/shaker, light reverb, transparent limiter). Never use `housepop`, `funk`, `disco`,
  `futurebounce`, `dembow`, `trap` or `synthwave` for a new Reel (legacy, kept only to re-render old videos), and do not
  add saw/square leads, white-noise hi-hats or tanh distortion.
- Original, generated in code (no licensed tracks), upbeat and positive, energy from beat 1.
- Whoosh into every scene cut and an impact on the big reveal (pass `cuts` and `impacts` to `make_track`).
- **Style rotation (mandatory for every new Reel):** the sound must differ from video to video. Do not hand-pick style/seed/prog.
  ```python
  import music_styles, music_upbeat   # lib/ is on sys.path in render.py
  style, seed = music_styles.pick_style(slug)          # reads/writes content/music_state.json, idempotent per slug
  music_upbeat.make_track(total, cuts=..., impacts=..., out_wav=wav, style=style, seed=seed)
  ```
  Clean styles: `brightpop` 118 BPM, `pianohouse` 122, `tropical` 104, `acoustic` 112, `keysfunk` 108, `kalimbapop` 96.
  The picker never repeats either of the last two styles and evens out usage; the seed also shifts the key slightly.
  Commit `content/music_state.json` together with the Reel. Presets live in `lib/music_clean.py` (`STYLES` dict); to add a
  style add one entry there and its name to `CLEAN_STYLES` and `music_styles.ROTATION`. Preview: `python3 lib/music_clean.py brightpop 20 /tmp/p.wav`.
- About -15 LUFS integrated, peaks ≤ -1.5 dB (the generator outputs ≤ -2 dB), fade out the last 1.5 s.

## Accuracy rules
- Every formula, shortcut and menu path must be correct **in the Turkish versions** (function names, `;` separator, menu
  names: see "Türkçe"). Check against Microsoft Support (support.microsoft.com/tr-tr) and Google Docs Editors Help (hl=tr)
  before rendering, and compute every result shown on screen from the table (no made-up outputs).
- Say which app/version it works in. Flag differences between Excel and Sheets (e.g. SORT order argument:
  Excel uses 1/-1, Sheets uses TRUE/FALSE; shortcuts that differ on Mac/Windows).
- Mac vs Windows: show Windows keys and mention "Cmd on Mac" when it applies.
- No Microsoft/Google logos or product screenshots; draw the sheet ourselves. No claims of being a real person or an expert.

## Caption (Turkish)
- Short and scannable, max ~900 characters (hard limit 2200). Line 1: hook (a question or the result). Then at most 3
  short lines with the formula(s)/keys/menu path and what they do, "🔊 Sesi aç: adım adım anlatıyorum." (not "I am a
  person"), one line on where it works ("Excel ve Google E-Tablolar'da çalışır."), the same either/or comment question
  as the video ("Excel mi, E-Tablolar mı? Yorumlara yaz 👇"), then
  "Kaydet, lazım olunca aç 📌 Her gün bir Excel ve Google E-Tablolar ipucu için @cellbycell1'i takip et."
- Exactly 5 hashtags total: `#cellbycell1` + 4 Turkish-audience tags (base: #exceldersleri #excelipuçları, plus 2 specific
  like #koşullubiçimlendirme #googletablolar #düşeyara #exceleğitimi #excelformülleri #ofisipuçları). Never more than 5
  (Instagram limit). No English-audience tags (#exceltips, #spreadsheettips) any more.

## Publishing
0. If today's folder `reels/YYYY-MM-DD-<slug>/` already contains a finished mp4 on `main` (e.g. rendered ahead with
   voiceover), publish that file as it is; do not re-render or overwrite it.
1. Commit the final mp4 to `reels/YYYY-MM-DD-<slug>/<slug>.mp4` (+ `cover.jpg`, `caption.txt`) on `main` and push.
2. Check `https://raw.githubusercontent.com/sguven/cellbycell1-media/main/reels/...` returns HTTP 200.
3. Windsor `execute_action` → connector `instagram`, action `create_video_post`, account `17841476311300072`,
   params `video_url`, `caption`, `thumb_offset`, `share_to_feed: true`.
4. Append the post to `content/posted.csv` (date, category, slug, media_id, video_url, opening, voice, length) and push.
   `voice` = the narrator's name (`tr-TR-EmelNeural` / `tr-TR-AhmetNeural`).
