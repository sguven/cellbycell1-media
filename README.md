# cellbycell1-media

Videos and code for the faceless Instagram account [@cellbycell1](https://www.instagram.com/cellbycell1/)
(daily Excel & Google Sheets tips, in Turkish since 2026-11-30). Instagram pulls each Reel from its raw.githubusercontent.com URL.

- `STYLE.md`: style guide, rules and the daily publishing workflow · `tasks/daily-reel.md`: the instructions the scheduled daily tasks follow
- `content/calendar.csv`: upcoming topics · `content/posted.csv`: what has been posted
- `lib/engine.py`: drawing + render engine · `lib/music_upbeat.py`: original music generated in code
- `lib/voice.py`: spoken Turkish voiceover (Edge neural voices Emel/Ahmet, synthesized by `.github/workflows/voiceover.yml`) mixed over the music · samples: `samples/tr-voices/`
- `site/`: Turkish formula library website (GitHub Pages, https://sguven.github.io/cellbycell1-media/), one JSON per Reel; see `site/README.md`
- `reels/<date>-<slug>/`: one folder per Reel (`render.py`, mp4, `cover.jpg`, `caption.txt`)
