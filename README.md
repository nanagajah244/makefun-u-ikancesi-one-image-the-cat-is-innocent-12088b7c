# One Image: The Cat Is Innocent

[![make.fun](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/nanagajah244/makefun-u-ikancesi-one-image-the-cat-is-innocent-12088b7c/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/nanagajah244/makefun-u-ikancesi-one-image-the-cat-is-innocent-12088b7c/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

She has never seen that paint can in her life. She certainly did not
knock it over, walk through the puddle, stamp a trail of bright-blue
pawprints across the rug, and leave one last print on the landscape
painting. The raised blue paw is a coincidence. The blue dot on her
nose is fashion. Case closed.

## Run

```sh
python3 main.py
```

Writes one 1024×1024 PNG to `/output/entry.png` when `/output` is
available and writable, otherwise to `./entry.png` beside the script.
Pure standard library — a small scanline rasterizer (filled ellipses,
polygons, thick lines) with 2× supersampling, encoded via `zlib`.
Deterministic and offline; byte-identical on every run.

## License

MIT — see [LICENSE](LICENSE).

---

Built for [make.fun](https://make.fun/r/71apvwr5).
