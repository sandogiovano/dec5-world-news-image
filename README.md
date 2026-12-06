# THE WORLD IN ONE DAY — Saturday, 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/sandogiovano/dec5-world-news-image/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/sandogiovano/dec5-world-news-image/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Entry for the make.fun bounty
**[Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205)**.

## The image

One 1024×1024 infographic, modern minimalist Swiss editorial style
(white / light grey / orange / black), summing up Saturday 5 December 2026 —
**37 stories, every one dated 5 Dec and sourced**, from 6 continents:

- **Masthead** — "Saturday 5 December 2026", 37 stories, 6 continents, 13 pictured
- **Saturday in numbers** — 26 (Fujian tunnel dead) · 12 (killed in Kyiv +
  Dnipro strikes) · 8 (killed at Reko Diq) · 80 (troops hurt in Beirut) ·
  $1.5T (Pentagon budget ask) · 600,000 (Russian troops killed, MI6 says)
- **13 pictured stories** — Kyiv strikes · Iran's F-16 claim · Reko Diq siege ·
  Fujian tunnel fire · MI6 AI warning · Waltz to White House · Fort Hood
  execution · Beirut protests · Hadjar's first F1 pole · Tianwen-2 asteroid
  sampling · lenacapavir in Zambia · Gaza camp floods · Inter 4–4 Frosinone
- **24 more stories, listed with sources** — Bolton sentenced · Nvidia misses
  SEC filing · Hegseth's $1.5T budget · Vance in Doha · EU/NATO talks plea ·
  Mercosur split · Machado convoy attacked · Cognition's $3B raise · Qwen4 ·
  Black Ferns Sevens · AI safeguards · Tiger Woods · and more
- **Where it happened** — world map with numbered pins 1–13
- **How sure** — OFFICIAL / CONFIRMED / REPORTED / CLAIM on every story
- **Date check** — all 37 stories happened or were first reported on
  5 December 2026 (UTC); the footer lists the other days' news that was
  deliberately left out (US jobs −6,000, Sarov blast, Papua toll 62, Yoon
  23 years, Sydney heatwave, WEF picks Lagarde, González returns, El Niño,
  Bitcoin) and the one carry-over (F-16 crash, Fri 4 — only Iran's Sat
  claim is new here)
- Pictures are drawings, not photos.

## The program

`main.py` (Python 3.13) writes the image to `/output/entry.png`. It draws the
infographic with Pillow from the story data in the file — no network, no
randomness, no timestamps — so two runs write identical bytes. If Pillow or a
scalable font is unavailable in the run environment, it falls back to copying
the bundled `entry.png` byte for byte (the same picture), then validates the
output (at most 1 MiB, at most 1024×1024).

```sh
python3 main.py
# wrote /output/entry.png (200846 bytes, 1024x1024, sha256 786f309e...)
```

## Files

- `main.py` — the entry program (draws the image; falls back to the bundle)
- `entry.png` — the image (1024×1024, 200,846 bytes)
- `transcripts/BUILD-LOG.md` — build session log: sources, story list, checks
- `README.md` — this file
- `LICENSE` — MIT

## License

MIT — see `LICENSE`.
