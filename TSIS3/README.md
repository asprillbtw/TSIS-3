# TSIS 3 Racer — Advanced Edition

A complete arcade racing game built with **Pygame**, extending Practice 10 & 11.

---

## Project Structure

```
TSIS3/
├── main.py          # Entry point & state machine
├── racer.py         # All gameplay logic (player, traffic, obstacles, power-ups)
├── ui.py            # All Pygame screens (menu, settings, leaderboard, game over)
├── persistence.py   # Save/load settings.json & leaderboard.json
├── settings.json    # Persisted settings (auto-created / auto-updated)
├── leaderboard.json # Top-10 scores (auto-updated after each run)
├── requirements.txt
└── assets/          # Place images/sounds here if extending
```

---

## Setup & Run

```bash
# 1. Install dependency
pip install pygame

# 2. Launch
python main.py
```

---

## Controls

| Key | Action |
|-----|--------|
| **← / A** | Move car left |
| **→ / D** | Move car right |
| **Esc** | Quit / back to menu |

---

## Features

### ✅ From Practice 10 (base)
- Lane-based road scrolling with 3 lanes
- Random coin spawning on the road
- Coin counter display on HUD

### ✅ From Practice 11 (base)
- Weighted coins: Bronze (×1, 62%), Silver (×3, 30%), Gold (×5, 8%)
- Enemy/obstacle speed increases every 5 coins collected

### ✅ TSIS 3 — New Features

#### Gameplay & Race Track
- **Lane hazards** — red slow-zones painted on lanes force players to choose safer paths
- **Road events** — Nitro strips (+speed boost) and Speed bumps (−speed) appear dynamically

#### Dynamic Traffic & Obstacles
- **Traffic cars** — 8 colour variants spawn from the top and move down; collision = game over
- **3 obstacle types** — Oil spills (slow), Barriers (crash), Potholes (crash)
- **Safe spawn logic** — obstacles avoid spawning directly on the player
- **Difficulty scaling** — traffic density and obstacle frequency increase every 300 m

#### Power-Ups (only one active at a time)
| Icon | Type | Effect |
|------|------|--------|
| **N** | Nitro | 4-second speed burst |
| **S** | Shield | Absorbs one collision |
| **R** | Repair | Instantly clears nearest obstacle in your lane |

- Power-ups disappear after 8 seconds if not collected
- Active power-up + remaining time shown in HUD

#### Score & Distance
- Score = coin score + distance points (×2/m) + power-up bonuses
- Distance bar shows progress to 2,000 m finish line
- Speed meter in km/h

#### Screens
| Screen | Details |
|--------|---------|
| **Main Menu** | Play, Scores, Settings, Quit |
| **Username Entry** | Name used in leaderboard |
| **Settings** | Sound toggle, car colour (5 options), difficulty (easy/medium/hard) |
| **Leaderboard** | Top 10 with rank, name, score, distance; gold/silver/bronze badges |
| **Game Over** | Score, distance, coins; Retry or Menu |

- `settings.json` saved on exit from Settings screen
- `leaderboard.json` updated automatically after every run

---

## GitHub Commit Messages (suggested)

```
feat: add TSIS3 project structure and persistence module
feat: implement all UI screens (menu, settings, leaderboard, game over)
feat: add PlayerCar, TrafficCar, Obstacle, Coin, PowerUp entities
feat: implement Game loop with collision, scoring, and difficulty scaling
feat: add lane hazards, road events (nitro strip / speed bump)
feat: integrate power-up system (Nitro, Shield, Repair)
feat: wire state machine in main.py
docs: add README
```
