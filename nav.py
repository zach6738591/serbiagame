
from heapq import heappush, heappop
from config import GRID_W, GRID_H
import math

def neighbors4(x,y):
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
        xx=x+dx; yy=y+dy
        if 0<=xx<GRID_W and 0<=yy<GRID_H:
            yield (xx,yy)

def heuristic(a,b):
    return abs(a[0]-b[0])+abs(a[1]-b[1])

def a_star(start, goal, road_field):
    if start==goal:
        return [start]
    open_set=[]; heappush(open_set, (0,start))
    came={}
    g={start:0}
    while open_set:
        _, current = heappop(open_set)
        if current==goal:
            # reconstruct
            path=[current]
            while current in came:
                current=came[current]
                path.append(current)
            path.reverse()
            return path
        for nb in neighbors4(*current):
            # movement cost prefers roads
            rx,ry=nb
            road_bonus = 0.3 if road_field[ry][rx] else 1.0
            tentative = g[current] + road_bonus
            if nb not in g or tentative < g[nb]:
                g[nb]=tentative
                f = tentative + heuristic(nb, goal)
                heappush(open_set, (f, nb))
                came[nb]=current
    return [start]
