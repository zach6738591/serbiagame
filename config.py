
# Global configuration for Serbia Unrest Sandbox

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 760
FPS = 60

# World/grid size for simulation (coarse grid for performance)
GRID_W = 220
GRID_H = 160
CELL_SIZE = 6  # rendered pixels per grid cell at zoom=1

# Camera
MIN_ZOOM = 0.4
MAX_ZOOM = 3.0
ZOOM_STEP = 0.1
PAN_SPEED = 600  # pixels per second

# Simulation timing
TICK_RATE = 10         # logic updates per second (decoupled from FPS)
REPLAY_SNAPSHOT_EVERY = 10  # ticks per snapshot

# Entity caps
MAX_POLICE_UNITS = 80
INITIAL_POLICE_UNITS = 20
SAMPLED_PROTESTER_PARTICLES = 2500  # for visuals (actual simulated via fields)

# Laws/policies bounds
CURFEW_START = 21  # hour
CURFEW_END = 5    # hour
PRESS_FREEDOM_MIN = 0.0
PRESS_FREEDOM_MAX = 1.0
INTERNET_RESTRICTION_MIN = 0.0
INTERNET_RESTRICTION_MAX = 1.0
PROPAGANDA_SPEND_MIN = 0.0
PROPAGANDA_SPEND_MAX = 1.0

# Economics
INITIAL_GDP = 60.0  # arbitrary units (bn)
INITIAL_UNEMPLOYMENT = 0.12
INITIAL_INFLATION = 0.07
INITIAL_BUDGET_DEFICIT = -0.03
ECON_SHOCK_FACTOR = 0.15

# Diplomacy baseline
DIPLO_RELATIONS = {
    "EU": 0.5,
    "Russia": 0.5,
    "China": 0.5
}

# Ethics thresholds
LETHAL_FORCE_COST = 0.2
SHUTDOWN_COST = 0.15
ARREST_MASS_COST = 0.1

# Colors (RGB tuples)
COL_BG = (18, 20, 24)
COL_PANEL = (26, 30, 36)
COL_TEXT = (230, 235, 245)
COL_ACCENT = (90, 180, 255)
COL_WARN = (255, 95, 95)
COL_OK = (95, 210, 140)
COL_GRID = (40, 44, 50)
COL_ROAD = (120, 120, 120)
COL_URBAN = (80, 80, 120)
COL_SUBURB = (70, 90, 90)
COL_INDUSTRIAL = (110, 90, 70)
COL_RURAL = (40, 70, 40)

# Overlay color ramps are generated in code

# Fictionalization
FICTIONALIZED_DEFAULT = False

RANDOM_SEED = 42  # determinism (can be toggled in UI)
