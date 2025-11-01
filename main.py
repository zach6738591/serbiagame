
import pygame, sys, math, time
from config import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, CELL_SIZE, MIN_ZOOM, MAX_ZOOM, ZOOM_STEP, PAN_SPEED
from config import COL_BG, COL_ROAD, COL_URBAN, COL_SUBURB, COL_INDUSTRIAL, COL_RURAL, COL_TEXT, COL_ACCENT, COL_WARN, COL_OK
from config import GRID_W, GRID_H, RANDOM_SEED
from map_generator import generate_world, URBAN, SUBURB, INDUSTRIAL, RURAL, WATER, CITY_LIST
from simulation import World
from ui import Button, Slider, Ticker, draw_panel, label, pill
from replay import Replay
from utils import clamp

def world_to_screen(cam, x, y):
    sx = (x*CELL_SIZE)*cam["zoom"] + cam["x"]
    sy = (y*CELL_SIZE)*cam["zoom"] + cam["y"]
    return int(sx), int(sy)

def screen_to_world(cam, sx, sy):
    x = (sx - cam["x"]) / (CELL_SIZE*cam["zoom"])
    y = (sy - cam["y"]) / (CELL_SIZE*cam["zoom"])
    return int(x), int(y)

def draw_map(surf, cam, world):
    m = world.map_data
    h=world.h; w=world.w
    # Determine visible bounds
    minx = max(0, int(-cam["x"]/(CELL_SIZE*cam["zoom"]))-2)
    miny = max(0, int(-cam["y"]/(CELL_SIZE*cam["zoom"]))-2)
    maxx = min(w, int((surf.get_width()-cam["x"])/(CELL_SIZE*cam["zoom"]))+2)
    maxy = min(h, int((surf.get_height()-cam["y"])/(CELL_SIZE*cam["zoom"]))+2)

    for y in range(miny, maxy):
        for x in range(minx, maxx):
            z = m["zones"][y][x]
            if z==URBAN: c=COL_URBAN
            elif z==SUBURB: c=COL_SUBURB
            elif z==INDUSTRIAL: c=COL_INDUSTRIAL
            elif z==RURAL: c=COL_RURAL
            else: c=(30,40,60)
            rx, ry = world_to_screen(cam, x, y)
            pygame.draw.rect(surf, c, (rx, ry, CELL_SIZE*cam["zoom"]+1, CELL_SIZE*cam["zoom"]+1))

    # Roads
    for y in range(miny, maxy):
        for x in range(minx, maxx):
            if m["roads"][y][x]:
                rx, ry = world_to_screen(cam, x, y)
                pygame.draw.rect(surf, COL_ROAD, (rx, ry, CELL_SIZE*cam["zoom"]+1, CELL_SIZE*cam["zoom"]+1))

def ramp_color(v, a=(0,50,200), b=(240,80,60)):
    v=clamp(v,0,1)
    return (int(a[0]+(b[0]-a[0])*v), int(a[1]+(b[1]-a[1])*v), int(a[2]+(b[2]-a[2])*v))

def draw_overlay(surf, cam, field):
    h=len(field); w=len(field[0])
    minx = max(0, int(-cam["x"]/(CELL_SIZE*cam["zoom"]))-2)
    miny = max(0, int(-cam["y"]/(CELL_SIZE*cam["zoom"]))-2)
    maxx = min(w, int((surf.get_width()-cam["x"])/(CELL_SIZE*cam["zoom"]))+2)
    maxy = min(h, int((surf.get_height()-cam["y"])/(CELL_SIZE*cam["zoom"]))+2)
    for y in range(miny, maxy):
        for x in range(minx, maxx):
            v = field[y][x]
            if v<=0: continue
            c = ramp_color(v)
            rx, ry = world_to_screen(cam, x, y)
            s = CELL_SIZE*cam["zoom"]
            pygame.draw.rect(surf, c, (rx, ry, s, s), 1)

def draw_police(surf, cam, world):
    for u in world.police:
        sx, sy = world_to_screen(cam, u.x, u.y)
        r = max(3, int(3*cam["zoom"]))
        col = (120,180,255) if not u.selected else (255,230,120)
        pygame.draw.circle(surf, col, (sx,sy), r)
        if u.path:
            # draw order arrow
            tx, ty = world_to_screen(cam, u.path[-1][0], u.path[-1][1])
            pygame.draw.line(surf, (200,220,255), (sx,sy), (tx,ty), 1)
        # morale color ring
        mcol = ramp_color(u.morale, (100,160,100), (240,110,110))
        pygame.draw.circle(surf, mcol, (sx,sy), r+2, 1)

def draw_ui(surf, font, small, world, cam, mode):
    # Panels
    left = pygame.Rect(10, 10, 260, surf.get_height()-80)
    right = pygame.Rect(surf.get_width()-300, 10, 290, surf.get_height()-80)
    bottom = pygame.Rect(10, surf.get_height()-60, surf.get_width()-20, 50)
    draw_panel(surf, left)
    draw_panel(surf, right)

    # Left: controls
    y = left.y+10
    label(surf, font, "Executive Controls", left.x+10, y); y+=24
    pill(surf, small, f"Curfew: {'ON' if world.laws['curfew'] else 'OFF'}", left.x+12, y, (180,150,60)); y+=28
    pill(surf, small, f"ROE Lethal: {'YES' if any(u.roe_lethal for u in world.police) else 'NO'}", left.x+12, y, (200,80,80)); y+=28
    pill(surf, small, f"Internet Restriction: {world.laws['internet_restriction']:.2f}", left.x+12, y, (130,130,200)); y+=28
    pill(surf, small, f"Press Freedom: {world.laws['press_freedom']:.2f}", left.x+12, y, (90,150,220)); y+=28

    y+=6
    label(surf, small, "Hotkeys:", left.x+10, y); y+=20
    for s in ["Space: Pause", "1..5: Overlays", "Right-Click: Move/Line", "+/-: Speed", "R: Replay mode", "F: Fictionalize"]:
        label(surf, small, s, left.x+18, y); y+=18

    # Right: stats
    y = right.y+10
    label(surf, font, "National Stats", right.x+10, y); y+=24
    for name, val in [
        ("Legitimacy", world.metrics["legitimacy"]),
        ("Stability", world.metrics["stability"]),
        ("Freedom", world.metrics["freedom"]),
        ("Unrest", world.metrics["unrest_index"]),
    ]:
        pill(surf, small, f"{name}: {val:.2f}", right.x+12, y, (120,140,200)); y+=28
    for name, val in [
        ("GDP (bn)", world.economy["gdp"]),
        ("Inflation", world.economy["inflation"]),
        ("Unemployment", world.economy["unemployment"]),
    ]:
        pill(surf, small, f"{name}: {val:.2f}", right.x+12, y, (120,180,140)); y+=28
    y+=6
    label(surf, small, "Diplomacy:", right.x+10, y); y+=18
    for k,v in world.diplomacy.items():
        pill(surf, small, f"{k}: {v:.2f}", right.x+18, y, (160,130,200)); y+=24
    y+=6
    label(surf, small, "Counts:", right.x+10, y); y+=18
    for s in [f"Police: {len(world.police)}", f"Casualties: {world.metrics['casualties']}", f"Arrests: {world.metrics['arrests']}"]:
        label(surf, small, s, right.x+18, y); y+=18

    # Ethics popup
    if world.ethics_popup:
        r = pygame.Rect(surf.get_width()//2-220, 16, 440, 64)
        pygame.draw.rect(surf, (40,20,20), r, border_radius=8)
        pygame.draw.rect(surf, (200,90,90), r, 2, border_radius=8)
        t = small.render("Ethics Advisor: "+world.ethics_popup, True, (255,220,220))
        surf.blit(t, (r.x+8, r.y+20))

    # Bottom ticker
    ticker = Ticker(bottom)
    ticker.draw(surf, small, world.news)

def main():
    pygame.init()
    pygame.display.set_caption("Serbia Unrest Sandbox — Gemini")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 18)
    small = pygame.font.SysFont("Arial", 14)

    fictionalized = False
    map_data = generate_world(seed=RANDOM_SEED, fictionalized=fictionalized)
    world = World(map_data, rng_seed=RANDOM_SEED)
    replay = Replay()

    cam = {"x": 60.0, "y": 40.0, "zoom": 1.2}
    overlay_idx = 1
    running=True
    paused=False
    speed=1.0

    drag_line = None  # (sx,sy) start in world coords
    selected_units = []

    while running:
        dt = clock.tick(FPS)/1000.0
        sdt = dt*speed
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT:
                running=False
            elif ev.type==pygame.KEYDOWN:
                if ev.key==pygame.K_ESCAPE:
                    drag_line=None; selected_units.clear()
                elif ev.key==pygame.K_SPACE:
                    world.paused = not world.paused
                elif ev.key==pygame.K_1: overlay_idx=1
                elif ev.key==pygame.K_2: overlay_idx=2
                elif ev.key==pygame.K_3: overlay_idx=3
                elif ev.key==pygame.K_4: overlay_idx=4
                elif ev.key==pygame.K_5: overlay_idx=5
                elif ev.key==pygame.K_EQUALS or ev.key==pygame.K_PLUS:
                    speed = min(8.0, speed+0.2)
                elif ev.key==pygame.K_MINUS:
                    speed = max(0.2, speed-0.2)
                elif ev.key==pygame.K_r:
                    replay.toggle()
                    world.add_news("Replay", f"{'Enabled' if replay.enabled else 'Disabled'}.")
                elif ev.key==pygame.K_f:
                    fictionalized = not fictionalized
                    world.add_news("Mode", f"Fictionalized: {'ON' if fictionalized else 'OFF'}.")
                    map_data = generate_world(seed=RANDOM_SEED, fictionalized=fictionalized)
                    world.map_data = map_data

                # Quick policy hotkeys
                elif ev.key==pygame.K_c:
                    world.toggle_curfew(1-world.laws['curfew'])
                elif ev.key==pygame.K_l:
                    world.set_roe(lethal=not any(u.roe_lethal for u in world.police), nonlethal=True)

            elif ev.type==pygame.MOUSEWHEEL:
                cam["zoom"] = clamp(cam["zoom"] + ev.y*ZOOM_STEP, MIN_ZOOM, MAX_ZOOM)
            elif ev.type==pygame.MOUSEBUTTONDOWN:
                if ev.button==1: # select / start line
                    wx, wy = screen_to_world(cam, *ev.pos)
                    # select nearest unit within radius
                    nearest=None; nd=999
                    for u in world.police:
                        d = abs(u.x-wx)+abs(u.y-wy)
                        if d<nd and d<6:
                            nearest=u; nd=d
                    if nearest:
                        for u in world.police: u.selected=False
                        nearest.selected=True
                        selected_units=[nearest]
                    else:
                        # start drag line
                        drag_line = (wx, wy)
                        selected_units = [u for u in world.police if u.selected]
                elif ev.button==3: # context move
                    wx, wy = screen_to_world(cam, *ev.pos)
                    if pygame.key.get_mods() & pygame.KMOD_SHIFT and selected_units:
                        world.order_checkpoint(selected_units, (wx,wy))
                    elif selected_units:
                        world.order_move_unit(selected_units[0], wx, wy)
            elif ev.type==pygame.MOUSEBUTTONUP:
                if ev.button==1 and drag_line:
                    wx, wy = screen_to_world(cam, *ev.pos)
                    x0,y0 = drag_line
                    world.order_form_line(selected_units, x0,y0,wx,wy)
                    drag_line=None

        # Camera pan with WASD or arrows
        keys=pygame.key.get_pressed()
        pan = PAN_SPEED*dt
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: cam["x"] += pan
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: cam["x"] -= pan
        if keys[pygame.K_w] or keys[pygame.K_UP]: cam["y"] += pan
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: cam["y"] -= pan

        # Update world & record replay
        world.update(sdt)
        replay.record_tick(world)

        # Draw
        screen.fill(COL_BG)
        draw_map(screen, cam, world)
        # Overlays
        field = world.fields["protest"]
        if overlay_idx==1: field = world.fields["protest"]
        elif overlay_idx==2: field = world.fields["police"]
        elif overlay_idx==3: field = world.fields["morale"]
        elif overlay_idx==4: field = world.fields["damage"]
        elif overlay_idx==5: field = world.fields["blackout"]
        draw_overlay(screen, cam, field)
        draw_police(screen, cam, world)

        # Drag line preview
        if drag_line:
            x0,y0 = drag_line
            mx,my = pygame.mouse.get_pos()
            wx,wy = screen_to_world(cam, mx, my)
            sx,sy = world_to_screen(cam, x0,y0)
            tx,ty = world_to_screen(cam, wx,wy)
            pygame.draw.line(screen, (255,230,150), (sx,sy), (tx,ty), 2)

        draw_ui(screen, font, small, world, cam, overlay_idx)
        # Overlay labels
        labels = {1:"Protest",2:"Police",3:"Morale",4:"Damage",5:"Blackout"}
        pill(screen, small, f"Overlay: {labels.get(overlay_idx,'')}", 280, 16, (120,130,200))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
