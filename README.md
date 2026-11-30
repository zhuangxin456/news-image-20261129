[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/zhuangxin456/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/zhuangxin456/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# The World in One Day — 29 November 2026

A single-image summary of Sunday 29 November 2026's world news, built for the
make.fun bounty "Sum up 29 November's world news in one image"
(news-image-20261129).

Running `main.py` draws the newspaper page pixel by pixel and writes it to `/output/entry.png`.

## What the image covers
- Spain swings right: Sánchez concedes defeat; PP + Vox advance
- Gaza: Israel approves an international stabilisation force
- Yemen / Red Sea: Saudi coalition and Houthis trade strikes; Pakistan pledges support
- Iran / Starlink / Hormuz tensions
- Ukraine: Zelenskyy ready for a ceasefire along the current front line
- Shenzhen: Xi–Trump–Putin dialogue hailed
- Crete: 1,700 migrants rescued; Switzerland eases arms-export curbs
- Philippines: search for citizens allegedly tricked into joining Russia's army

## Run
`main.py` (Python 3.13, stdlib only, no network) renders the page with a
small bitmap font defined in the file and encodes the PNG itself, writing
it to `/output/entry.png`, byte-for-byte identical on every run.
The image is 1024×1024 PNG, under 1 MiB.

## License
MIT — see LICENSE.
