
from collections import deque
from config import REPLAY_SNAPSHOT_EVERY
import copy

class Replay:
    def __init__(self, maxlen=2000):
        self.snapshots = deque(maxlen=maxlen)
        self.counter = 0
        self.enabled = False
        self.index = -1  # -1 means live

    def toggle(self):
        self.enabled = not self.enabled

    def is_replaying(self):
        return self.enabled and self.index >= 0

    def record_tick(self, world):
        self.counter += 1
        if self.counter % REPLAY_SNAPSHOT_EVERY != 0: return
        # Shallow copy meta; deep copy scalar fields & heatmaps
        snap = {
            "t": world.time,
            "metrics": copy.deepcopy(world.metrics),
            "laws": copy.deepcopy(world.laws),
            "economy": copy.deepcopy(world.economy),
            "media": copy.deepcopy(world.media),
            "diplomacy": copy.deepcopy(world.diplomacy),
            "heatmaps": {
                "protest": [row[:] for row in world.fields["protest"]],
                "police": [row[:] for row in world.fields["police"]],
                "morale": [row[:] for row in world.fields["morale"]],
                "damage": [row[:] for row in world.fields["damage"]],
                "blackout": [row[:] for row in world.fields["blackout"]],
            }
        }
        self.snapshots.append(snap)
        self.index = -1  # ensure live by default

    def step(self, delta):
        if not self.snapshots: return None
        if self.index == -1:
            # entering replay
            self.index = len(self.snapshots)-1
        self.index = max(0, min(len(self.snapshots)-1, self.index+delta))
        return self.snapshots[self.index]
