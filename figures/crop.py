"""Crop a region from a rendered courseware page PNG.
Usage: python crop.py page.png out.png x0 y0 x1 y1   (fractions 0-1 of width/height)
"""
import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(float, sys.argv[3:7])
im = Image.open(src)
w, h = im.size
im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))).save(dst)
print(dst, im.size)
