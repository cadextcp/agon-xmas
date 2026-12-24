"""Shared pixel helpers. Colours are RGB levels 0..3 (the Agon has 64)."""
import numpy as np

BAYER = np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],
                  [60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],
                  [15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]]) / 64.0

class Canvas:
    """Float RGB levels plus alpha. Fractional levels are Bayer-dithered."""
    def __init__(self, w, h, ox=0, oy=0):
        self.w, self.h, self.ox, self.oy = w, h, ox, oy
        self.rgb = np.zeros((h, w, 3)); self.a = np.zeros((h, w), bool)
    def put(self, x, y, c):
        x = int(x) - self.ox; y = int(y) - self.oy
        if 0 <= x < self.w and 0 <= y < self.h:
            self.rgb[y, x] = c; self.a[y, x] = True
    def add(self, x, y, c):
        x = int(x) - self.ox; y = int(y) - self.oy
        if 0 <= x < self.w and 0 <= y < self.h:
            self.rgb[y, x] = np.clip(self.rgb[y, x] + c, 0, 3)
    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.put(x, y, c)
    def bytes2222(self):
        ys, xs = np.mgrid[0:self.h, 0:self.w]
        d = BAYER[(ys + self.oy) % 8, (xs + self.ox) % 8][..., None]
        q = np.clip(np.floor(self.rgb + d * 0.999), 0, 3).astype(np.uint8)
        v = q[..., 0] | (q[..., 1] << 2) | (q[..., 2] << 4) | 0xC0
        return np.where(self.a, v, 0).astype(np.uint8)

def to_image(b, bg=(60, 60, 90)):
    from PIL import Image
    o = np.zeros(b.shape + (3,), np.uint8)
    for i in range(3): o[..., i] = ((b >> (2 * i)) & 3) * 85
    o[(b & 0xC0) == 0] = bg
    return Image.fromarray(o)

def smooth_noise(n, step, rng):
    p = rng.random(n // step + 3); x = np.arange(n) / step; i = x.astype(int); f = x - i
    f = f * f * (3 - 2 * f); return p[i] * (1 - f) + p[i + 1] * f

def noise2(w, h, step, rng):
    p = rng.random((h // step + 3, w // step + 3))
    y = np.arange(h) / step; x = np.arange(w) / step
    yi, xi = y.astype(int), x.astype(int); fy = (y - yi)[:, None]; fx = (x - xi)[None]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = p[yi][:, xi]; b = p[yi][:, xi + 1]; c = p[yi + 1][:, xi]; d = p[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
