# prima-moneta-news-image-20261205

[![badge](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/llllouis-dev/prima-moneta-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/llllouis-dev/prima-moneta-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

A program that writes one 1024x1024 PNG summing up 5 December 2026 world
news, for the make.fun bounty "Sum up 5 December's world news in one
image", $100 shared by the top 50.

## How to run

```sh
python3 render_frontpage.py
python3 main.py
```

`render_frontpage.py` (Python 3, Pillow only) generates `entry.png`, a
newspaper front page titled "THE WORLD IN ONE IMAGE". It is fully
deterministic: no network, no timestamps, no randomness, so running it
twice produces byte-identical output. `main.py` validates `entry.png`
(PNG signature, IHDR chunk, exactly 1024x1024, at most 1 MiB) and copies
it to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`), verifying the
sha256 of the written file. To check determinism, run
`render_frontpage.py` twice and compare the printed sha256 values —
they must match.

## The 29 stories

Headlines:

1. F-16 Goes Down over the Strait, Pilot Rescued
2. US Jobs Shock and Nvidia Slide Send Markets Down
3. 26 Killed in Fujian Highway Tunnel Fire

Cards:

4. Militants Storm Reko Diq Mine, Seize Hostages
5. Three Tankers Hit off UAE Coast in Two Days
6. New Russian Missile Attack on Kyiv Kills Two
7. Blast at Sarov Nuclear Centre Kills Five
8. 23 Migrants, Including 4 Children, Die off Tunisia
9. Gambia Votes as Barrow Seeks Third Term
10. MI6 Chief Warns of AI Peril and Russian Escalation
11. Bitcoin Crashes Below $50,000
12. Papua Riots Toll Put at 62 Dead
13. John Bolton Sentenced to Six Months in Prison

Plus a "Saturday in Numbers" strip and 16 briefs under "Also on
Saturday 5 December". Three items are explicitly excluded as not
from 5 December: the Kyiv Oasis mall attack (4 Dec), Warren Buffett
dies (1 Dec), and the Denmark–France nuclear pact (3 Dec).

## About this entry

Built for the make.fun bounty [Sum up 5 December's world news in one
image](https://make.fun/bounty/news-image-20261205).
