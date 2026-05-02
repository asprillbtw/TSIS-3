"""
persistence.py — Save/load settings.json and leaderboard.json
TSIS 3: Advanced Racer
"""

import json
import os

# ── Defaults ────────────────────────────────────────────────────────────────
DEFAULT_SETTINGS: dict = {
    "sound": True,
    "car_color": "red",
    "difficulty": "medium",
}

SETTINGS_FILE = "settings.json"
LEADERBOARD_FILE = "leaderboard.json"


# ── Settings ─────────────────────────────────────────────────────────────────
def load_settings() -> dict:
    """Load settings from file, filling in any missing keys with defaults."""
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Merge: keep saved values, add any new defaults
            merged = DEFAULT_SETTINGS.copy()
            merged.update(data)
            return merged
        except (json.JSONDecodeError, OSError):
            pass
    return DEFAULT_SETTINGS.copy()


def save_settings(settings: dict) -> None:
    """Persist settings to settings.json."""
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2)
    except OSError as e:
        print(f"[persistence] Could not save settings: {e}")


# ── Leaderboard ───────────────────────────────────────────────────────────────
def load_leaderboard() -> list[dict]:
    """Return list of leaderboard entries (up to 10), or empty list."""
    if os.path.exists(LEADERBOARD_FILE):
        try:
            with open(LEADERBOARD_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return data
        except (json.JSONDecodeError, OSError):
            pass
    return []


def save_leaderboard(entries: list[dict]) -> None:
    """Persist leaderboard entries to leaderboard.json."""
    try:
        with open(LEADERBOARD_FILE, "w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2)
    except OSError as e:
        print(f"[persistence] Could not save leaderboard: {e}")


def add_leaderboard_entry(
    name: str, score: int, distance: int, coins: int
) -> list[dict]:
    """
    Insert a new entry, keep top-10 sorted by score descending.
    Returns the updated leaderboard.
    """
    entries = load_leaderboard()
    entries.append(
        {
            "name": name[:16],
            "score": score,
            "distance": distance,
            "coins": coins,
        }
    )
    entries.sort(key=lambda e: e["score"], reverse=True)
    entries = entries[:10]
    save_leaderboard(entries)
    return entries
