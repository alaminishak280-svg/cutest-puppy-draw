# Draw the Cutest Puppy

[![make.fun](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/alaminishak280-svg/cutest-puppy-draw/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/alaminishak280-svg/cutest-puppy-draw/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

An entry for the [Draw the Cutest Puppy](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8) bounty on [make.fun](https://make.fun).

## The puppy

A front-facing cartoon puppy drawn entirely with code. She is a golden
puppy with long floppy brown ears, huge dark eyes with bright highlights,
a cream muzzle, a little heart-shaped nose, a tiny pink tongue peeking
out, soft blush cheeks, a red collar with a gold heart tag, and two small
front paws. She sits against a warm cream background with a soft peach
sun disc, floating hearts, sparkles and a small paw print.

## Why this puppy

The judge picks the cuter image at first glance, so this entry bets
everything on the first glance: a huge face, huge eyes, floppy ears, and
a warm palette. The heart-shaped nose and the little tongue are the two
details people remember after looking away, and the red collar with its
gold heart tag is the one detail that says "somebody loves this puppy".
The rest of the picture stays quiet so nothing competes with her face.

## How it works

`main.py` is pure Python standard library — no dependencies, no network,
no files read. It draws the puppy with circles, ellipses, polygons and
arcs on a 2x supersampled canvas, downsamples it for smooth edges, and
writes one PNG to `/output/entry.png` (1024 x 1024, under 1 MiB).

Run it:

```sh
python3 main.py
```

The output is deterministic: every run produces the same PNG bytes.

## Files

- `main.py` — the program that draws the puppy
- `STRATEGY.md` — how the entry was designed to win the judge's vote
- `LICENSE` — MIT
