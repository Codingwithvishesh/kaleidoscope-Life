"""
Kaleidoscope Life - Conway's Game of Life with mirror symmetry
Every cell follows 2 rules (born with 3 neighbours, survives with 2 or 3). The start is mirrored left-right and up-down,
so the whole evolution stays perfectly symmetric, like a snowflake that keeps growing.
Saves ONE vertical video (kaleidoscope_life.mp4) in this same folder.
Run:  python main.py
Needs: pip install numpy pillow imageio imageio-ffmpeg
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import imageio.v2 as imageio

import recorder                         # footer text and font

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:                       # IDLE / Jupyter have no __file__
    HERE = os.getcwd()

# ---------- settings ----------
FPS, SECONDS = 30, 16
FRAMES = FPS * SECONDS
GRID_W, GRID_H, SCALE = 135, 240, 8     # 135 x 240 cells, every cell is 8 x 8 pixels = 1080 x 1920
FRAMES_PER_STEP = 2                     # video frames per generation
CLOUD = (66, 112)                       # half width and half height of the starting cloud (cells)
DENSITY = 0.36                          # how many cells of the cloud are alive at the start
rng = np.random.default_rng(8)

# ---------- start: a random cloud in one quarter, mirrored into the other three ----------
yy, xx = np.mgrid[0:GRID_H, 0:GRID_W]
cloud = ((xx - (GRID_W - 1) / 2) / CLOUD[0]) ** 2 + ((yy - (GRID_H - 1) / 2) / CLOUD[1]) ** 2 < 1
top = np.zeros((GRID_H // 2, GRID_W), bool)
half = rng.random((GRID_H // 2, GRID_W // 2)) < DENSITY
top[:, :GRID_W // 2] = half
top[:, GRID_W - GRID_W // 2:] = half[:, ::-1]
alive = np.concatenate([top, top[::-1]], axis=0) & cloud
age = alive.astype(float)
glow_trail = np.zeros((GRID_H, GRID_W))


def generation(a):
    n = sum(np.roll(np.roll(a, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0))
    return (n == 3) | (a & (n == 2))


# ---------- colours: newborn cells are white-cyan, they turn pink, then violet as they get older ----------
AGE_STOPS = [0, 2, 8, 24, 80]
AGE_COLS = np.array([(235, 255, 255), (90, 240, 255), (255, 90, 190), (150, 70, 255), (70, 40, 170)], dtype=float)
AGE_LUT = np.stack([np.interp(np.arange(0, 100), AGE_STOPS, AGE_COLS[:, c]) for c in range(3)], axis=1)


def picture(alive, age, trail):
    rgb = np.zeros((GRID_H, GRID_W, 3))
    rgb += trail[..., None] * np.array([60, 25, 110])                          # a faint ghost where cells just died
    rgb[alive] = AGE_LUT[np.minimum(age[alive], 99).astype(int)]
    small = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    big = small.resize((GRID_W * SCALE, GRID_H * SCALE), Image.NEAREST)
    # make every cell a soft rounded dot + glow
    soft = big.filter(ImageFilter.GaussianBlur(3.2))
    glow = big.filter(ImageFilter.GaussianBlur(14))
    img = ImageChops.add(ImageChops.add(soft, ImageChops.multiply(glow, Image.new("RGB", glow.size, (170, 170, 170)))),
                         ImageChops.multiply(soft, Image.new("RGB", soft.size, (110, 110, 110))))
    shade = Image.new("RGBA", img.size, (0, 0, 0, 0))                          # dark pill behind the title
    ImageDraw.Draw(shade).rounded_rectangle((img.width / 2 - 360, 70, img.width / 2 + 360, 224), radius=50,
                                            fill=(6, 3, 18, 215))
    img = Image.alpha_composite(img.convert("RGBA"), shade).convert("RGB")
    draw = ImageDraw.Draw(img)
    draw.text((img.width / 2, 118), "K A L E I D O S C O P E   L I F E", font=recorder._font(38),
              fill=(255, 255, 255), anchor="mm")
    draw.text((img.width / 2, 176), f"generation {gen:03d}", font=recorder._font(32), fill=(190, 195, 230), anchor="mm")
    return np.asarray(img)


# ---------- run and record ----------
gen = 0
for _ in range(10):                                      # a few generations before the camera starts
    alive = generation(alive)
age = alive.astype(float)

out = os.path.join(HERE, "kaleidoscope_life.mp4")
writer = imageio.get_writer(out, fps=FPS, codec="libx264", quality=None, macro_block_size=1,
                            pixelformat="yuv420p",
                            ffmpeg_params=["-crf", "22", "-maxrate", "10M", "-bufsize", "20M",
                                           "-preset", "medium", "-movflags", "+faststart"])
try:
    for f in range(FRAMES):
        if f % FRAMES_PER_STEP == 0:
            new = generation(alive)
            glow_trail = np.where(alive & ~new, 1.0, glow_trail)
            age = np.where(new, np.where(alive, age + 1, 0), 0)
            alive = new
            gen += 1
        glow_trail *= 0.88
        writer.append_data(recorder.footer_array(picture(alive, age, glow_trail), backdrop=True))
        if f % 30 == 0 or f == FRAMES - 1:
            print(f"Rendering frame {f + 1}/{FRAMES}", flush=True)
finally:
    writer.close()
print("Done ->", out)
