
from config import GRID_W, GRID_H
from utils import value_noise, bresenham_line
import random

# Zone types
URBAN=1; SUBURB=2; INDUSTRIAL=3; RURAL=4; WATER=5

CITY_LIST = [
    # (name, grid_x, grid_y)
    ("Belgrade", int(GRID_W*0.45), int(GRID_H*0.45)),
    ("Novi Sad", int(GRID_W*0.38), int(GRID_H*0.28)),
    ("Niš", int(GRID_W*0.55), int(GRID_H*0.70)),
    ("Kragujevac", int(GRID_W*0.50), int(GRID_H*0.58)),
    ("Subotica", int(GRID_W*0.38), int(GRID_H*0.18)),
    ("Zrenjanin", int(GRID_W*0.50), int(GRID_H*0.32)),
    ("Novi Pazar", int(GRID_W*0.36), int(GRID_H*0.78)),
    ("Čačak", int(GRID_W*0.44), int(GRID_H*0.60)),
    ("Leskovac", int(GRID_W*0.58), int(GRID_H*0.76)),
    ("Pirot", int(GRID_W*0.64), int(GRID_H*0.75)),
]

HIGHWAYS = [
    # Connect major cities (indices in CITY_LIST)
    (0,1), (0,3), (1,4), (0,5), (3,2), (2,8), (8,9), (3,7), (7,0)
]

def generate_world(seed=42, fictionalized=False):
    rnd = random.Random(seed)
    zones = [[0]*GRID_W for _ in range(GRID_H)]
    roads = [[False]*GRID_W for _ in range(GRID_H)]
    pop = [[0.0]*GRID_W for _ in range(GRID_H)]

    n1 = value_noise(GRID_W, GRID_H, scale=18, seed=seed)
    n2 = value_noise(GRID_W, GRID_H, scale=42, seed=seed+1)

    # Generate base land/rural
    for y in range(GRID_H):
        for x in range(GRID_W):
            v = (n1[y][x]*0.6 + n2[y][x]*0.4)
            if v < 0.28:
                zones[y][x] = WATER
            else:
                zones[y][x] = RURAL

    # Stamp cities (urban cores + suburbs + industrial belts)
    city_meta = []
    for name, cx, cy in CITY_LIST:
        disp_name = name if not fictionalized else f"City-{cx}-{cy}"
        radius_u = rnd.randint(5,9)
        radius_s = radius_u + rnd.randint(4,7)
        radius_i = radius_s + rnd.randint(2,4)
        total_pop = rnd.randint(200000, 1400000)
        # mark zones & populate
        acc=0
        for y in range(cy-radius_i-1, cy+radius_i+2):
            if y<0 or y>=GRID_H: continue
            for x in range(cx-radius_i-1, cx+radius_i+2):
                if x<0 or x>=GRID_W: continue
                dx=x-cx; dy=y-cy; d=(dx*dx+dy*dy)**0.5
                if zones[y][x]==WATER: continue
                if d <= radius_u:
                    zones[y][x]=URBAN
                    pop[y][x]+= 8.0
                elif d <= radius_s:
                    zones[y][x]=SUBURB
                    pop[y][x]+= 3.0
                elif d <= radius_i:
                    zones[y][x]=INDUSTRIAL
                    pop[y][x]+= 1.5
                acc+=1
        city_meta.append({
            "name": disp_name, "x": cx, "y": cy,
            "u": radius_u, "s": radius_s, "i": radius_i,
            "population": total_pop
        })

    # Carve highways as roads
    def add_road(ax, ay, bx, by, thickness=1):
        for (x,y) in bresenham_line(ax, ay, bx, by):
            for dy in range(-thickness, thickness+1):
                for dx in range(-thickness, thickness+1):
                    xx=x+dx; yy=y+dy
                    if 0<=xx<GRID_W and 0<=yy<GRID_H:
                        roads[yy][xx] = True

    for (a,b) in HIGHWAYS:
        ax, ay = CITY_LIST[a][1], CITY_LIST[a][2]
        bx, by = CITY_LIST[b][1], CITY_LIST[b][2]
        add_road(ax, ay, bx, by, thickness=2)

    # Secondary city roads: spokes
    for cm in city_meta:
        cx, cy = cm["x"], cm["y"]
        for _ in range(6):
            ang = rnd.random()*6.283
            r = rnd.randint(8, 20)
            tx = max(0, min(GRID_W-1, int(cx + math.cos(ang)*r)))
            ty = max(0, min(GRID_H-1, int(cy + math.sin(ang)*r)))
            add_road(cx, cy, tx, ty)

    return {
        "zones": zones, "roads": roads, "population": pop, "cities": city_meta
    }
