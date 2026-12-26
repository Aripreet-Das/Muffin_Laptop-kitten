"""Frames from the second sheet (run once). Sitting and sleeping stay from sheet 1."""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd

root = Path(__file__).parent / "assets"
if not (root / "original/v1").exists():
    shutil.copytree(root / "cat", root / "original/v1")
a = np.array(Image.open(root / "original/sheet2.png").convert("RGBA"))
low = a[..., :3].min(axis=2).astype(int)
lab, _ = nd.label((low >= 241) | (a[..., 3] < 20))
edge = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
bg = np.isin(lab, edge[edge > 0])
gaps, _ = nd.label((low >= 253) & ~bg)
bg |= (gaps > 0) & (np.bincount(gaps.ravel())[gaps] > 60)
parts, _ = nd.label(nd.binary_opening(~bg), structure=np.ones((3, 3)))
cats = [(i + 1, s) for i, s in enumerate(nd.find_objects(parts))
        if (parts[s] == i + 1).sum() > 2000]
bounds = [0, 135, 240, 355, 475, 600, 750, 890, a.shape[0]]
rows = [sorted([c for c in cats if lo <= (c[1][0].start + c[1][0].stop) / 2 < hi],
               key=lambda c: c[1][1].start) for lo, hi in zip(bounds, bounds[1:])]
print("per row:", [len(r) for r in rows])
old = np.median([Image.open(p).height for p in (root / "original/v1/idle").glob("*.png")])
k = old / np.median([s[0].stop - s[0].start for _, s in rows[0]])
pick = dict(idle=rows[0][:7], walking=[c for c in rows[1] if c[1][1].stop < 790 and c[1][1].stop - c[1][1].start < 180], running=rows[2][:6],
            jumping=rows[4][:6], playing=rows[6][-7:], stretching=rows[7][:5])
for name, items in pick.items():
    out = root / "cat" / name
    shutil.rmtree(out)
    out.mkdir()
    for n, (i, s) in enumerate(items):
        f = a[s].copy()
        f[..., 3] = np.where(nd.binary_erosion(parts[s] == i), f[..., 3], 0)
        im = Image.fromarray(f)
        im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(out / f"{n:02}.png")
    print(name, len(items), "max width", max(s[1].stop - s[1].start for _, s in items))
