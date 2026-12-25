"""Paints each character's face (eyes, brows, mouth, blush) as a transparent decal.

The decal covers head-local x and z from -0.8 to 0.8 and is projected on from the front.
Beside `face.png` goes `face_deep.png`: how far each point lies under the surface of the eye.
"""
import math
import os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

N = 2048
EXT = 0.8


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def px(x, z):
    return ((x + EXT) / (2 * EXT) * N, (EXT - z) / (2 * EXT) * N)


def bez(a, b, c, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(tuple((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * b[k] + t * t * c[k] for k in (0, 1)))
    return out


def stroke(img, pts, widths, col):
    """A brush stroke whose width follows `widths` (start, middle, end) in head units."""
    d = ImageDraw.Draw(img)
    n = len(pts) - 1
    for i in range(n):
        for s in range(8):
            u = (i + s / 8) / n
            x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * s / 8
            z = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * s / 8
            a, b, c = widths
            w = a + (b - a) * u * 2 if u < .5 else b + (c - b) * (u - .5) * 2
            r = w / 2 * N / (2 * EXT)
            X, Y = px(x, z)
            d.ellipse((X - r, Y - r, X + r, Y + r), fill=col)


def ell(d, x, z, rx, rz, col):
    a, b = px(x - rx, z + rz), px(x + rx, z - rz)
    d.ellipse((*a, *b), fill=col)


def shut(img, side, c):
    """A closed eye: a soft downward curve with lashes."""
    ex, z, lash = side * c.get('ex', .275), c.get('ez', -.145) - .045, (*rgb(c['lash']), 255)
    up = c.get('happy', 0) * .12
    stroke(img, bez((ex - side * .14, z), (ex, z - .1 + up * 1.9), (ex + side * .15, z + .01)), (.012, .03, .026), lash)
    for a, b in (((.15, .01), (.2, .0)), ((.115, -.02), (.16, -.05))):
        stroke(img, bez((ex + side * a[0], z + a[1]), (ex + side * (a[0] + b[0]) / 2, z + (a[1] + b[1]) / 2 - .006), (ex + side * b[0], z + b[1])), (.02, .013, .003), lash)
    brow(img, side, c, ex, -.012)


def brow(img, side, c, ex, dz=0):
    bz = c.get('bz', .115) + dz + c.get('browup', {}).get(side, 0)
    bi, bo = c.get('brow', (0, 0))
    stroke(img, bez((ex - side * .115, bz + bi), (ex, bz + .045 + (bi + bo) / 2), (ex + side * .13, bz + bo)),
           (.02, .017, .004), (*rgb(c['browcol']), 255))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def fibres(a, r, seed):
    """Fine threads running out from the pupil, 0 .. 1: noise around the circle that drifts a little on the way out."""
    rnd = np.random.default_rng(seed)
    out = 0
    for n, amp in ((9, .5), (17, .7), (31, .9), (47, .7), (71, .45)):
        p, q = rnd.uniform(0, 2 * np.pi, 2)
        out = out + amp * np.sin(n * a + p + .9 * np.sin(5 * r + q))
    return smooth(-1.1, 1.7, out)


def glows(c):
    """Red eyes give off their own light."""
    r, g, b = rgb(c['iris'][1])
    return r > 2.5 * max(g, b)


def eye(img, deep, lit, side, c):
    """An open eye. `deep` collects how far the iris lies under the surface, 0 .. 1 (see kit.picture);
    `lit` what a red one sheds."""
    if side in c.get('patch', ()):                         # lost, and covered by an eyepatch
        return brow(img, side, c, side * c.get('ex', .275), -.03)
    if side in c.get('shut', ()):
        return shut(img, side, c)
    ex, ez, w, h = side * c.get('ex', .275), c.get('ez', -.145), .162, c.get('eh', .175) * 1.09
    lid = c.get('lid', 0)            # 0 wide open .. 1 closed
    tilt = c.get('tilt', .015)       # outer corner lift
    top = ez + h * (1 - lid * 1.4)
    inn, out = (ex - side * w, ez + h * .25 * (1 - lid)), (ex + side * w * 1.02, ez + h * .2 * (1 - lid) + tilt)
    upper = bez(inn, (ex + side * .015, 2 * top - (inn[1] + out[1]) / 2), out)
    low = ez - h * 1.01
    lower = bez(out, (out[0] - side * .012, low + h * .10), (ex + side * .02, low), 20) + bez((ex + side * .02, low), (inn[0] + side * .03, low + h * .06), inn, 20)
    mask = Image.new('L', img.size, 0)
    ImageDraw.Draw(mask).polygon([px(*p) for p in upper + lower], fill=255)

    # a soft hollow around the eye, so that it sits in the face instead of on it
    hollow = Image.new('RGBA', img.size, (190, 104, 96, 0))
    hollow.putalpha(mask.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * .34)))
    img.alpha_composite(hollow)

    if glows(c):                                          # its light on the skin around it
        for blur, much in ((70, .55), (26, .45)):
            halo = Image.new('RGBA', img.size, (255, 52, 40, 0))
            halo.putalpha(mask.filter(ImageFilter.GaussianBlur(blur)).point(lambda v, much=much: int(v * much)))
            img.alpha_composite(halo)
        shed = mask.filter(ImageFilter.GaussianBlur(60))
        lit.paste((74, 9, 5), (0, 0), shed)

    # everything inside the lids is worked out per pixel on a tile around the eye
    x0, y0 = (int(v) for v in px(ex - w - .05, ez + h + .08))
    x1, y1 = (int(v) for v in px(ex + w + .05, ez - h - .05))
    X, Z = np.meshgrid((np.arange(x0, x1) + .5) / N * 2 * EXT - EXT, EXT - (np.arange(y0, y1) + .5) / N * 2 * EXT)
    dark, mid, light = (np.array(rgb(k), float) for k in c['iris'])
    ix, iz, rx, rz = ex - side * .008, ez - .006, .122, h * .95
    u, v = (X - ix) / rx, (Z - iz) / rz
    r, a = np.hypot(u, v), np.arctan2(v, u * side)
    edge = 1.6 / N * 2 * EXT / rx                     # about one and a half pixels, to keep the rims smooth

    def lay(col, amount):
        nonlocal pic
        k = np.clip(amount, 0, 1)[..., None]
        pic = pic * (1 - k) + np.asarray(col, float) * k

    def spot(x, z, sx, sz, turn=0, soft=.12):
        """An oval catchlight, 1 inside and 0 outside."""
        q = math.radians(turn)
        dx, dz = X - ix - x, Z - iz - z
        return 1 - smooth(1 - soft, 1 + soft, np.hypot((dx * math.cos(q) + dz * math.sin(q)) / sx, (dz * math.cos(q) - dx * math.sin(q)) / sz))

    lidline = np.interp(X, *zip(*sorted(upper)))
    under = lidline - Z                               # how far below the upper lid

    # the white: a ball, so it darkens towards the lids and corners
    pic = np.ones((*X.shape, 3)) * (253, 251, 253)
    lay((176, 168, 206), .60 * smooth(.62, 1.12, np.hypot((X - ex) / w, (Z - ez) / h)))
    lay((238, 150, 150), .55 * np.exp(-(((X - inn[0]) / .035) ** 2 + ((Z - inn[1] + .02) / .05) ** 2)))
    lay(dark * .6, .34 * (1 - smooth(1.0, 1.22, r)))      # the iris darkens the white around it

    # the iris, from the back forwards
    iris = 1 - smooth(1 - edge, 1 + edge, r)
    t = np.clip((1 - v) / 2, 0, 1)[..., None]
    base = np.where(t < .5, dark + (mid - dark) * t * 2, mid + (light - mid) * (t * 2 - 1))
    white = pic
    pic = base
    f = fibres(a, r, 7)
    zone = smooth(.38, .52, r) * (1 - smooth(.80, .95, r))
    lay(light, zone * f * (.26 + .34 * t[..., 0]))
    lay(dark * .75, zone * (1 - f) * .42)
    ring = .56 + .035 * np.sin(23 * a) * f                 # the crinkled inner ring around the pupil
    lay(light, .42 * np.exp(-((r - ring) / .045) ** 2) * (.35 + .65 * t[..., 0]))
    lay(dark * .5, .5 * np.exp(-((r - ring + .085) / .05) ** 2))
    glow = np.exp(-((r - .70) / .17) ** 2) * smooth(.05, -.75, v)      # light that came in at the top and pools at the bottom
    lay(np.minimum(light * .6 + 125, 255), .85 * glow * (.72 + .28 * f))
    lay(dark * .42, .92 * smooth(.80, .99, r))             # the dark outer rim
    pr = np.hypot(u / .40, (v - .03) / .43)
    lay(dark * .5, .55 * (1 - smooth(.95, 1.35, pr)))
    lay(dark * .20 + (6, 4, 12), 1 - smooth(.93, 1.05, pr))
    lay(mid, .34 * np.exp(-((pr - .72) / .16) ** 2) * smooth(-.05, -.42, v))      # the far wall of the pupil
    pic = white * (1 - iris[..., None]) + pic * iris[..., None]
    if glows(c):
        heat = iris * smooth(.88, 1.25, pr)
        lay((255, 74, 52), .30 * heat * f)
        lay((255, 150, 140), .34 * (1 - iris))            # the white of the eye catches it too
        fire = np.concatenate([pic * (.45 + .55 * f[..., None]), np.zeros((*X.shape, 1))], 2) * heat[..., None]

    # the upper lid's shadow falls across everything
    lay(dark * .25 + (18, 8, 26), .72 * np.exp(-np.maximum(under - .012, 0) / .030))

    # catchlights, brightest last
    k = .42 - lid * .7
    lay((255, 255, 255), iris * .20 * (1 - smooth(.74, .80, r)) * smooth(.60, .66, np.hypot(u + .22, v + .30)) * smooth(0, .3, v))
    lay((255, 255, 255), .22 * spot(-.040, rz * k, .052, .060, 18, .35))
    lay((255, 255, 255), spot(-.042, rz * k, .035, .044, 18))
    lay((255, 255, 255), .92 * spot(.050, -rz * .44, .017, .021, 18))
    lay((255, 255, 255), .80 * spot(.026, -rz * .64, .008, .009))
    lay((255, 255, 255), .75 * spot(-.004, rz * k + .030, .009, .010))
    tile = Image.fromarray(np.clip(pic, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    ball = Image.new('RGBA', img.size)
    ball.paste(tile, (x0, y0))
    img.paste(ball, (0, 0), mask.filter(ImageFilter.GaussianBlur(1.5)))
    if glows(c):
        fire = fire * (1 - .8 * np.exp(-np.maximum(under - .012, 0) / .030))[..., None]
        sheet = Image.new('RGB', img.size)
        sheet.paste(Image.fromarray(np.clip(fire[..., :3], 0, 255).astype(np.uint8), 'RGB'), (x0, y0))
        lit.paste(sheet, (0, 0), mask)

    # a bowl: nothing at the lids, full depth over the iris
    bowl = mask.filter(ImageFilter.GaussianBlur(52)).point(lambda q: max(0, min(255, int((q - 150) * 2.8))))
    deep.paste(255, (0, 0), ImageChops.multiply(bowl, mask))

    lash = (*rgb(c['lash']), 255)
    sheen = (*(int(p + (q - p) * .42) for p, q in zip(rgb(c['lash']), rgb(c['browcol']))), 255)
    # the wet edge of the lower lid
    stroke(img, lower[3:38], (.004, .010, .004), (*rgb('#f3b3a8'), 255))
    stroke(img, [(x, z + .003) for x, z in lower[8:30]], (.001, .003, .001), (255, 246, 244, 255))
    stroke(img, upper, (.014, .038, .034), lash)
    for k0, (dx, dz) in ((0, (.062, .030)), (4, (.050, .052)), (9, (.034, .062))):       # the outer lashes
        q = upper[-1 - k0]
        stroke(img, bez((q[0], q[1] + .004), (q[0] + side * dx * .55, q[1] + dz * .30), (q[0] + side * dx, q[1] + dz)), (.030 - k0 * .0012, .017, .003), lash)
    stroke(img, [(x, z + .007) for x, z in upper[9:33]], (.001, .008, .001), sheen)
    stroke(img, [(x, z - .005) for x, z in lower[3:19]], (.002, .011, .001), lash)
    for i in (8, 12):                                      # and two small ones below
        q = lower[i]
        stroke(img, bez((q[0], q[1] - .004), (q[0] + side * .010, q[1] - .014), (q[0] + side * .024, q[1] - .022)), (.008, .006, .002), lash)
    # crease above the lid
    stroke(img, [(x, z + .040) for x, z in upper[8:34]], (.002, .008, .002), (*rgb('#c07a70'), 210))

    brow(img, side, c, ex)


def deep_path(path):
    return path[:-4] + '_deep.png'


def paint(c, path):
    deep = Image.new('L', (N, N), 0)
    lit = Image.new('RGB', (N, N))
    img = Image.new('RGBA', (N, N), (*rgb('#f7c9b4'), 0))
    blush = Image.new('RGBA', img.size, (*rgb(c.get('blush', '#f08a8a')), 0))
    for s in (-1, 1):
        ell(ImageDraw.Draw(blush), s * .39, -.33, .105, .05, (*rgb(c.get('blush', '#f08a8a')), c.get('blusha', 130)))
    img.alpha_composite(blush.filter(ImageFilter.GaussianBlur(26)))
    for s in (-1, 1):
        eye(img, deep, lit, s, c)
    lip = (*rgb(c['lip']), 255)
    kind, mz = c['mouth'], -.435
    if kind == 'none':
        pass
    elif kind == 'open':
        d = ImageDraw.Draw(img)
        shape = bez((-.062, mz + .012), (0, mz - .004), (.062, mz + .012)) + bez((.062, mz + .012), (0, mz - .125), (-.062, mz + .012))
        d.polygon([px(*p) for p in shape], fill=(*rgb('#8c2f3c'), 255))
        ell(d, 0, mz - .038, .03, .014, (*rgb('#f08c90'), 255))
        stroke(img, bez((-.068, mz + .016), (0, mz - .006), (.068, mz + .016)), (.008, .011, .008), lip)
    elif kind in ('yawn', 'gasp'):
        r = (.062, .085) if kind == 'yawn' else (.034, .046)
        ell(ImageDraw.Draw(img), 0, mz - .02, r[0] + .01, r[1] + .01, lip)
        ell(ImageDraw.Draw(img), 0, mz - .02, *r, (*rgb('#7a2634'), 255))
        ell(ImageDraw.Draw(img), 0, mz - .02 - r[1] * .5, r[0] * .62, r[1] * .36, (*rgb('#f08c90'), 255))
    elif kind == 'smirk':
        stroke(img, bez((-.065, mz - .006), (.04, mz - .052), (.118, mz + .052)), (.007, .020, .011), lip)
        stroke(img, bez((.108, mz + .076), (.142, mz + .058), (.136, mz + .026)), (.005, .012, .004), lip)
    elif kind == 'tongue':
        ell(ImageDraw.Draw(img), .012, mz - .032, .026, .034, (*rgb('#e8747e'), 255))
        stroke(img, bez((.012, mz - .02), (.012, mz - .035), (.013, mz - .048)), (.003, .005, .003), (*rgb('#b84a58'), 255))
        stroke(img, bez((-.07, mz + .018), (.005, mz - .034), (.076, mz + .026)), (.006, .013, .006), lip)
    elif kind == 'firm':                                   # set, and giving nothing away
        stroke(img, bez((-.052, mz - .006), (.004, mz + .010), (.060, mz + .004)), (.005, .013, .007), lip)
        stroke(img, bez((-.020, mz - .040), (.004, mz - .046), (.026, mz - .040)), (.002, .006, .002), (*rgb('#d99a88'), 255))
    elif kind == 'o':
        ell(ImageDraw.Draw(img), 0, mz, .022, .026, lip)
        ell(ImageDraw.Draw(img), 0, mz - .004, .012, .014, (*rgb('#8c2f3c'), 255))
    elif kind == 'lips':
        d = ImageDraw.Draw(img)
        up = bez((-.062, mz), (-.03, mz + .034), (0, mz + .012)) + bez((0, mz + .012), (.03, mz + .034), (.062, mz))
        d.polygon([px(*p) for p in up + bez((.062, mz), (0, mz - .062), (-.062, mz))], fill=lip)
        stroke(img, bez((-.06, mz), (0, mz - .008), (.06, mz)), (.004, .007, .004), (*(int(v * .5) for v in lip[:3]), 255))
    else:
        stroke(img, bez((-.06, mz + .012), (.005, mz - .032), (.066, mz + .02)), (.005, .013, .005), lip)
    if c.get('mole'):
        ell(ImageDraw.Draw(img), .115, -.485, .009, .009, (40, 20, 20, 255))
    if c.get('soot'):                                      # smoke from the Caldera
        smoke = Image.new('RGBA', img.size, (*rgb('#4a3038'), 0))
        for x, z, rx, rz, v in ((-.37, -.425, .075, .024, 170), (-.29, -.455, .045, .015, 150), (.43, -.415, .050, .020, 160)):
            ell(ImageDraw.Draw(smoke), x, z, rx, rz, (*rgb('#4a3038'), v))
        img.alpha_composite(smoke.filter(ImageFilter.GaussianBlur(11)))
    if c.get('freckles'):
        for s in (-1, 1):
            for dx, dz in ((0, 0), (.04, .018), (-.04, .014)):
                ell(ImageDraw.Draw(img), s * .43 + dx, -.395 + dz, .008, .008, (*rgb('#c98660'), 200))
    img.save(path)
    deep.resize((N // 2, N // 2), Image.LANCZOS).save(deep_path(path))
    if lit.getbbox():
        lit.resize((N // 2, N // 2), Image.LANCZOS).save(path[:-4] + '_glow.png')
    elif os.path.exists(path[:-4] + '_glow.png'):
        os.remove(path[:-4] + '_glow.png')
