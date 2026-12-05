# The Saturday Chronicle — 5 December 2026

make.fun `news-image-20261205` entry: one program-drawn newspaper page that
sums up the world news of Saturday 5 December 2026.

Lead: the firing squad execution at Fort Hood, Texas — the first U.S.
military execution in 65 years. Also in the page: John Bolton sentenced to
six months, Bitcoin below $50,000, a grenade attack on soldiers in Beirut,
the Nobel Peace Prize chair ousted, Edmundo Gonzalez home in Venezuela,
and the World Chess Championship in Geneva.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024, deterministic: two runs are byte-identical).
Python 3.13, standard library plus Pillow, no network.
