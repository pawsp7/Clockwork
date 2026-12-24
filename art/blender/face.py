"""Paints each character's face (eyes, brows, mouth, blush) as a transparent decal.

The decal covers head-local x and z from -0.8 to 0.8 and is projected on from the front.
"""
from PIL import Image, ImageDraw, ImageFilter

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


def eye(img, side, c):
    if side in c.get('shut', ()):
        return shut(img, side, c)
    ex, ez, w, h = side * c.get('ex', .275), c.get('ez', -.145), .162, c.get('eh', .175) * 1.09
    lid = c.get('lid', 0)            # 0 wide open .. 1 closed
    tilt = c.get('tilt', .015)       # outer corner lift
    top = ez + h * (1 - lid * 1.4)
    inn, out = (ex - side * w, ez + h * .25 * (1 - lid)), (ex + side * w * 1.02, ez + h * .2 * (1 - lid) + tilt)
    upper = bez(inn, (ex + side * .015, 2 * top - (inn[1] + out[1]) / 2), out)
    lower = bez(out, (ex + side * .03, 2 * (ez - h) - ez - h * .1), inn)
    mask = Image.new('L', img.size, 0)
    ImageDraw.Draw(mask).polygon([px(*p) for p in upper + lower], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.5))

    ball = Image.new('RGBA', img.size, (252, 250, 252, 255))
    d = ImageDraw.Draw(ball)
    dark, mid, light = (rgb(k) for k in c['iris'])
    ix, iz, rx, rz = ex - side * .008, ez - .006, .118, h * .93
    ell(d, ix, iz, rx, rz, (*dark, 255))
    # vertical gradient inside the iris
    grad = Image.new('RGBA', (1, 256))
    for y in range(256):
        t = y / 255
        a, b, u = (dark, mid, t / .5) if t < .5 else (mid, light, (t - .5) / .5)
        grad.putpixel((0, y), (*(int(a[k] + (b[k] - a[k]) * u) for k in range(3)), 255))
    a, b = px(ix - rx, iz + rz), px(ix + rx, iz - rz)
    box = tuple(int(v) for v in (*a, *b))
    im = Image.new('L', img.size, 0)
    ell(ImageDraw.Draw(im), ix, iz, rx * .89, rz * .92, 255)
    g = Image.new('RGBA', img.size)
    g.paste(grad.resize((box[2] - box[0], box[3] - box[1])), box[:2])
    ball.paste(g, (0, 0), im)
    ell(d, ix, iz + .012, rx * .42, rz * .46, (*(int(v * .45) for v in dark), 255))
    glow = Image.new('RGBA', img.size)
    ell(ImageDraw.Draw(glow), ix, iz - rz * .62, rx * .55, rz * .2, (*(min(255, v + 50) for v in light), 210))
    ball.alpha_composite(glow.filter(ImageFilter.GaussianBlur(9)))
    # the lid's shadow on the eyeball
    sh = Image.new('RGBA', img.size)
    stroke(sh, [(x, z - .012) for x, z in upper], (.05, .06, .05), (40, 25, 60, 120))
    ball.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(ball)
    ell(d, ix - .042, iz + rz * (.42 - lid * .7), .036, .043, (255, 255, 255, 255))
    ell(d, ix + .046, iz - rz * .42, .017, .02, (255, 255, 255, 235))
    img.paste(ball, (0, 0), mask)

    lash = (*rgb(c['lash']), 255)
    stroke(img, upper, (.014, .036, .032), lash)
    stroke(img, bez(out, (out[0] + side * .02, out[1] + .005), (out[0] + side * .05, out[1] + .035)), (.03, .02, .004), lash)
    stroke(img, bez((out[0] - side * .03, out[1] + .04), (out[0] + side * .01, out[1] + .05), (out[0] + side * .035, out[1] + .078)), (.022, .014, .003), lash)
    stroke(img, lower[4:20], (.012, .009, .003), lash)
    # crease above the lid
    stroke(img, [(x, z + .036) for x, z in upper[10:32]], (.002, .007, .002), (*rgb('#c98d80'), 200))

    brow(img, side, c, ex)


def paint(c, path):
    img = Image.new('RGBA', (N, N), (*rgb('#f7c9b4'), 0))
    blush = Image.new('RGBA', img.size, (*rgb(c.get('blush', '#f08a8a')), 0))
    for s in (-1, 1):
        ell(ImageDraw.Draw(blush), s * .39, -.33, .105, .05, (*rgb(c.get('blush', '#f08a8a')), c.get('blusha', 130)))
    img.alpha_composite(blush.filter(ImageFilter.GaussianBlur(26)))
    for s in (-1, 1):
        eye(img, s, c)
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
    if c.get('freckles'):
        for s in (-1, 1):
            for dx, dz in ((0, 0), (.04, .018), (-.04, .014)):
                ell(ImageDraw.Draw(img), s * .38 + dx, -.32 + dz, .008, .008, (*rgb('#c98660'), 200))
    img.save(path)
