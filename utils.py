
import math, random

def clamp(x, a, b):
    return max(a, min(b, x))

def lerp(a, b, t):
    return a + (b-a)*t

def inv_lerp(a, b, x):
    if b == a: return 0
    return (x - a) / (b - a)

def rnd_unit():
    a = random.random() * math.tau
    return math.cos(a), math.sin(a)

def dist(a, b):
    return math.hypot(a[0]-b[0], a[1]-b[1])

def bresenham_line(x0, y0, x1, y1):
    # Integer grid line (for roads)
    dx = abs(x1-x0)
    dy = -abs(y1-y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    out = []
    while True:
        out.append((x,y))
        if x == x1 and y == y1: break
        e2 = 2*err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return out

class RNG:
    def __init__(self, seed=0):
        self.r = random.Random(seed)
    def choice(self, seq):
        return self.r.choice(seq)
    def uniform(self, a, b):
        return self.r.uniform(a, b)
    def randint(self, a, b):
        return self.r.randint(a, b)
    def random(self):
        return self.r.random()

# Value noise (simple) for terrain/zones without external libs
def value_noise(width, height, scale=16, seed=0):
    rnd = random.Random(seed)
    grid = [[rnd.random() for _ in range(width//scale + 3)] for __ in range(height//scale + 3)]
    def sample(x, y):
        gx = x/scale
        gy = y/scale
        x0 = int(gx)
        y0 = int(gy)
        tx = gx - x0
        ty = gy - y0
        def g(ix, iy):
            return grid[iy][ix]
        a = g(x0, y0)
        b = g(x0+1, y0)
        c = g(x0, y0+1)
        d = g(x0+1, y0+1)
        # bilinear
        ab = a*(1-tx) + b*tx
        cd = c*(1-tx) + d*tx
        return ab*(1-ty) + cd*ty
    out = [[0]*width for _ in range(height)]
    for y in range(height):
        for x in range(width):
            out[y][x] = sample(x, y)
    return out
