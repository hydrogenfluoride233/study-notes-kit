"""Flag courseware figures whose content may be cut at the crop border.

Usage: python checkedge.py <png> [<png> ...]
       python checkedge.py <dir>              # 目录下所有 png

判据：贴边的一小段暗像素，如果向内还有 4 px 以上的连续暗像素，看作字体或
曲线被切断；长的细线（表线、坐标轴）不报。只是候选，最终要人眼看一次。
"""
import sys, pathlib
import numpy as np
from PIL import Image

DARK, MINRUN, MAXLEN, MINDEPTH = 248, 3, 0.25, 4


def runs(mask, minlen):
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    cuts = np.flatnonzero(np.diff(idx) > 1)
    starts = np.r_[0, cuts + 1]; ends = np.r_[cuts, len(idx) - 1]
    return [(idx[s], idx[e]) for s, e in zip(starts, ends) if idx[e] - idx[s] + 1 >= minlen]


def depth(ink, base, a, b, step):
    h, w = ink.shape
    d = 0
    for k in range(1, 13):
        y = base + k * step if step else base
        x = base if step else base + k * step
        if not (0 <= y < h and 0 <= x < w):
            break
        seg = ink[y, a:b + 1] if not step else ink[a:b + 1, x]
        if seg.sum() < max(1, len(seg) // 3):
            break
        d = k
    return d


def check(path):
    ink = np.array(Image.open(path).convert("L")) < DARK
    h, w = ink.shape
    edges = [("上", ink[0, :], 0, 1, w), ("下", ink[-1, :], h - 1, -1, w),
             ("左", ink[:, 0], 0, 1, h), ("右", ink[:, -1], w - 1, -1, h)]
    hits = []
    for name, line, base, step, span in edges:
        for a, b in runs(line, MINRUN):
            if b - a + 1 > span * MAXLEN:
                continue
            if depth(ink, base, a, b, step) >= MINDEPTH:
                hits.append(f"{name}{a}-{b}")
    return hits


def main():
    args = [pathlib.Path(a) for a in sys.argv[1:]]
    files = []
    for a in args:
        files += sorted(a.glob("*.png")) if a.is_dir() else [a]
    bad = 0
    for f in files:
        hits = check(f)
        if hits:
            bad += 1
            print(f"{f}\t{' '.join(hits)}")
    print(f"\n{bad} / {len(files)} 可疑")


if __name__ == "__main__":
    main()
