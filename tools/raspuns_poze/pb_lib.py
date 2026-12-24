"""Part B building blocks: photos on a padded canvas, Ken Burns views given as (focus point in the photo -> screen point, zoom), tracks."""
import os, math, json
import numpy as np
from PIL import Image, ImageOps, ImageFilter, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
ROOT = os.environ.get('TD_WORK', '/home/claude/work')   # photos (z1/, z2/), clip_sdr.mp4, pb/ (3D frames, Part B), build/, vo_pick/
B3D = os.environ.get('TD_B3D', '/home/claude/b3d/out')       # frames rendered by shot.py
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts') + '/'
_cache = {}


def load_photo(rel, pad=(0, 0, 0, 0), rot=0):
    """EXIF-rotated photo, sRGB, on a canvas padded (l, t, r, b) with a blurred, darkened mirror of its own edges."""
    key = (rel, pad, rot)
    if key in _cache: return _cache[key]
    im = srgb(ImageOps.exif_transpose(Image.open(os.path.join(ROOT, rel))))
    if rot: im = im.rotate(rot, expand=True)
    l, t, r, b = pad
    if any(pad):
        a = np.asarray(im)
        p = np.pad(a, ((t, b), (l, r), (0, 0)), mode='reflect')
        pim = Image.fromarray(p)
        q = pim.resize((pim.width // 8, pim.height // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(9)).resize(pim.size, Image.BILINEAR)
        q = Image.eval(q, lambda v: int(v * 0.34))
        m = Image.new('L', pim.size, 0); ImageDraw.Draw(m).rectangle([l + 40, t + 40, l + im.width - 41, t + im.height - 41], fill=255)
        m = m.resize((m.width // 8, m.height // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7)).resize(pim.size, Image.BILINEAR)
        full = Image.new('L', pim.size, 0); ImageDraw.Draw(full).rectangle([l, t, l + im.width - 1, t + im.height - 1], fill=255)
        im2 = Image.composite(pim, q, m)
    else:
        im2 = im
    _cache[key] = (im2, (l, t), im.size)
    return _cache[key]


def srgb(im):
    """convert an embedded colour profile to sRGB once on load."""
    icc = im.info.get('icc_profile')
    if icc:
        try:
            import io
            from PIL import ImageCms
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc)); name = (ImageCms.getProfileDescription(src) or '').lower()
            if 'srgb' not in name: im = ImageCms.profileToProfile(im.convert('RGB'), src, ImageCms.createProfile('sRGB'), outputMode='RGB')
        except Exception as e: print('icc skipped:', e)
    return im.convert('RGB')


class View:
    """f = focus point in photo pixels (unpadded), s = where it sits on screen, z = screen px per photo px."""
    def __init__(self, f, s, z): self.f, self.s, self.z = tuple(f), tuple(s), float(z)
    def box(self):
        x0 = self.f[0] - self.s[0] / self.z; y0 = self.f[1] - self.s[1] / self.z
        return (x0, y0, x0 + W / self.z, y0 + H / self.z)
    def to_screen(self, p): x0, y0, _, _ = self.box(); return ((p[0] - x0) * self.z, (p[1] - y0) * self.z)
    def from_screen(self, X, Y): x0, y0, _, _ = self.box(); return (X / self.z + x0, Y / self.z + y0)


def ease(u, kind='io'):
    u = min(1.0, max(0.0, u))
    if kind == 'lin': return u
    if kind == 'out': return 1 - (1 - u) ** 3
    if kind == 'soft': return u * u * (3 - 2 * u)
    return u * u * u * (u * (6 * u - 15) + 10)


def mix(a, b, u):
    """interpolate two views: zoom geometrically, focus and screen point linearly."""
    z = a.z * (b.z / a.z) ** u
    return View([a.f[i] + (b.f[i] - a.f[i]) * u for i in (0, 1)], [a.s[i] + (b.s[i] - a.s[i]) * u for i in (0, 1)], z)


def fit(photo, view):
    """shift a view so its crop box lies inside the (padded) canvas; zoom is kept. Returns the adjusted view."""
    im, (ox, oy), _ = photo
    x0, y0, x1, y1 = view.box(); dx = dy = 0.0
    if x1 - x0 > im.width + 1 or y1 - y0 > im.height + 1: raise ValueError(f'crop {x1 - x0:.0f}x{y1 - y0:.0f} larger than canvas {im.size}')
    if x0 + ox < 0: dx = -(x0 + ox)
    elif x1 + ox > im.width: dx = im.width - (x1 + ox)
    if y0 + oy < 0: dy = -(y0 + oy)
    elif y1 + oy > im.height: dy = im.height - (y1 + oy)
    return View((view.f[0] + dx, view.f[1] + dy), view.s, view.z) if (dx or dy) else view


def render(photo, view, size=(W, H), resample=Image.BICUBIC):
    im, (ox, oy), _ = photo
    x0, y0, x1, y1 = view.box(); bx = (x0 + ox, y0 + oy, x1 + ox, y1 + oy)
    assert bx[0] >= -0.5 and bx[1] >= -0.5 and bx[2] <= im.width + 0.5 and bx[3] <= im.height + 0.5, f'view outside canvas: {bx} vs {im.size}'
    bx = (max(0, bx[0]), max(0, bx[1]), min(im.width, bx[2]), min(im.height, bx[3]))
    return im.resize(size, resample, box=bx, reducing_gap=2.0)


def font(size, name='Montserrat_800ExtraBold.ttf'):
    return ImageFont.truetype(FONTS + name, size)


def grid(img, step=135, scale=None):
    """screen-coordinate grid for placing notes (labels in 1080x1920 units)."""
    im = img.copy(); d = ImageDraw.Draw(im); s = im.width / W; f = font(max(10, int(22 * s)))
    for x in range(0, W + 1, step):
        d.line([(x * s, 0), (x * s, im.height)], fill=(255, 255, 0), width=1); d.text((x * s + 2, 2), str(x), fill=(255, 255, 0), font=f)
    for y in range(0, H + 1, step):
        d.line([(0, y * s), (im.width, y * s)], fill=(0, 255, 255), width=1); d.text((2, y * s + 2), str(y), fill=(0, 255, 255), font=f)
    return im
