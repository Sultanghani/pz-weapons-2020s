import sys, numpy as np
from PIL import Image, ImageDraw
from build_urgi import STRIP, VAR, Y0
SS = 4
BASE = (70, 72, 79); DARK = (18, 19, 22); HI = (104, 107, 116)

def region(w, h, seed):
    rng = np.random.default_rng(seed)
    a = np.zeros((h * SS, w * SS, 3)) + BASE
    g = np.linspace(-1, 1, w * SS); a += (8 * (1 - g ** 2) - 4)[None, :, None]
    a += rng.normal(0, 2.5, (h, w, 1)).repeat(SS, 0).repeat(SS, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def edges(d, w, h):
    d.line([(0, 0), (0, h * SS)], fill=HI, width=SS)
    d.line([(w * SS - SS, 0), (w * SS - SS, h * SS)], fill=(40, 43, 48), width=SS)

def slots(img, n, slot_len, slot_w):
    w, h = img.size[0] // SS, img.size[1] // SS; d = ImageDraw.Draw(img)
    pitch = slot_len * 1.25; total = n * pitch - (pitch - slot_len); start = (h - total) / 2; cx = w / 2
    for i in range(n):
        y0 = start + i * pitch
        box = [(cx - slot_w / 2) * SS, y0 * SS, (cx + slot_w / 2) * SS, (y0 + slot_len) * SS]; r = slot_w / 2 * SS
        d.rounded_rectangle([box[0] + SS, box[1] + SS * 1.5, box[2] + SS, box[3] + SS * 1.5], r, fill=HI)
        d.rounded_rectangle(box, r, fill=DARK)
    edges(d, w, h); return img

def rail_top(img, pitch):
    w, h = img.size[0] // SS, img.size[1] // SS; d = ImageDraw.Draw(img); y = 6
    while y + pitch * 0.45 < h - 6:
        d.rectangle([1.5 * SS, y * SS, (w - 1.5) * SS, (y + pitch * 0.45) * SS], fill=(26, 28, 32))
        d.line([(1.5 * SS, (y + pitch * 0.45) * SS), ((w - 1.5) * SS, (y + pitch * 0.45) * SS)], fill=HI, width=SS); y += pitch
    edges(d, w, h); return img

def rail_side(img, pitch):
    w, h = img.size[0] // SS, img.size[1] // SS; d = ImageDraw.Draw(img); y = 6
    while y + pitch * 0.45 < h - 6:
        d.rectangle([0, y * SS, w * 0.55 * SS, (y + pitch * 0.45) * SS], fill=(26, 28, 32)); y += pitch
    edges(d, w, h); return img

def plain(img):
    w, h = img.size[0] // SS, img.size[1] // SS; edges(ImageDraw.Draw(img), w, h); return img

def paint(var, out):
    tex = Image.open('../m4/tex.png').convert('RGBA')
    hg = VAR[var]['y1'] - Y0; n = VAR[var]['slots']
    def sz(k): u0, u1, v0, v1 = STRIP[k]; return u0, v0, u1, v1, u1 - u0, v1 - v0
    jobs = {}
    for k in ('side', 'chamfer', 'rail_top', 'rail_side', 'cap'):
        x0, y0, x1, y1, w, h = sz(k); ppu = h / hg
        if k == 'side': fn = lambda im, ppu=ppu: slots(im, n, 0.0194 * ppu, 12)
        elif k == 'rail_top': fn = lambda im, ppu=ppu: rail_top(im, 0.006 * ppu)
        elif k == 'rail_side': fn = lambda im, ppu=ppu: rail_side(im, 0.006 * ppu)
        else: fn = plain
        jobs[k] = ((x0, y0, x1, y1), fn)
    for i, (k, ((x0, y0, x1, y1), fn)) in enumerate(jobs.items()):
        w, h = x1 - x0, y1 - y0
        im = fn(region(w, h, i)).resize((w, h), Image.LANCZOS)
        tex.paste(im.convert('RGBA'), (x0, y0))
    tex.save(out)

if __name__ == '__main__':
    for v in 'SL': paint(v, 'M4A1_URGI_%s.png' % v)
