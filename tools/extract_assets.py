"""Cut the illustrations out of the design mockups into transparent PNGs.

Usage: python3 tools/extract_assets.py DESIGN_DIR
DESIGN_DIR holds the desktop mockups: 6.jpg (final), 7.jpg (captcha), 9.jpg (robot).
Writes into assets/.
"""
import sys, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)


def load(name):
    return Image.open(SRC / name).convert("RGB")


def cutout(img, seeds="tlrb", tol=26, feather=1.0):
    """Make the cream background transparent by flood-filling from the chosen edges."""
    a = np.asarray(img).astype(float)
    h, w = a.shape[:2]
    # reference background colour: median of the border pixels
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border, axis=0)
    near = np.sqrt(((a - bg) ** 2).sum(2)) < tol
    near = nd.binary_opening(near, iterations=1)
    seed = np.zeros_like(near)
    if "t" in seeds: seed[0] = True
    if "b" in seeds: seed[-1] = True
    if "l" in seeds: seed[:, 0] = True
    if "r" in seeds: seed[:, -1] = True
    lab, _ = nd.label(near)
    ids = np.unique(lab[seed & near])
    bgmask = np.isin(lab, ids[ids > 0])
    bgmask = nd.binary_dilation(bgmask, iterations=1)
    alpha = Image.fromarray(((~bgmask) * 255).astype("uint8"))
    if feather:
        alpha = alpha.filter(ImageFilter.GaussianBlur(feather))
    out = img.convert("RGBA")
    out.putalpha(alpha)
    return out


def save(img, name):
    if name.endswith(".jpg"):
        img.save(OUT / name, quality=90, optimize=True)
    else:
        if img.mode == "RGBA":                 # blank invisible pixels so they compress
            a = np.asarray(img).copy(); a[a[..., 3] == 0] = 0
            img = Image.fromarray(a, "RGBA")
        img.save(OUT / name, optimize=True)
    print("wrote", name, img.size)


robot = load("9.jpg")
captcha = load("7.jpg")
final = load("6.jpg")

# ---- pine sprigs with berries (top-left and bottom-right corners)
save(cutout(robot.crop((0, 22, 400, 285)), "tlrb"), "pine-tl.png")
save(cutout(robot.crop((1540, 935, 2000, 1125)), "tlrb"), "pine-br.png")

# ---- logo wordmark (flame is drawn live in SVG, so blank it out)
logo = robot.crop((900, 56, 1100, 136))
la = np.asarray(logo).astype(float)
bg = np.median(np.concatenate([la[0], la[-1]]), axis=0)
blue = (la[..., 2] - la[..., 0]) > 40
lum = la.mean(2)
alpha = np.clip((bg.mean() - lum) / (bg.mean() - 30), 0, 1)
alpha = np.clip((alpha - 0.22) / 0.78, 0, 1)            # drop paper grain
alpha[nd.binary_dilation(blue, iterations=3)] = 0
ink = np.zeros_like(la); ink[...] = (27, 27, 30)
save(Image.fromarray(np.dstack([ink, alpha * 255]).astype("uint8"), "RGBA"), "logo-word.png")

# ---- captcha tiles
tiles = [(659, 381, 876, 546), (889, 381, 1109, 545), (1122, 382, 1341, 545),
         (659, 555, 876, 710), (889, 555, 1109, 710), (1123, 555, 1341, 710),
         (659, 720, 876, 884), (889, 720, 1110, 883), (1123, 720, 1341, 884)]
for k, (x0, y0, x1, y1) in enumerate(tiles):
    save(captcha.crop((x0 + 1, y0 + 1, x1, y1)), f"tile{k}.jpg")

# ---- final illustration row (snow is open at the bottom, so seed only top/left/right)
save(cutout(final.crop((645, 700, 1330, 912)), "tlr"), "treats.png")

# ---- snowman, split into layers so he can wave and bob
box = (1080, 400, 1480, 760)
sm = cutout(robot.crop(box), "tlr")
A = np.asarray(sm).astype(float)
h, w = A.shape[:2]
yy, xx = np.mgrid[0:h, 0:w]
rgb = A[..., :3]
isblue = (rgb[..., 2] - rgb[..., 0] > 50) & (rgb[..., 2] > 150)

def layer(mask):
    L = A.copy(); L[..., 3] = L[..., 3] * mask
    return Image.fromarray(L.astype("uint8"), "RGBA")

# excited lines: blue strokes upper-left of the head
lines = np.zeros((h, w), bool); lines[10:90, 70:170] = True; lines &= isblue
lines = nd.binary_dilation(lines, iterations=2)
# head: circle + carrot nose, cut off where the scarf begins in each column
cx, cy, r = 207, 113, 66
head = ((xx - cx) ** 2 + (yy - cy) ** 2 < r ** 2)
head |= (xx > 118) & (xx < 210) & (yy > 95) & (yy < 135)          # nose
scarf_top = np.full(w, h)
for x in range(w):
    ys = np.where(isblue[120:200, x])[0]
    if len(ys): scarf_top[x] = 120 + ys[0]
head &= yy < scarf_top[None, :] - 5
head &= ~lines
# arms: traced by hand; each ends where it meets the body outline (its pivot)
def poly(points):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon(points, fill=255)
    return np.asarray(m) > 0
armL = poly([(50, 148), (100, 148), (112, 195), (119, 206), (116, 213), (110, 214), (97, 205), (50, 195)])
armR = poly([(288, 196), (310, 128), (372, 128), (372, 192), (320, 190), (296, 206), (292, 210)])
# snow piles in front: everything below the top outline of the two mounds
front = poly([(0, 360), (0, 331), (12, 328), (30, 314), (50, 308), (65, 294), (85, 286), (105, 289),
              (113, 307), (140, 308), (165, 316), (195, 334), (215, 341), (245, 324), (280, 308),
              (298, 294), (330, 293), (352, 308), (385, 326), (400, 331), (400, 360)])
body = ~(head | lines | armL | armR | front)
# a soft snow disc behind the head hides any seam when the head tilts
B = A.copy(); B[..., 3] = B[..., 3] * body
disc = ((xx - cx) ** 2 + (yy - cy) ** 2 < (r - 7) ** 2) & (B[..., 3] < 128)
B[disc] = (250, 248, 244, 255)
save(Image.fromarray(B.astype("uint8"), "RGBA"), "snow-body.png")
save(layer(head), "snow-head.png")
save(layer(armL), "snow-arm-l.png")
save(layer(armR), "snow-arm-r.png")
save(layer(lines), "snow-lines.png")
save(layer(front & ~(armL | armR)), "snow-front.png")
save(sm, "snowman.png")

# ---- final-screen treats split into layers: the steam is redrawn live in SVG,
# and the gingerbread man is cut out so he can sway
T = np.asarray(Image.open(OUT / "treats.png")).astype(float)
th, tw = T.shape[:2]
ty, tx = np.mgrid[0:th, 0:tw]
base = T.copy()
base[0:97, 162:215, 3] = 0                       # printed steam above the mug (redrawn live)
base[0:80, 157:162, 3] = 0
r_, g_, b_ = T[..., 0], T[..., 1], T[..., 2]
tan = (r_ > 190) & (g_ > 130) & (g_ < 215) & (b_ < 160) & (r_ - b_ > 60)
tan &= (tx > 515) & (ty > 55)
tan = nd.binary_opening(tan, iterations=1)
lab, n = nd.label(tan)
sizes = nd.sum(tan, lab, range(1, n + 1))
body = np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz > 25])   # every patch of cookie
body = nd.binary_fill_holes(nd.binary_closing(body, iterations=3))
lumG = T[..., :3].mean(2)
ginger = nd.binary_dilation(body, iterations=6) & (T[..., 3] > 0) & (body | (lumG < 170))
ginger = nd.binary_fill_holes(ginger)
blue = (b_ - r_ > 40)
ginger &= ~blue & (ty < 200)
G = T.copy(); G[..., 3] = G[..., 3] * ginger
halo = nd.binary_dilation(body, iterations=8) & ~ginger & (ty < 178)   # pale fringe left behind him
base[..., 3] = base[..., 3] * ~(ginger | halo)
save(Image.fromarray(base.astype("uint8"), "RGBA"), "treats-base.png")
save(Image.fromarray(G.astype("uint8"), "RGBA"), "treats-ginger.png")
ys, xs = np.where(ginger)
print("ginger bbox", xs.min(), ys.min(), xs.max(), ys.max())
