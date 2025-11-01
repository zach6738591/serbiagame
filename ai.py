
from config import GRID_W, GRID_H
import random, math

# Protest AI: drives growth/spread using fields and local conditions
def update_protest_ai(world, dt):
    anger = world.fields["anger"]
    intensity = world.fields["protest"]
    violence = world.fields["violence"]
    police = world.fields["police"]
    blackout = world.fields["blackout"]

    growth = 0.0
    # Base growth influenced by anger & virality, dampened by police presence and curfew
    virality = world.media["virality"]
    curfew_active = world.laws["curfew"]
    pressFreedom = world.laws["press_freedom"]
    netRes = world.laws["internet_restriction"]

    for y in range(GRID_H):
        for x in range(GRID_W):
            base = anger[y][x] * (0.4 + 0.6*virality) * (1.0-0.3*curfew_active)
            # suppression by police presence
            suppress = 0.5*police[y][x]
            # blackouts reduce coordination short term but raise anger long term
            mod = (1.0 - 0.6*blackout[y][x])
            di = (base*mod - suppress) * dt
            if di > 0: growth += di
            intensity[y][x] = max(0.0, min(1.0, intensity[y][x] + di))
            # violence probability rises with intensity & harsh policing
            target_violence = intensity[y][x]*(0.3 + 0.6*min(1.0, suppress*0.8))
            violence[y][x] += (target_violence - violence[y][x]) * 0.3 * dt
            # anger evolves: police suppression increases it, reforms reduce it
            anger[y][x] += (0.15*suppress - world.laws["reform"]*0.2) * dt
            anger[y][x] = max(0.0, min(1.0, anger[y][x]))

    # Viral spillovers based on neighboring intensity
    for y in range(GRID_H):
        for x in range(GRID_W):
            s=0; c=0
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    if dx==0 and dy==0: continue
                    xx=x+dx; yy=y+dy
                    if 0<=xx<GRID_W and 0<=yy<GRID_H:
                        s += world.fields["protest"][yy][xx]
                        c += 1
            if c>0:
                world.fields["protest"][y][x] += (s/c - world.fields["protest"][y][x]) * 0.05 * dt

# Police AI: auto-respond nearby if idle; morale-based obedience handled per unit
def update_police_ai(world, dt):
    grid = world.fields["protest"]
    for u in world.police:
        u.tick(dt)
        if u.command_delay>0:
            u.command_delay -= dt
            continue
        if not u.path and not u.resting and not u.disobeying:
            # find nearby hotspot
            best=None; bestv=0.6
            for yy in range(max(0,u.y-8), min(world.h, u.y+9)):
                for xx in range(max(0,u.x-8), min(world.w, u.x+9)):
                    v=grid[yy][xx]
                    if v>bestv:
                        best=(xx,yy); bestv=v
            if best:
                world.order_move_unit(u, best[0], best[1])

# Faction AI: adjusts international pressure & domestic sentiment
def update_factions(world, dt):
    # International response increases with repression & blackouts
    repression = world.metrics["rights_violations"]
    outrage = 0.0
    if repression>0.1:
        outrage += repression * 0.4
    if world.laws["internet_restriction"]>0.5:
        outrage += 0.1
    if world.laws["press_freedom"]<0.3:
        outrage += 0.1

    # Update relations probabilistically
    for k in world.diplomacy:
        drift = -0.3*outrage*dt
        world.diplomacy[k] = max(0.0, min(1.0, world.diplomacy[k] + drift))

    # NGOs/media increase anger when trust is low
    trust = world.media["trust"]
    for y in range(world.h):
        for x in range(world.w):
            world.fields["anger"][y][x] += (0.15*(1.0-trust) - 0.05*world.laws["reform"]) * dt
            world.fields["anger"][y][x] = max(0.0, min(1.0, world.fields["anger"][y][x]))
