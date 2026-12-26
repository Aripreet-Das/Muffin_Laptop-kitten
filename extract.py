"""Cut assets/original/sheet.png into transparent frames. Needs: pillow numpy scipy"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd

root = Path(__file__).parent / "assets"
img = Image.open(root / "original/sheet.png").convert("RGBA")
a = np.array(img)
low = a[..., :3].min(axis=2).astype(int)

# background = near-white connected to the border, plus pure-white enclosed gaps
lab, _ = nd.label((low >= 241) | (a[..., 3] < 20))
edge = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
bg = np.isin(lab, edge[edge > 0])
gaps, n = nd.label((low >= 253) & ~bg)
sizes = np.bincount(gaps.ravel())
bg |= (gaps > 0) & (sizes[gaps] > 60)
fg = nd.binary_opening(~bg)

parts, n = nd.label(fg, structure=np.ones((3, 3)))
boxes = [(i + 1, s) for i, s in enumerate(nd.find_objects(parts))
         if (parts[s] == i + 1).sum() > 2000]
rows = [[] for _ in range(6)]
for i, s in boxes:
    cy = (s[0].start + s[0].stop) / 2
    rows[min(int(cy / (a.shape[0] / 6)), 5)].append((s[1].start, i, s))

layout = [[("idle", 8)], [("walking", 8)], [("running", 8)],
          [("sitting", 5), ("sleeping", 4)], [("jumping", 6), ("playing", 4)],
          [("stretching", 8)]]
for row, spec in zip(rows, layout):
    row.sort()
    want = sum(c for _, c in spec)
    assert len(row) == want, f"{spec}: found {len(row)} cats, expected {want}"
    for name, count in spec:
        out = root / "cat" / name
        out.mkdir(parents=True, exist_ok=True)
        for k in range(count):
            _, i, s = row.pop(0)
            f = a[s].copy()
            f[..., 3] = np.where(nd.binary_erosion(parts[s] == i), f[..., 3], 0)
            Image.fromarray(f).save(out / f"{k:02}.png")
        print(name, count)
