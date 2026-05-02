"""
ui.py — Screen helpers, Button class, and all Pygame screen functions.
TSIS 3: Advanced Racer
"""

import pygame

# ── Constants ────────────────────────────────────────────────────────────────
W, H = 600, 800

# Palette
BLACK      = (  0,   0,   0)
WHITE      = (255, 255, 255)
DARK_BG    = ( 18,  18,  35)
ROAD_DARK  = ( 45,  45,  45)
ROAD_SIDE  = ( 25,  75,  25)
GRAY       = ( 90,  90,  90)
DARK_GRAY  = ( 50,  50,  50)
LIGHT_GRAY = (190, 190, 190)
RED        = (220,  50,  50)
GREEN      = ( 50, 200,  70)
BLUE       = ( 50, 110, 230)
YELLOW     = (230, 210,  40)
ORANGE     = (230, 130,  40)
CYAN       = ( 50, 210, 230)
PURPLE     = (160,  60, 220)


# ── Button ────────────────────────────────────────────────────────────────────
class Button:
    """Simple rectangular button with hover state."""

    def __init__(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        text: str,
        color: tuple = GRAY,
        hover_color: tuple = LIGHT_GRAY,
        text_color: tuple = WHITE,
        font_size: int = 26,
    ):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self._font = pygame.font.SysFont("Arial", font_size, bold=True)

    def draw(self, surface: pygame.Surface) -> None:
        mx, my = pygame.mouse.get_pos()
        bg = self.hover_color if self.rect.collidepoint(mx, my) else self.color
        pygame.draw.rect(surface, bg, self.rect, border_radius=9)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=9)
        surf = self._font.render(self.text, True, self.text_color)
        surface.blit(surf, surf.get_rect(center=self.rect.center))

    def is_clicked(self, event: pygame.event.Event) -> bool:
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


# ── Text helper ───────────────────────────────────────────────────────────────
def draw_text(
    surface: pygame.Surface,
    text: str,
    size: int,
    x: int,
    y: int,
    color: tuple = WHITE,
    bold: bool = False,
    center: bool = True,
) -> None:
    font = pygame.font.SysFont("Arial", size, bold=bold)
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    if center:
        rect.centerx = x
        rect.y = y
    else:
        rect.x, rect.y = x, y
    surface.blit(surf, rect)


# ── Shared road background ────────────────────────────────────────────────────
def _road_bg(surface: pygame.Surface, scroll: int = 0) -> None:
    """Draw an animated road backdrop for menu screens."""
    surface.fill(DARK_BG)
    pygame.draw.rect(surface, ROAD_SIDE, (0, 0, 120, H))
    pygame.draw.rect(surface, ROAD_SIDE, (480, 0, 120, H))
    pygame.draw.rect(surface, ROAD_DARK, (120, 0, 360, H))
    pygame.draw.line(surface, WHITE, (120, 0), (120, H), 3)
    pygame.draw.line(surface, WHITE, (480, 0), (480, H), 3)
    off = scroll % 60
    for y in range(-off, H + 60, 60):
        pygame.draw.rect(surface, (200, 200, 50), (298, y, 4, 38))


# ── Screens ───────────────────────────────────────────────────────────────────
def main_menu_screen(screen: pygame.Surface, clock: pygame.time.Clock) -> str:
    """Main menu. Returns 'PLAY' | 'LEADERBOARD' | 'SETTINGS' | 'QUIT'."""
    cx = W // 2
    btns = {
        "PLAY":        Button(cx - 100, 300, 200, 56, "▶  Play",       GREEN),
        "LEADERBOARD": Button(cx - 100, 375, 200, 56, "🏆  Scores",    BLUE),
        "SETTINGS":    Button(cx - 100, 450, 200, 56, "⚙  Settings",  GRAY),
        "QUIT":        Button(cx - 100, 525, 200, 56, "✕  Quit",       RED),
    }
    scroll = 0

    while True:
        _road_bg(screen, scroll)
        scroll += 3

        draw_text(screen, "TSIS 3 RACER",    52, cx, 110, YELLOW, bold=True)
        draw_text(screen, "Advanced Edition", 22, cx, 172, LIGHT_GRAY)

        for btn in btns.values():
            btn.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            for action, btn in btns.items():
                if btn.is_clicked(event):
                    return action
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "QUIT"

        pygame.display.flip()
        clock.tick(60)


def username_entry_screen(
    screen: pygame.Surface, clock: pygame.time.Clock
) -> str | None:
    """
    Name input screen.
    Returns the entered name string, or None if the player pressed Back/Escape.
    """
    font_input = pygame.font.SysFont("Arial", 32)
    name = ""
    scroll = 0
    cx = W // 2

    confirm_btn = Button(cx - 110, 490, 220, 56, "Start Race!", GREEN)
    back_btn    = Button(cx - 110, 558, 220, 52, "← Back",      GRAY)

    while True:
        _road_bg(screen, scroll)
        scroll += 2

        draw_text(screen, "Enter Your Name", 42, cx, 180, YELLOW, bold=True)
        draw_text(screen, "Max 16 characters", 18, cx, 248, LIGHT_GRAY)

        # Input box
        box = pygame.Rect(150, 280, 300, 56)
        pygame.draw.rect(screen, DARK_GRAY, box, border_radius=8)
        pygame.draw.rect(screen, WHITE, box, 2, border_radius=8)
        n_surf = font_input.render(name + "|", True, WHITE)
        screen.blit(n_surf, (box.x + 12, box.y + 12))

        confirm_btn.draw(screen)
        back_btn.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return name.strip() or "Player"
                elif event.key == pygame.K_ESCAPE:
                    return None
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif len(name) < 16 and event.unicode.isprintable():
                    name += event.unicode
            if confirm_btn.is_clicked(event):
                return name.strip() or "Player"
            if back_btn.is_clicked(event):
                return None

        pygame.display.flip()
        clock.tick(60)


def settings_screen(
    screen: pygame.Surface, clock: pygame.time.Clock, settings: dict
) -> dict:
    """
    Settings screen: sound toggle, car color picker, difficulty picker.
    Returns (possibly modified) settings dict.
    """
    s = settings.copy()
    car_colors   = ["red", "blue", "green", "yellow", "white"]
    difficulties = ["easy", "medium", "hard"]
    cx = W // 2
    scroll = 0

    save_btn = Button(cx - 100, 680, 200, 56, "Save & Back", GREEN)

    # Colour swatches
    col_map = {
        "red":    (220,  50,  50),
        "blue":   ( 50, 110, 230),
        "green":  ( 50, 200,  70),
        "yellow": (230, 210,  40),
        "white":  (240, 240, 240),
    }
    diff_col = {"easy": GREEN, "medium": YELLOW, "hard": RED}

    while True:
        _road_bg(screen, scroll)
        scroll += 1

        draw_text(screen, "SETTINGS", 48, cx, 70, YELLOW, bold=True)

        # ── Sound ─────────────────────────────────────────────────────────
        draw_text(screen, "Sound", 28, 170, 185, WHITE, center=False)
        s_text  = "ON" if s["sound"] else "OFF"
        s_color = GREEN if s["sound"] else RED
        snd_btn = Button(340, 178, 110, 42, s_text, s_color)
        snd_btn.draw(screen)

        # ── Car colour ────────────────────────────────────────────────────
        draw_text(screen, "Car Color", 28, 170, 265, WHITE, center=False)
        cidx = car_colors.index(s["car_color"]) if s["car_color"] in car_colors else 0
        prev_c = Button(280, 258, 38, 42, "<", DARK_GRAY)
        next_c = Button(440, 258, 38, 42, ">", DARK_GRAY)
        prev_c.draw(screen)
        next_c.draw(screen)
        pygame.draw.rect(screen, col_map[s["car_color"]], (328, 263, 104, 32), border_radius=6)
        draw_text(screen, s["car_color"].capitalize(), 19, 380, 267,
                  BLACK if s["car_color"] == "yellow" else WHITE)

        # ── Difficulty ────────────────────────────────────────────────────
        draw_text(screen, "Difficulty", 28, 170, 345, WHITE, center=False)
        didx = difficulties.index(s["difficulty"]) if s["difficulty"] in difficulties else 1
        prev_d = Button(280, 338, 38, 42, "<", DARK_GRAY)
        next_d = Button(440, 338, 38, 42, ">", DARK_GRAY)
        prev_d.draw(screen)
        next_d.draw(screen)
        pygame.draw.rect(screen, diff_col[s["difficulty"]], (328, 343, 104, 32), border_radius=6)
        draw_text(screen, s["difficulty"].capitalize(), 19, 380, 347,
                  BLACK if s["difficulty"] == "easy" else WHITE)

        # ── Legend ────────────────────────────────────────────────────────
        draw_text(screen, "← → keys or A/D to drive", 18, cx, 430, LIGHT_GRAY)
        draw_text(screen, "Collect power-ups: N=Nitro  S=Shield  R=Repair", 17, cx, 456, LIGHT_GRAY)

        save_btn.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return s
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return s
            if snd_btn.is_clicked(event):
                s["sound"] = not s["sound"]
            if prev_c.is_clicked(event):
                cidx = (cidx - 1) % len(car_colors)
                s["car_color"] = car_colors[cidx]
            if next_c.is_clicked(event):
                cidx = (cidx + 1) % len(car_colors)
                s["car_color"] = car_colors[cidx]
            if prev_d.is_clicked(event):
                didx = (didx - 1) % len(difficulties)
                s["difficulty"] = difficulties[didx]
            if next_d.is_clicked(event):
                didx = (didx + 1) % len(difficulties)
                s["difficulty"] = difficulties[didx]
            if save_btn.is_clicked(event):
                return s

        pygame.display.flip()
        clock.tick(60)


def game_over_screen(
    screen: pygame.Surface, clock: pygame.time.Clock, result: dict
) -> str:
    """
    Game-over screen. Returns 'RETRY' or 'MENU'.
    result keys: username, score, distance, coins
    """
    cx = W // 2
    retry_btn = Button(cx - 165, 570, 150, 56, "↺ Retry", GREEN)
    menu_btn  = Button(cx + 15,  570, 150, 56, "⌂ Menu",  GRAY)
    scroll = 0

    while True:
        _road_bg(screen, scroll)
        scroll += 1

        draw_text(screen, "GAME OVER", 58, cx, 90,  RED,        bold=True)
        draw_text(screen, f"Player:   {result.get('username','?')}", 26, cx, 210, LIGHT_GRAY)
        draw_text(screen, f"Score:    {result.get('score', 0)}",     32, cx, 270, YELLOW,     bold=True)
        draw_text(screen, f"Distance: {result.get('distance', 0)} m", 26, cx, 330, WHITE)
        draw_text(screen, f"Coins:    {result.get('coins', 0)}",      26, cx, 378, (210,180,40))

        if result.get("distance", 0) >= 2000:
            draw_text(screen, "🏁 RACE COMPLETE!", 30, cx, 440, GREEN, bold=True)

        retry_btn.draw(screen)
        menu_btn.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "MENU"
            if retry_btn.is_clicked(event):
                return "RETRY"
            if menu_btn.is_clicked(event):
                return "MENU"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return "RETRY"
                if event.key == pygame.K_ESCAPE:
                    return "MENU"

        pygame.display.flip()
        clock.tick(60)


def leaderboard_screen(
    screen: pygame.Surface, clock: pygame.time.Clock, entries: list[dict]
) -> None:
    """Top-10 leaderboard display. Exits on Back button or Escape."""
    cx = W // 2
    back_btn = Button(cx - 100, 722, 200, 52, "← Back", GRAY)
    scroll = 0

    rank_colors = [YELLOW, LIGHT_GRAY, ORANGE] + [WHITE] * 7
    col_x = [52, 120, 340, 470]
    col_h = ["#", "Name", "Score", "Dist"]

    while True:
        _road_bg(screen, scroll)
        scroll += 1

        draw_text(screen, "LEADERBOARD", 44, cx, 48, YELLOW, bold=True)

        # Header row
        for txt, x in zip(col_h, col_x):
            draw_text(screen, txt, 21, x, 112, LIGHT_GRAY, bold=True, center=False)
        pygame.draw.line(screen, LIGHT_GRAY, (44, 140), (556, 140), 1)

        if not entries:
            draw_text(screen, "No scores yet — race to set the first!", 22, cx, 340, LIGHT_GRAY)
        else:
            for i, e in enumerate(entries[:10]):
                y   = 150 + i * 54
                col = rank_colors[i]
                # Rank badge
                pygame.draw.circle(screen, col, (col_x[0] + 12, y + 14), 14)
                draw_text(screen, str(i + 1), 17, col_x[0] + 12, y + 5, BLACK, bold=True)
                draw_text(screen, e.get("name", "?")[:12],       22, col_x[1], y, col, center=False)
                draw_text(screen, str(e.get("score", 0)),         22, col_x[2], y, col, center=False)
                draw_text(screen, f"{e.get('distance', 0)} m",   22, col_x[3], y, col, center=False)

        back_btn.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return
            if back_btn.is_clicked(event):
                return

        pygame.display.flip()
        clock.tick(60)
