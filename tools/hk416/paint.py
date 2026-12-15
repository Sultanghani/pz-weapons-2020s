import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = (62, 68, 74)
DARK = (16, 18, 21)
HI = (96, 104, 112)
SS = 4  # supersampling


def region(w, h, seed):
    rng = np.random.default_rng(seed)
    a = np.zeros((h * SS, w * SS, 3)) + BASE
    # soft vertical shading across the strip (hand-painted look like Brita)
    g = np.linspace(-1, 1, w * SS)
    a += (8 * (1 - g ** 2) - 4)[None, :, None]
    n = rng.normal(0, 2.5, (h, w, 1)).repeat(SS, 0).repeat(SS, 1)
    a += n
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def edge_lines(d, w, h, hi=True):
    d.line([(0, 0), (0, h * SS)], fill=HI if hi else DARK, width=SS)
    d.line([(w * SS - SS, 0), (w * SS - SS, h * SS)], fill=(36, 40, 44), width=SS)


def slots(img, n, slot_len, slot_w, margin_hint):
    w, h = img.size[0] // SS, img.size[1] // SS
    d = ImageDraw.Draw(img)
    pitch = slot_len * 1.25
    total = n * pitch - (pitch - slot_len)
    start = (h - total) / 2
    cx = w / 2
    for i in range(n):
        y0 = start + i * pitch
        box = [(cx - slot_w / 2) * SS, y0 * SS, (cx + slot_w / 2) * SS, (y0 + slot_len) * SS]
        r = slot_w / 2 * SS
        # bevel highlight (lower/right lip) then the dark hole
        hb = [box[0] + SS, box[1] + SS * 1.5, box[2] + SS, box[3] + SS * 1.5]
        d.rounded_rectangle(hb, r, fill=HI)
        d.rounded_rectangle(box, r, fill=DARK)
    edge_lines(d, w, h)
    return img


def rail_top(img, pitch):
    w, h = img.size[0] // SS, img.size[1] // SS
    d = ImageDraw.Draw(img)
    y = 6
    while y + pitch * 0.45 < h - 6:
        d.rectangle([1.5 * SS, y * SS, (w - 1.5) * SS, (y + pitch * 0.45) * SS], fill=(24, 27, 30))
        d.line([(1.5 * SS, (y + pitch * 0.45) * SS), ((w - 1.5) * SS, (y + pitch * 0.45) * SS)], fill=HI, width=SS)
        y += pitch
    edge_lines(d, w, h)
    return img


def rail_side(img, pitch):
    w, h = img.size[0] // SS, img.size[1] // SS
    d = ImageDraw.Draw(img)
    y = 6
    # u0 = rail edge at top of rail (outer), notch occupies the upper ~55% of the side
    while y + pitch * 0.45 < h - 6:
        d.rectangle([0, y * SS, w * 0.55 * SS, (y + pitch * 0.45) * SS], fill=(24, 27, 30))
        y += pitch
    edge_lines(d, w, h)
    return img


def plain(img):
    w, h = img.size[0] // SS, img.size[1] // SS
    edge_lines(ImageDraw.Draw(img), w, h)
    return img


def paint(variant, out):
    tex = Image.open('tex.png').convert('RGBA')
    hpx = 456
    if variant == 'S':
        units = 0.260922 - 0.1154
        nslot = 5
    else:
        units = 0.354422 - 0.1154
        nslot = 9
    ppu = hpx / units
    slot_len = 0.0194 * ppu
    teeth = 0.006 * ppu
    parts = {
        'side': ((3, 163, 72, 619), lambda im: slots(im, nslot, slot_len, 14, 20)),
        'bottom': ((75, 163, 111, 619), lambda im: slots(im, nslot, slot_len, 15, 20)),
        'rail_top': ((709, 563, 745, 1014), lambda im: rail_top(im, teeth)),
        'rail_side': ((749, 563, 775, 1014), lambda im: rail_side(im, teeth)),
        'chamfer': ((779, 563, 813, 1014), plain),
        'cap': ((850, 230, 898, 260), plain),
    }
    for i, (k, ((x0, y0, x1, y1), fn)) in enumerate(parts.items()):
        w, h = x1 - x0, y1 - y0
        im = fn(region(w, h, i))
        im = im.resize((w, h), Image.LANCZOS)
        tex.paste(im.convert('RGBA'), (x0, y0))
    tex.save(out)


if __name__ == '__main__':
    paint(sys.argv[1], sys.argv[2])
