
from config import GRID_W, GRID_H, INITIAL_GDP, INITIAL_UNEMPLOYMENT, INITIAL_INFLATION, INITIAL_BUDGET_DEFICIT, ECON_SHOCK_FACTOR, DIPLO_RELATIONS
from entities import spawn_police
from utils import RNG, clamp
import random, math

class World:
    def __init__(self, map_data, rng_seed=42):
        self.map_data = map_data
        self.w = GRID_W; self.h = GRID_H
        self.rng = RNG(rng_seed)
        # Fields / heatmaps
        self.fields = {
            "protest": [[0.0]*self.w for _ in range(self.h)],
            "violence": [[0.0]*self.w for _ in range(self.h)],
            "police": [[0.0]*self.w for _ in range(self.h)],
            "morale": [[0.6]*self.w for _ in range(self.h)],
            "anger": [[0.2]*self.w for _ in range(self.h)],
            "damage": [[0.0]*self.w for _ in range(self.h)],
            "blackout": [[0.0]*self.w for _ in range(self.h)],
        }
        # State systems
        self.laws = {
            "curfew": 0,               # 0/1 toggle
            "press_freedom": 0.7,      # 0..1
            "internet_restriction": 0.0, # 0..1
            "military_deployment": 0,  # 0/1
            "amnesty": 0,              # 0/1 immediate impact
            "reform": 0.0,             # 0..1 gradual reforms
        }
        self.media = {
            "trust": 0.5,
            "attention": 0.4,
            "virality": 0.5,
            "propaganda": 0.3,
        }
        self.economy = {
            "gdp": INITIAL_GDP,
            "unemployment": INITIAL_UNEMPLOYMENT,
            "inflation": INITIAL_INFLATION,
            "deficit": INITIAL_BUDGET_DEFICIT,
            "energy_stress": 0.2,
            "transport_stress": 0.2,
        }
        self.diplomacy = dict(DIPLO_RELATIONS)
        self.metrics = {
            "legitimacy": 0.6,
            "stability": 0.6,
            "freedom": 0.6,
            "unrest_index": 0.2,
            "casualties": 0,
            "arrests": 0,
            "rights_violations": 0.0,
        }
        self.time = 0.0
        self.paused = False
        # Entities
        self.police = spawn_police(20, self.rng, self)

        # News feed
        self.news = [("Welcome", "Sandbox initialized.")]
        self.ethics_popup = None

        # Initialize some hotspots
        for cm in self.map_data["cities"]:
            x,y=cm["x"],cm["y"]
            for dy in range(-3,4):
                for dx in range(-3,4):
                    xx=x+dx;yy=y+dy
                    if 0<=xx<self.w and 0<=yy<self.h:
                        self.fields["protest"][yy][xx]=self.rng.uniform(0.05,0.2)
                        self.fields["anger"][yy][xx]=self.rng.uniform(0.2,0.5)

    def add_news(self, title, text):
        self.news.append((title, text))
        if len(self.news)>8:
            self.news.pop(0)

    def ethics_warn(self, text):
        self.ethics_popup = text
        self.add_news("Ethics Advisor", text)

    # Orders and interactions
    def order_move_unit(self, unit, gx, gy):
        from nav import a_star
        path = a_star((unit.x,unit.y), (gx,gy), self.map_data["roads"])
        unit.path = path[1:]
        unit.task = "Move"
        unit.command_delay = 0.3

    def order_form_line(self, units, x0,y0,x1,y1):
        # Assign evenly spaced targets along the line
        if not units: return
        n = len(units)
        for i,u in enumerate(units):
            t = i/(max(1,n-1))
            gx = int(x0 + (x1-x0)*t)
            gy = int(y0 + (y1-y0)*t)
            self.order_move_unit(u, gx, gy)
            u.task="Form Line"

    def order_dispersal(self, units, target):
        for u in units:
            self.order_move_unit(u, target[0], target[1])
            u.task = "Disperse"

    def order_checkpoint(self, units, center):
        for u in units:
            self.order_move_unit(u, center[0], center[1])
            u.task="Checkpoint"

    def order_rest(self, units):
        for u in units:
            u.resting = True
            u.task = "Rest"

    def set_roe(self, lethal=False, nonlethal=True):
        for u in self.police:
            u.roe_lethal = lethal
            u.roe_nonlethal = nonlethal
        if lethal:
            self.metrics["rights_violations"] += 0.1
            self.ethics_warn("Lethal ROE enabled. High humanitarian risk.")
        else:
            self.add_news("Security", "Lethal ROE disabled.")

    def toggle_curfew(self, on):
        self.laws["curfew"] = 1 if on else 0
        if on:
            self.add_news("Decree", "Nationwide curfew declared.")
            self.metrics["freedom"] = max(0.0, self.metrics["freedom"]-0.05)
        else:
            self.add_news("Decree", "Curfew lifted.")

    def set_press_freedom(self, v):
        self.laws["press_freedom"] = clamp(v,0,1)

    def set_internet_restriction(self, v):
        self.laws["internet_restriction"] = clamp(v,0,1)
        if v>0.7:
            self.metrics["rights_violations"] += 0.05
            self.ethics_warn("Severe internet restriction enacted.")

    def pass_amnesty(self):
        self.laws["amnesty"]=1
        self.metrics["legitimacy"] += 0.05
        self.add_news("Law", "Amnesty for non-violent offenders passed.")

    def pass_reform(self, amt):
        self.laws["reform"]=clamp(self.laws["reform"]+amt,0,1)
        self.metrics["legitimacy"] += 0.02*amt
        self.metrics["freedom"] += 0.02*amt
        self.add_news("Law", f"Reform package advanced (+{amt:.2f}).")

    # Simulation update
    def update(self, dt):
        if self.paused: return
        self.time += dt

        # Clear police field
        pol = self.fields["police"]
        for y in range(self.h):
            row = pol[y]
            for x in range(self.w):
                row[x] *= 0.8

        # Move units & project presence
        for u in self.police:
            if u.path and u.willing():
                u.step_path()
            elif u.resting and random.random()<0.01:
                u.resting=False; u.task="Idle"
            # presence
            for yy in range(max(0,u.y-2), min(self.h, u.y+3)):
                for xx in range(max(0,u.x-2), min(self.w, u.x+3)):
                    pol[yy][xx] = min(1.0, pol[yy][xx] + 0.5)

        # Protest AI
        from ai import update_protest_ai, update_police_ai, update_factions
        update_protest_ai(self, dt)
        update_police_ai(self, dt)
        update_factions(self, dt)

        # Media dynamics
        self.media["trust"] += (0.5 - self.media["trust"]) * 0.02 * dt
        self.media["virality"] += (0.5 + 0.4*self.laws["press_freedom"] - 0.6*self.laws["internet_restriction"] - self.media["virality"])*0.6*dt
        self.media["attention"] += (0.3 + 0.6*avg_field(self.fields["protest"]) - self.media["attention"]) * 0.5 * dt

        # Economy
        shock = 1.0 - 0.4*avg_field(self.fields["damage"]) - 0.3*avg_field(self.fields["protest"])
        self.economy["gdp"] += (self.economy["gdp"]*0.0005*shock - self.economy["gdp"]*0.0002)*dt
        self.economy["inflation"] += (0.05 + 0.15*avg_field(self.fields["blackout"]) - self.economy["inflation"])*0.05*dt
        self.economy["unemployment"] += (0.12 + 0.4*avg_field(self.fields["protest"]) - self.economy["unemployment"])*0.05*dt

        # Blackouts: follow internet restrictions & violence
        for y in range(self.h):
            for x in range(self.w):
                self.fields["blackout"][y][x] += (0.5*self.laws["internet_restriction"] + 0.4*self.fields["violence"][y][x] - self.fields["blackout"][y][x]) * 0.5 * dt

        # Casualties & arrests (abstract/stochastic)
        p = avg_field(self.fields["protest"])
        vio = avg_field(self.fields["violence"])
        pres = avg_field(self.fields["police"])
        use_lethal = any(u.roe_lethal for u in self.police)
        base_c = p*vio*(0.5 + (0.5 if use_lethal else 0))
        base_a = p*pres*(1.2 if not use_lethal else 1.5)
        self.metrics["casualties"] += int( (random.random()<base_c*0.02) )
        self.metrics["arrests"] += int( (random.random()<base_a*0.05) )

        # Unrest index and stability/legitimacy/freedom
        self.metrics["unrest_index"] = p*0.6 + vio*0.4
        self.metrics["stability"] = max(0.0, min(1.0, 1.0 - self.metrics["unrest_index"] - 0.1*avg_field(self.fields["damage"])))
        self.metrics["legitimacy"] = max(0.0, min(1.0, 0.5 + 0.3*self.laws["reform"] + 0.1*(1.0-self.laws["internet_restriction"]) + 0.1*self.laws["press_freedom"] - 0.2*avg_field(self.fields["violence"])))
        self.metrics["freedom"] = max(0.0, min(1.0, 0.7*self.laws["press_freedom"] + 0.3*(1.0-self.laws["internet_restriction"]) - 0.15*self.laws["curfew"]))

        # Soft decay of ethics popup
        if self.ethics_popup and random.random()<0.01:
            self.ethics_popup=None

def avg_field(field):
    h=len(field); w=len(field[0])
    s=0.0; c=0
    for y in range(h):
        for x in range(w):
            s+=field[y][x]; c+=1
    return s/max(1,c)
