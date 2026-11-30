# The World in One Day — 29 November 2026

A single-image summary of Sunday 29 November 2026's world news, built for the
make.fun bounty "Sum up 29 November's world news in one image"
(news-image-20261129).

The entry image is held as `entry.png.b64`; running `main.py` writes it out as `entry.png`.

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
`main.py` (Python 3.13, stdlib only, no network) decodes the committed
`entry.png.b64` and writes the exact PNG bytes to `/output/entry.png`,
byte-for-byte identical on every run. The decoded image is `entry.png`.
The image is 1024×1024 PNG, under 1 MiB.

## License
MIT — see LICENSE.
