# The World in One Day — 26 November 2026

[![News](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b51-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b51-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up world news on **Thursday 26 November 2026**: 50 stories
across 10 regions.

## Layout (V49)

- Masthead + a two-line **DATE CHECK** (what counts as 26 Nov, and what was
  deliberately left out because it happened on 22/25 Nov).
- **ALSO IN THE NEWS first**: 37 more stories in 3 columns, right under the
  DATE CHECK, set at 10 px for legibility at small sizes.
- Full-width **map strip** with 12 numbered pins and a PIN INDEX panel.
- 10 story cards in a 2×5 grid.
- Three hero bands stacked at the bottom: Macy's 100th Thanksgiving parade
  postponed for weather (a first), the IRGC claim of two tankers hit by mines
  in the Strait of Hormuz, and the global market rebound on Trump's tariff
  salvo. Each hero carries a labelled **WHY IT MATTERS** and a stat bar.
- Timeline strip + sources footer.

Tags: `[C]` confirmed, `[R]` reported, `[CL]` claim / 25 Nov event.

## How it is built

- `gen.py` renders `entry.png` (1024×1024) with Pillow at build time. Every
  string is measured against its real column width, duplicate scans run over
  all 50 stories, and map pins are asserted apart (dot-to-dot ≥ 18 px, dot
  circle ≥ 9 px clear of every label box).
- `main.py` is standard-library only: it copies the committed `entry.png` to
  `MAKEFUN_OUTPUT_DIR/entry.png` and verifies size + sha256.

## Verification

- `entry.png`: sha256 `a74cf12d4205f3287469f19ce94db287279b057b311566ab08813793f8673957`,
  197297 bytes, 1024×1024, 50 stories (3 heroes + 10 cards + 37 ALSO),
  608 render asserts passed, stdlib-venv simulation passed.
  Revisi ALSO #28 (27 Nov): "Indonesia faces 18% US levy in new salvo [C]"
  menggantikan "New levies will not stack on July duties [C]" yang menduplikasi
  deck hero 3; scan duplikat 0 flag vs hero/kartu/ALSO lain.
- Map: 12 numbered pins, all dot-to-dot gaps ≥ 18 px, no dot inside any label
  box, pixel-verified (0 red pixels inside label boxes, header band clean).
