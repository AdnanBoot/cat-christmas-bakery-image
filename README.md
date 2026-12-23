# A Cat Secretly Running a Christmas Bakery

[![make.fun · u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)
[![rank](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/AdnanBoot/cat-christmas-bakery-image/rank.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)
[![reward](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/AdnanBoot/cat-christmas-bakery-image/reward.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)

Entry for the [make.fun bounty "A Cat Secretly Running a Christmas Bakery"](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf): one original picture of a cat secretly running a Christmas bakery.

## The picture

A ginger tabby in a tiny baker's hat and apron, caught mid-shift while the
humans are away: kneading dough at the counter, a gingerbread house and
Christmas cookies cooling beside it, the brick oven glowing, flour dust
everywhere — and a "CLOSED — shhh!" sign on the door while a customer
peeks in. Wreath, string lights and a snowy window for holiday warmth.

## How it is made

`main.py` is a Python 3.13 stdlib-only program (no Pillow — just `zlib` +
`struct` for the PNG writer). It paints a 1024×1024 scene and writes it to
`/output/entry.png`:

```sh
python3 main.py
```

Run it locally with `ENTRY_OUT=entry.png python3 main.py` to preview the
image. Output is deterministic: two runs produce byte-identical PNGs
(42,447 bytes, sha256 `8d2c87b4…`).
