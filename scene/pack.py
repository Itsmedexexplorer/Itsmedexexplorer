"""Turns rendered frames into webp files, with the small margin that spaces the cards in the README."""
import glob, os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
src, out, *names = sys.argv[1:]
def pad(f, p):
    a = Image.open(f).convert("RGBA"); o = Image.new("RGBA", (a.width + 2 * p, a.height + 2 * p)); o.paste(a, (p, p)); return o
def pack(n):
    fs = sorted(glob.glob(f"{src}/{n}-[0-9][0-9][0-9].png")); assert fs, n
    im = [pad(f, 8) for f in fs]
    if len(im) > 1:
        im[0].save(f"{out}/{n}.webp", save_all=True, append_images=im[1:], duration=85, loop=0, quality=72, method=3)
        im[0].save(f"{out}/{n}-still.webp", quality=84, method=5)
    else: im[0].save(f"{out}/{n}.webp", quality=86, method=5)
    print(n, len(im), os.path.getsize(f"{out}/{n}.webp") // 1024, "KB")
with ThreadPoolExecutor() as e: list(e.map(pack, names))
