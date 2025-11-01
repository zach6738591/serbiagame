
# Serbia Unrest Sandbox (Top-Down 2D National Governance Simulator)

A fully coded, procedurally generated sandbox simulator placing the player as Serbia’s Head of State during widespread civil unrest.
Built with **Python + Pygame**. No external art assets — all visuals are programmatic.

## Features
- 2D top-down map of Serbia with emphasis on **Belgrade**, Novi Sad, Niš, and more.
- **Sandbox**: control legislative, executive, security, and diplomatic systems.
- **Procedural map** with zones: urban, suburbs, industrial, rural.
- **Animated agents**: protesters, police, vehicles, barricades, fires.
- **Heatmaps**: protest intensity, police presence, morale, infrastructure damage, blackouts.
- **Security**: dispatch riot police, form lines, disperse crowds, checkpoints, ROE.
- **AI Systems**: protesters, police, factions (opposition, NGOs, foreign embassies).
- **Law/Policy UI**: curfews, press freedom, internet restrictions, amnesty/reforms.
- **Media/Propaganda**: press freedom, trust, international attention, social virality.
- **Economy & Infrastructure**: GDP, inflation, unemployment, budget, energy/transport stress.
- **Diplomacy**: EU / Russia / China reactions (aid/sanctions).
- **Replay Mode**: timeline with rewind/speed, heatmaps & charts.
- **Ethics Advisor**: warns of rights violations/humanitarian costs after major orders.
- **Fictionalized Mode**: anonymize place names/factions.
- **No missions/objectives**: pure sandbox.

## Install
```bash
pip install pygame
```
Python 3.10+ recommended.

## Run
```bash
python3 main.py
```
- Arrow keys / WASD: Pan
- Mouse wheel: Zoom
- Left click: Select / place / drag orders
- Right click: Context actions (move units, form line)
- 1..5: Toggle overlays
- Space: Pause/Resume
- +/-: Speed up / slow down
- R: Toggle Replay Mode
- F: Toggle Fictionalized Mode
- H: Toggle help
- ESC: Back / close panels

## Project Structure
- `main.py` — entry; loop & orchestration
- `config.py` — tuning constants in one place
- `utils.py` — helpers & math
- `map_generator.py` — procedural Serbia map & roads
- `nav.py` — navigation graph & A* pathfinding
- `entities.py` — police, protesters, assets
- `simulation.py` — world state, tick update, heatmaps, models
- `ai.py` — protest AI, police AI, factions
- `ui.py` — programmatic UI, sliders, buttons, panels
- `replay.py` — timeline snapshots, rewind, charts

## Notes
- This is a performant prototype; thousands of protesters are simulated as **crowd fields** plus sampled particles for visuals.
- Police are discrete controllable units with pathfinding over a national road graph.
- Replay stores heatmaps & metrics (not full micro-agents) for fast scrubbing.
- All depictions are abstract/symbolic; there is no graphic depiction of violence.
