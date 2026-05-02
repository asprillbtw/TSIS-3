"""
main.py — Entry point and state machine for TSIS 3: Advanced Racer.

States:  MENU → USERNAME → GAME → GAME_OVER
                         ↗   ↘
               LEADERBOARD  SETTINGS
"""

import sys
import pygame

from persistence import (
    load_settings, save_settings,
    load_leaderboard, add_leaderboard_entry,
)
from ui import (
    main_menu_screen,
    username_entry_screen,
    settings_screen,
    game_over_screen,
    leaderboard_screen,
)
from racer import Game


def main() -> None:
    pygame.init()
    pygame.mixer.init()

    screen = pygame.display.set_mode((600, 800))
    pygame.display.set_caption("TSIS 3 Racer — Advanced Edition")
    clock  = pygame.time.Clock()

    # Load persisted state
    settings     = load_settings()
    username     = "Player"
    last_result: dict = {}
    game: Game | None = None

    state = "MENU"

    while True:

        # ── Main Menu ─────────────────────────────────────────────────────
        if state == "MENU":
            action = main_menu_screen(screen, clock)
            if action == "PLAY":
                state = "USERNAME"
            elif action == "LEADERBOARD":
                state = "LEADERBOARD"
            elif action == "SETTINGS":
                state = "SETTINGS"
            elif action == "QUIT":
                break

        # ── Username Entry ─────────────────────────────────────────────────
        elif state == "USERNAME":
            name = username_entry_screen(screen, clock)
            if name is None:
                state = "MENU"
            else:
                username = name
                game     = Game(screen, clock, settings)
                state    = "GAME"

        # ── Gameplay ───────────────────────────────────────────────────────
        elif state == "GAME":
            result       = game.run()
            last_result  = result | {"username": username}
            # Persist score
            add_leaderboard_entry(username, result["score"], result["distance"], result["coins"])
            state = "GAME_OVER"

        # ── Game Over ──────────────────────────────────────────────────────
        elif state == "GAME_OVER":
            action = game_over_screen(screen, clock, last_result)
            if action == "RETRY":
                game  = Game(screen, clock, settings)
                state = "GAME"
            else:
                state = "MENU"

        # ── Leaderboard ────────────────────────────────────────────────────
        elif state == "LEADERBOARD":
            leaderboard_screen(screen, clock, load_leaderboard())
            state = "MENU"

        # ── Settings ───────────────────────────────────────────────────────
        elif state == "SETTINGS":
            settings = settings_screen(screen, clock, settings)
            save_settings(settings)
            state = "MENU"

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
