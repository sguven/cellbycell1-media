# @cellbycell1 — Reels style guide and daily workflow

Faceless, animated Excel & Google Sheets tips for a US audience, in English.
One Reel per day, posted automatically via the Windsor.ai for Social Media connector
(Instagram account id `17841476311300072`, action `create_video_post`).
Sister account of @cleaneverycorner (same pipeline, different brand).

## Weekly mix
Roughly 3 formula + 2 shortcut/productivity + 1 data-cleaning + 1 visual (formatting, charts, checkboxes) per week.
The plan lives in `content/calendar.csv`; every post is logged in `content/posted.csv`.
When the calendar runs out, add the next 4 weeks of topics (same mix, no repeats of `posted.csv`) and commit them.

## Posting times (US Eastern, from the setup guide; adjust after 2 weeks of Insights)
Mon ~14:30 · Tue–Thu ~13:00 · Fri–Sat ~12:30 · Sun ~17:00

## Video spec
- 1080x1920, 30 fps, H.264 yuv420p (CRF 18, preset veryfast), AAC 192k, **short (15–20 s) or long (35–60 s), both with voiceover**; which one is decided per Reel by `voice.pick_length` (owner's request 2026-11-29; see "Length mix").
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
  → "Works in" (Excel version + Google Sheets, or flag if one app only) → outro card "Save this for your next spreadsheet!"
  + "Follow @cellbycell1". At most 2 short text blocks on screen at once, low text density, and something must change on screen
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

## Length mix: short and long Reels alternate (owner's request, 2026-11-29)
The owner wants both: sometimes a quick 15–20 s Reel, sometimes a 35–60 s one. Never pick by hand:
```python
length = voice.pick_length(f"{DATE}-{SLUG}")      # "short" or "long"; reads/writes content/length_state.json
SCENES = voice.fit_scenes(SCENES, VO, voice=narrator, max_total=voice.MAX_TOTAL[length])
```
- Pattern: long, short, long, short, short, repeat (5 steps; the voice pattern has 6, so every length meets every voice).
  Idempotent per slug. Commit `content/length_state.json` with the Reel and write the value into the `length` column of
  `content/posted.csv`.
- **long** = 35–60 s, the "Long format" structure below.
- **short** = 15–20 s (hard max 22 s), 4–6 scenes: hook (the `opening` of the day) → the fix in 1–2 steps on the real mini
  table → result → either/or question + save/follow card. No roadmap, no twist, no recap scene, no story bar. One spoken
  line per scene, 4–10 words. Same readability minimums and the same "something lands every 1–2 s" rule as the long format.
  Reference: `tools/voice_demo.py`.
- If the day's topic honestly needs more than 22 s, keep the assigned length and cut the topic down to one idea; if a long
  day's topic only fills 30 s, 30–35 s is fine. Do not swap the day's length.
- The weekly review compares short vs long (views, skip rate, watch time in seconds and as a share of length, saves,
  comments) and length × voice.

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

## Voiceover (owner's request, 2026-11-29: "a human should explain things in the video")
Every new Reel has a natural spoken voice that explains each step over the music. On-screen text stays (most people watch muted).
- **Engine:** Kokoro-82M (open model, Apache-2.0) via `lib/voice.py`. Offline, no account or API key, same text = same audio.
  **Two narrators, mixed (owner's request 2026-11-29):** `af_heart` (female) and `am_michael` (male), in the pattern
  female, male, female, female, male, male, repeat, so each gets single days and two-day runs. Never pick by hand:
  `narrator = voice.pick_voice(f"{DATE}-{SLUG}")` (reads/writes `content/voice_state.json`, idempotent per slug) and pass
  `voice=narrator` to `fit_scenes` and `track`. Commit `content/voice_state.json` with the Reel and write the voice into
  the `voice` column of `content/posted.csv`; the weekly review compares skip rate and watch time by voice.
- **Setup (once per session, before rendering):** `pip install kokoro-onnx pyloudnorm`. The model files (~350 MB) download
  by themselves on first use into `~/.cache/kokoro` from the kokoro-onnx GitHub release (`kokoro-v1.0.onnx`,
  `voices-v1.0.bin`). Never commit them. If the download fails, stop and report it; do not publish a silent-voice Reel
  without saying so.
- **In `render.py`** (full example: `tools/voice_demo.py`, output `samples/proper-case-names-voice.mp4`):
  ```python
  import voice
  VO = {"01_hook": "All caps names? Fixed in one second.", "02_fix": "Type equals PROPER, and point it at the name."}
  narrator = voice.pick_voice(f"{DATE}-{SLUG}")   # female/male rotation
  length = voice.pick_length(f"{DATE}-{SLUG}")    # short/long rotation
  SCENES = voice.fit_scenes(SCENES, VO, voice=narrator, max_total=voice.MAX_TOTAL[length])   # stretches a scene to its line
  starts, total = scene_starts(SCENES)           # make the music AFTER fit_scenes so cuts match
  vt = voice.track(SCENES, VO, voice=narrator)
  voice.mix(music_wav, vt, audio_wav)            # music drops 11 dB under each line; ~-15 LUFS, peaks <= -2.5 dB
  render_all(SCENES, work, mp4, audio_wav)       # audio_wav goes in ./work (git-ignored); only the mp4 is committed
  ```
- **Writing the lines:**
  - One line per scene, 6–18 words, about 2–6 s (hook line max 8 words). Conversational, like explaining to a coworker: contractions, short
    sentences, no "In this video". The line adds the *why* or the action; it does not read the screen word for word.
  - The hook line starts on frame 0 and says the promise/question of the sticker (max 8 words, hook scene ≤ 2.6 s).
  - Write what is SPOKEN: "equals PROPER" not `=PROPER(A2)`, "Control Shift V" not `Ctrl+Shift+V`, "A two" not `A2`.
    Do not read whole formulas aloud; name the function and what to point it at.
  - Every scene may have a line, but leave at least one short beat without voice if the Reel feels crowded. Total stays
    inside the day's length (short 15–20 s, long 35–60 s). If `fit_scenes` raises, shorten the lines, do not speed up the voice
    (`voice.SPEED` stays 1.0–1.15).
  - Outro line = the same either/or question as the caption + "Tell me in the comments."
  - Accuracy rules apply to spoken text too. No claims of being a real person or an expert ("I'm an analyst..."): the voice
    is synthetic.
- Audition one line: `python3 lib/voice.py "Type equals PROPER." /tmp/line.wav [voice]`.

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
- Every formula, shortcut and menu path must be correct. Check against Microsoft Support and Google Docs Editors Help
  before rendering, and compute every result shown on screen from the table (no made-up outputs).
- Say which app/version it works in. Flag differences between Excel and Sheets (e.g. SORT order argument:
  Excel uses 1/-1, Sheets uses TRUE/FALSE; shortcuts that differ on Mac/Windows).
- Mac vs Windows: show Windows keys and mention "Cmd on Mac" when it applies.
- No Microsoft/Google logos or product screenshots; draw the sheet ourselves. No claims of being a real person or an expert.

## Caption
- Short and scannable, max ~900 characters (hard limit 2200). Line 1: hook (a question or the result; don't start with
  "Stop..." every day). Then at most 3 short lines with the formula(s)/keys and what they do, one line on where it works,
  a comment question ("Which do you use: X or Y? 👇" / "What should I cover next? 👇"), then
  "Save this for your next spreadsheet 📌 Follow @cellbycell1 for a daily Excel & Google Sheets trick."
- Exactly 5 hashtags total: `#cellbycell1` + 4 topic tags (base: #exceltips #googlesheets, plus 2 specific like
  #xlookup #spreadsheettips). Never more than 5 (Instagram limit).

## Publishing
0. If today's folder `reels/YYYY-MM-DD-<slug>/` already contains a finished mp4 on `main` (e.g. rendered ahead with
   voiceover), publish that file as it is; do not re-render or overwrite it.
1. Commit the final mp4 to `reels/YYYY-MM-DD-<slug>/<slug>.mp4` (+ `cover.jpg`, `caption.txt`) on `main` and push.
2. Check `https://raw.githubusercontent.com/sguven/cellbycell1-media/main/reels/...` returns HTTP 200.
3. Windsor `execute_action` → connector `instagram`, action `create_video_post`, account `17841476311300072`,
   params `video_url`, `caption`, `thumb_offset`, `share_to_feed: true`.
4. Append the post to `content/posted.csv` (date, category, slug, media_id, video_url, opening, voice, length) and push.
