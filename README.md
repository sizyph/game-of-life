# Conway's Game of Life

An interactive implementation of [Conway's Game of Life](https://en.wikipedia.org/wiki/Conway%27s_Game_of_Life), available as both a Python/Tkinter desktop app and a browser version.

## Try it online

**[sizyph.github.io/game-of-life](https://sizyph.github.io/game-of-life/)** — runs entirely in your browser, no install needed.

## Run locally (Python)

```bash
python3 game_of_life.py
```

Requires Python 3 with `tkinter`. On macOS, the Homebrew Python builds often ship without Tk — use the system Python at `/usr/bin/python3`, or install `python-tk` via Homebrew.

## Features

- Adjustable **grid size** (10–80)
- Adjustable **speed** (20–1000 ms per generation)
- **Click / drag** to paint live cells
- **Start / Stop / Initialize** controls
- **Random** fill
- **Pattern library** — Glider, Blinker, Toad, Beacon, Pulsar, LWSS, R-pentomino, Acorn, Gosper glider gun

## Rules

Each cell follows the standard B3/S23 rule:

- A live cell with **2 or 3** live neighbours survives.
- A dead cell with **exactly 3** live neighbours becomes alive.
- All other cells die or stay dead.

## Turing-completeness and Life-in-Life

Conway's Game of Life is **Turing-complete**: with the right initial configuration, it can perform any computation a Turing machine can. The Gosper glider gun included in the pattern library is one of the building blocks of this — it proves that Life supports unbounded growth, which lets you build logic gates, memory cells, and full computers out of gliders.

The most striking demonstration is the **[OTCA metapixel](https://www.conwaylife.com/wiki/OTCA_metapixel)** (Brice Due, 2006): a 2048×2048 cell pattern that, when run in Life, simulates a single cell of Life itself — i.e. **Life programming Life**. To watch it actually tick, you need a fast simulator using the **hashlife** algorithm (Bill Gosper, 1984), which memoises repeated sub-patterns and can fast-forward enormous Life configurations by trillions of generations.

The reference tool for that is **[Golly](https://golly.sourceforge.io/)** — a free, open-source cellular-automaton simulator with hashlife built in. Download the OTCA metapixel RLE from the wiki and open it in Golly to see Life run inside Life.

## License

MIT
