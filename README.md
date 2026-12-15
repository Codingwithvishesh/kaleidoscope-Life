# Kaleidoscope Life

Conway's Game of Life with mirror symmetry. A random cloud grows into a glowing, ever-changing snowflake, in Python.

Part of the **100 Days of Code** series by **Coding with Vishesh** (@codingwithvishesh).

## Tech
numpy + pillow

## Setup
```bash
pip install pillow numpy imageio imageio-ffmpeg
```

## Run
```bash
python main.py
```

## Video (auto-saved)
When the run finishes, a vertical 1080x1920 (9:16) video named **kaleidoscope_life.mp4** is saved in this same folder, ready to upload as an Instagram Reel.
The footer "made with ❤️ codingwithvishesh" is already added at the bottom of the video.
No window opens. Rendering takes about 1.5 to 2 minutes and the terminal shows the progress (`Rendering frame 1/480 ...`).

## How it works
Every cell follows the two rules of Conway's Game of Life: a cell is born with 3 neighbours and survives with 2 or 3. The start is mirrored left-right and up-down, so the whole evolution stays perfectly symmetric, like a kaleidoscope. Cells glow white when they are born and turn pink, then violet, as they get older.

## Settings (top of main.py)
- `CLOUD`: size of the starting cloud, `DENSITY`: how many cells are alive at the start
- `default_rng(8)`: change the number to grow a different snowflake
- `FRAMES_PER_STEP`: video frames per generation (bigger = slower)
- `AGE_COLS`: the colors of young and old cells
- `GRID_W`, `GRID_H`, `SCALE`: size of the grid

## Follow
Instagram: @codingwithvishesh
