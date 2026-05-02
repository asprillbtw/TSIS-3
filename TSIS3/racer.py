"""
racer.py — Core gameplay: road, player, traffic, obstacles, coins, power-ups.
TSIS 3: Advanced Racer

Builds on Practice 10 (lane movement, coin spawn, coin counter) and
Practice 11 (weighted coins, enemy-speed scaling).
"""

import pygame
import random

# ── Layout constants ──────────────────────────────────────────────────────────
SCREEN_W, SCREEN_H = 600, 800
ROAD_L      = 120
ROAD_R      = 480
ROAD_W      = ROAD_R - ROAD_L           # 360
NUM_LANES   = 3
LANE_W      = ROAD_W // NUM_LANES        # 120
LANE_CENTERS = [ROAD_L + LANE_W * i + LANE_W // 2 for i in range(NUM_LANES)]
# 180, 300, 420

FPS              = 60
RACE_DISTANCE_M  = 2000    # total race length in metres
PX_PER_METRE     = 55      # 55 px of scroll == 1 m
NITRO_DURATION   = FPS * 4  # 4 s
POWERUP_LIFETIME = FPS * 8  # 8 s before disappearing

# ── Colour palette ────────────────────────────────────────────────────────────
BLACK      = (  0,   0,   0)
WHITE      = (255, 255, 255)
DARK_BG    = ( 18,  18,  35)
ROAD_COLOR = ( 55,  55,  55)
ROAD_SIDE  = ( 25,  75,  25)
LANE_LINE  = (205, 205,  45)
DARK_GRAY  = ( 40,  40,  40)
GRAY       = ( 90,  90,  90)
RED        = (220,  50,  50)
GREEN      = ( 50, 200,  70)
BLUE       = ( 50, 110, 230)
YELLOW     = (230, 210,  40)
ORANGE     = (230, 130,  40)
CYAN       = ( 50, 210, 230)
PURPLE     = (160,  60, 220)
BROWN      = (139,  90,  43)

CAR_COLORS = {
    "red":    (220,  50,  50),
    "blue":   ( 50, 110, 230),
    "green":  ( 50, 200,  70),
    "yellow": (230, 210,  40),
    "white":  (240, 240, 240),
}

# ── Difficulty tuning ─────────────────────────────────────────────────────────
DIFF = {
    "easy":   dict(base_speed=3.5, traffic_iv=130, obstacle_iv=160, powerup_iv=190),
    "medium": dict(base_speed=5.5, traffic_iv= 95, obstacle_iv=115, powerup_iv=175),
    "hard":   dict(base_speed=7.5, traffic_iv= 60, obstacle_iv= 80, powerup_iv=200),
}


# ═══════════════════════════════════════════════════════════════════════════════
# ── Entities ──────────────────────────────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════

class PlayerCar:
    W, H = 42, 72

    def __init__(self, color: tuple):
        self.lane     = 1
        self.x        = float(LANE_CENTERS[1])
        self.target_x = self.x
        self.y        = float(SCREEN_H - 130)
        self.color    = color

    # Lane switching (from Practice 10)
    def move_left(self):
        if self.lane > 0:
            self.lane -= 1
            self.target_x = float(LANE_CENTERS[self.lane])

    def move_right(self):
        if self.lane < NUM_LANES - 1:
            self.lane += 1
            self.target_x = float(LANE_CENTERS[self.lane])

    def update(self):
        dx = self.target_x - self.x
        self.x += dx * 0.18 if abs(dx) > 1 else dx

    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x) - self.W // 2, int(self.y) - self.H // 2, self.W, self.H)

    def draw(self, surface: pygame.Surface, shielded: bool = False, nitro: bool = False):
        r = self.get_rect()
        # Body
        pygame.draw.rect(surface, self.color, r, border_radius=7)
        # Windshield
        pygame.draw.rect(surface, (140, 200, 255), (r.x + 7, r.y + 9, r.w - 14, 20), border_radius=4)
        # Rear window
        pygame.draw.rect(surface, (100, 170, 220), (r.x + 8, r.bottom - 28, r.w - 16, 14), border_radius=3)
        # Tail lights
        pygame.draw.rect(surface, RED,   (r.x + 3,        r.bottom - 10, 10, 6), border_radius=2)
        pygame.draw.rect(surface, RED,   (r.right - 13,   r.bottom - 10, 10, 6), border_radius=2)
        # Wheels
        wc = (28, 28, 28)
        for wx, wy in [(r.x - 5, r.y + 8), (r.right - 3, r.y + 8),
                       (r.x - 5, r.bottom - 24), (r.right - 3, r.bottom - 24)]:
            pygame.draw.rect(surface, wc, (wx, wy, 8, 16), border_radius=3)
        # Shield glow
        if shielded:
            s = r.inflate(14, 14)
            pygame.draw.ellipse(surface, CYAN, s, 3)
        # Nitro flame
        if nitro:
            for _ in range(4):
                fx = r.centerx + random.randint(-14, 14)
                fy = r.bottom  + random.randint(4, 22)
                pygame.draw.circle(surface, ORANGE, (fx, fy), random.randint(4, 9))
                pygame.draw.circle(surface, YELLOW, (fx, fy), random.randint(2, 5))


# ─────────────────────────────────────────────────────────────────────────────

class TrafficCar:
    W, H   = 42, 66
    COLORS = [
        (210, 55, 55), (55, 120, 210), (55, 190, 75),
        (200, 150, 50), (180, 55, 185), (55, 185, 185),
        (210, 180, 55), (130, 130, 210),
    ]

    def __init__(self, lane: int, speed: float):
        self.lane  = lane
        self.x     = float(LANE_CENTERS[lane])
        self.y     = float(-self.H)
        self.speed = speed
        self.color = random.choice(self.COLORS)

    def update(self, scroll_speed: float):
        self.y += scroll_speed * 0.55 + 1.2

    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x) - self.W // 2, int(self.y) - self.H // 2, self.W, self.H)

    def draw(self, surface: pygame.Surface):
        r = self.get_rect()
        pygame.draw.rect(surface, self.color, r, border_radius=7)
        pygame.draw.rect(surface, (140, 200, 255), (r.x + 7, r.y + 10, r.w - 14, 18), border_radius=3)
        pygame.draw.rect(surface, RED, (r.x + 4, r.bottom - 11, r.w - 8, 7), border_radius=2)
        wc = (28, 28, 28)
        for wx, wy in [(r.x - 4, r.y + 8), (r.right - 4, r.y + 8),
                       (r.x - 4, r.bottom - 24), (r.right - 4, r.bottom - 24)]:
            pygame.draw.rect(surface, wc, (wx, wy, 8, 16), border_radius=3)

    def off_screen(self) -> bool:
        return self.y > SCREEN_H + self.H + 10


# ─────────────────────────────────────────────────────────────────────────────

class Obstacle:
    """oil_spill | barrier | pothole"""

    def __init__(self, lane: int, otype: str = ""):
        self.lane  = lane
        self.x     = float(LANE_CENTERS[lane])
        self.y     = float(-40)
        self.type  = otype or random.choices(
            ["oil_spill", "barrier", "pothole"], weights=[35, 40, 25]
        )[0]
        if self.type == "oil_spill":
            self.w, self.h = 68, 28
        elif self.type == "barrier":
            self.w, self.h = 76, 22
        else:
            self.w, self.h = 52, 22

    def update(self, speed: float):
        self.y += speed

    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x) - self.w // 2, int(self.y) - self.h // 2, self.w, self.h)

    def draw(self, surface: pygame.Surface):
        r = self.get_rect()
        if self.type == "oil_spill":
            pygame.draw.ellipse(surface, (25, 25, 70), r)
            pygame.draw.ellipse(surface, (60, 60, 180), r, 2)
            inner = r.inflate(-16, -8)
            pygame.draw.ellipse(surface, (50, 50, 140), inner)
            # rainbow shimmer dots
            for _ in range(4):
                sx = r.x + random.randint(6, r.w - 6)
                sy = r.y + random.randint(2, r.h - 2)
                pygame.draw.circle(surface, random.choice([CYAN, PURPLE, GREEN]),
                                   (sx, sy), 2)
        elif self.type == "barrier":
            pygame.draw.rect(surface, ORANGE, r, border_radius=4)
            pygame.draw.rect(surface, WHITE,  r, 2, border_radius=4)
            for i in range(4):
                sx = r.x + 8 + i * 16
                pygame.draw.line(surface, WHITE, (sx, r.y), (sx + 6, r.bottom), 3)
        else:  # pothole
            pygame.draw.ellipse(surface, (22, 22, 22), r)
            pygame.draw.ellipse(surface, (55, 55, 55), r.inflate(-8, -4), 1)

    def off_screen(self) -> bool:
        return self.y > SCREEN_H + 50


# ─────────────────────────────────────────────────────────────────────────────
# Coins — weighted (Practice 11)
# ─────────────────────────────────────────────────────────────────────────────

_COIN_TYPES = [
    ("bronze", 1,  (180,  90,  30), 62),   # (name, value, color, weight)
    ("silver", 3,  (180, 180, 180), 30),
    ("gold",   5,  (230, 190,  20),  8),
]

class Coin:
    R = 13

    def __init__(self, lane: int):
        self.lane = lane
        self.x    = float(LANE_CENTERS[lane])
        self.y    = float(-20)
        total     = sum(t[3] for t in _COIN_TYPES)
        r = random.randint(1, total)
        acc = 0
        for name, val, color, w in _COIN_TYPES:
            acc += w
            if r <= acc:
                self.name, self.value, self.color = name, val, color
                break

    def update(self, speed: float):
        self.y += speed

    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x) - self.R, int(self.y) - self.R, self.R * 2, self.R * 2)

    def draw(self, surface: pygame.Surface):
        cx, cy = int(self.x), int(self.y)
        pygame.draw.circle(surface, self.color, (cx, cy), self.R)
        pygame.draw.circle(surface, WHITE,       (cx, cy), self.R, 2)
        f = pygame.font.SysFont("Arial", 12, bold=True)
        s = f.render(str(self.value), True, WHITE)
        surface.blit(s, (cx - s.get_width() // 2, cy - s.get_height() // 2))

    def off_screen(self) -> bool:
        return self.y > SCREEN_H + 20


# ─────────────────────────────────────────────────────────────────────────────

class PowerUp:
    """Nitro | Shield | Repair"""
    S = 30  # sprite size

    def __init__(self, lane: int):
        self.lane = lane
        self.x    = float(LANE_CENTERS[lane])
        self.y    = float(-34)
        self.type = random.choice(["nitro", "shield", "repair"])
        self.age  = 0

        self._COLOR = {"nitro": ORANGE, "shield": CYAN, "repair": GREEN}
        self._LABEL = {"nitro": "N",    "shield": "S",  "repair": "R"}

    def update(self, speed: float):
        self.y   += speed
        self.age += 1

    def get_rect(self) -> pygame.Rect:
        half = self.S // 2
        return pygame.Rect(int(self.x) - half, int(self.y) - half, self.S, self.S)

    def draw(self, surface: pygame.Surface):
        fade   = max(0, min(255, int(255 * (POWERUP_LIFETIME - self.age) / FPS)))
        color  = self._COLOR[self.type]
        r      = self.get_rect()
        pygame.draw.rect(surface, color, r, border_radius=9)
        pygame.draw.rect(surface, WHITE, r, 2,  border_radius=9)
        # outer glow (pulsing)
        pulse = abs((self.age % 30) - 15) / 15     # 0→1
        glow_r = r.inflate(int(8 * pulse), int(8 * pulse))
        pygame.draw.rect(surface, color, glow_r, 1, border_radius=11)
        f = pygame.font.SysFont("Arial", 19, bold=True)
        s = f.render(self._LABEL[self.type], True, WHITE)
        surface.blit(s, (r.centerx - s.get_width() // 2, r.centery - s.get_height() // 2))

    def expired(self) -> bool:
        return self.age >= POWERUP_LIFETIME

    def off_screen(self) -> bool:
        return self.y > SCREEN_H + 34


# ─────────────────────────────────────────────────────────────────────────────

class RoadEvent:
    """nitro_strip | speed_bump — brief track features (Practice 3.1)."""

    def __init__(self, lane: int, etype: str):
        self.lane  = lane
        self.x     = float(LANE_CENTERS[lane])
        self.y     = float(-22)
        self.type  = etype
        self.w     = LANE_W - 12
        self.h     = 22

    def update(self, speed: float):
        self.y += speed

    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x) - self.w // 2, int(self.y) - self.h // 2, self.w, self.h)

    def draw(self, surface: pygame.Surface):
        r = self.get_rect()
        if self.type == "nitro_strip":
            pygame.draw.rect(surface, (30, 230, 80), r, border_radius=5)
            pygame.draw.rect(surface, WHITE, r, 1, border_radius=5)
            f = pygame.font.SysFont("Arial", 11, bold=True)
            s = f.render("NITRO", True, BLACK)
            surface.blit(s, (r.centerx - s.get_width() // 2, r.centery - s.get_height() // 2))
        else:  # speed_bump
            pygame.draw.rect(surface, YELLOW, r, border_radius=4)
            for i in range(5):
                bx = r.x + 7 + i * 13
                pygame.draw.ellipse(surface, ORANGE, (bx, r.y + 3, 10, r.h - 6))
            f = pygame.font.SysFont("Arial", 10)
            s = f.render("BUMP", True, DARK_GRAY)
            surface.blit(s, (r.centerx - s.get_width() // 2, r.y - 12))

    def off_screen(self) -> bool:
        return self.y > SCREEN_H + 30


# ─────────────────────────────────────────────────────────────────────────────

class LaneHazard:
    """Persistent slow-zone painted on the road surface (Practice 3.1)."""

    def __init__(self, lane: int):
        self.lane = lane
        self.x    = float(LANE_CENTERS[lane])
        self.y    = float(random.randint(-400, -60))
        self.w    = LANE_W - 10
        self.h    = 70

    def update(self, speed: float):
        self.y += speed

    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x) - self.w // 2, int(self.y), self.w, self.h)

    def draw(self, surface: pygame.Surface):
        r = self.get_rect()
        hazard_surf = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
        hazard_surf.fill((255, 60, 60, 55))
        surface.blit(hazard_surf, r)
        pygame.draw.rect(surface, (255, 110, 110), r, 1)
        f = pygame.font.SysFont("Arial", 11)
        s = f.render("⚠ SLOW", True, (255, 130, 130))
        surface.blit(s, (r.centerx - s.get_width() // 2, r.y + 4))

    def off_screen(self) -> bool:
        return self.y > SCREEN_H + 80


# ═══════════════════════════════════════════════════════════════════════════════
# ── Game class ────────────────────────────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════

class Game:

    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock, settings: dict):
        self.screen   = screen
        self.clock    = clock
        self.settings = settings

        diff          = settings.get("difficulty", "medium")
        cfg           = DIFF.get(diff, DIFF["medium"])
        car_color     = CAR_COLORS.get(settings.get("car_color", "red"), (220, 50, 50))

        # Player (Practice 10)
        self.player   = PlayerCar(car_color)

        # Speed / physics
        self.base_speed   = cfg["base_speed"]
        self.scroll_speed = self.base_speed
        self.road_offset  = 0.0

        # Spawn intervals
        self.traffic_iv   = cfg["traffic_iv"]
        self.obstacle_iv  = cfg["obstacle_iv"]
        self.coin_iv      = 55
        self.powerup_iv   = cfg["powerup_iv"]
        self.event_iv     = 280
        self.hazard_iv    = 380

        # Spawn timers
        self.t_traffic = self.t_obstacle = self.t_coin = 0
        self.t_powerup = self.t_event = self.t_hazard = 0

        # Entities
        self.traffic:     list[TrafficCar] = []
        self.obstacles:   list[Obstacle]   = []
        self.coins:       list[Coin]       = []
        self.powerups:    list[PowerUp]    = []
        self.events:      list[RoadEvent]  = []
        self.hazards:     list[LaneHazard] = []

        # Scoring (Practice 10 / 11)
        self.coins_collected = 0
        self.coin_score      = 0
        self.powerup_bonus   = 0
        self.distance_px     = 0.0
        self.distance_m      = 0.0
        self.score           = 0

        # Power-up state (only one active at a time)
        self.active_pu_type  = None   # "nitro" | "shield" | None
        self.shielded        = False
        self.nitro_on        = False
        self.nitro_ticks     = 0
        self.shield_pu_ticks = 0     # informational only (no time-out for shield)

        # HUD fonts
        self.f_hud   = pygame.font.SysFont("Arial", 21, bold=True)
        self.f_small = pygame.font.SysFont("Arial", 16)
        self.f_big   = pygame.font.SysFont("Arial", 78, bold=True)

        self.running  = True
        self.finished = False

        # Pre-seed a couple of hazards
        for _ in range(2):
            self._spawn_hazard()

    # ── Spawn helpers ──────────────────────────────────────────────────────────

    def _safe_lanes_for_spawn(self, exclude_player: bool = True) -> list[int]:
        all_lanes = list(range(NUM_LANES))
        if exclude_player:
            all_lanes = [l for l in all_lanes if l != self.player.lane]
        return all_lanes or list(range(NUM_LANES))

    def _spawn_traffic(self):
        lane = random.choice(list(range(NUM_LANES)))
        self.traffic.append(TrafficCar(lane, self.scroll_speed))

    def _spawn_obstacle(self):
        lane = random.choice(list(range(NUM_LANES)))
        self.obstacles.append(Obstacle(lane))

    def _spawn_coin(self):
        lane = random.choice(list(range(NUM_LANES)))
        self.coins.append(Coin(lane))

    def _spawn_powerup(self):
        if len(self.powerups) < 2:
            lane = random.choice(self._safe_lanes_for_spawn(exclude_player=False))
            self.powerups.append(PowerUp(lane))

    def _spawn_event(self):
        lane  = random.choice(list(range(NUM_LANES)))
        etype = random.choices(["nitro_strip", "speed_bump"], weights=[45, 55])[0]
        self.events.append(RoadEvent(lane, etype))

    def _spawn_hazard(self):
        if len(self.hazards) < 3:
            lane = random.choice(list(range(NUM_LANES)))
            self.hazards.append(LaneHazard(lane))

    # ── Power-up logic ─────────────────────────────────────────────────────────

    def _collect_powerup(self, pu: PowerUp):
        """Apply a collected power-up (only one active at a time)."""
        # Cancel any existing timed power-up before applying new one
        if pu.type == "nitro":
            self.active_pu_type = "nitro"
            self.nitro_on       = True
            self.nitro_ticks    = NITRO_DURATION
            self.shield_pu_ticks = 0
            self.shielded        = False
        elif pu.type == "shield":
            self.active_pu_type  = "shield"
            self.shielded        = True
            self.nitro_on        = False
            self.nitro_ticks     = 0
            self.shield_pu_ticks = 1   # alive until hit
        elif pu.type == "repair":
            # Instant: clear nearest obstacle in player's lane
            lane_obs = [o for o in self.obstacles if o.lane == self.player.lane]
            if lane_obs:
                self.obstacles.remove(lane_obs[0])
            # Also clear shield/nitro? No — repair is separate.
            self.active_pu_type = None   # repair is instant, no lingering display
            self.powerup_bonus  += 60

        if pu.type != "repair":
            self.powerup_bonus += 30

    def _handle_traffic_collision(self) -> bool:
        """Return True → game over; False → absorbed (shield)."""
        if self.shielded:
            self.shielded        = False
            self.active_pu_type  = None
            self.shield_pu_ticks = 0
            return False
        return True

    def _handle_obstacle_collision(self, obs: Obstacle) -> bool:
        """Return True → game over; False → absorbed or slow."""
        if obs.type == "oil_spill":
            self.scroll_speed = max(2.0, self.scroll_speed - 1.8)
            return False
        if self.shielded:
            self.shielded        = False
            self.active_pu_type  = None
            self.shield_pu_ticks = 0
            return False
        return True

    # ── Difficulty scaling ─────────────────────────────────────────────────────

    def _scale_difficulty(self):
        milestone         = int(self.distance_m) // 300
        natural_speed     = min(self.base_speed + milestone * 0.7, self.base_speed * 2.4)
        if self.nitro_on:
            self.scroll_speed = min(natural_speed * 1.55, self.base_speed * 3.5)
        else:
            self.scroll_speed = natural_speed
        self.traffic_iv   = max(28, DIFF[self.settings.get("difficulty","medium")]["traffic_iv"]  - milestone * 7)
        self.obstacle_iv  = max(38, DIFF[self.settings.get("difficulty","medium")]["obstacle_iv"] - milestone * 5)

    # ── Main game loop ─────────────────────────────────────────────────────────

    def run(self) -> dict:
        """Run the game loop. Returns result dict."""
        self._countdown()
        while self.running and not self.finished:
            self.clock.tick(FPS)
            self._handle_input()
            self._update()
            self._draw()
            pygame.display.flip()
        return self._result()

    def _countdown(self):
        for label in ["3", "2", "1", "GO!"]:
            for _ in range(FPS):
                self._draw_road()
                s = self.f_big.render(label, True, YELLOW)
                self.screen.blit(s, s.get_rect(center=(SCREEN_W // 2, SCREEN_H // 2)))
                pygame.display.flip()
                self.clock.tick(FPS)
                for e in pygame.event.get():
                    if e.type == pygame.QUIT:
                        self.running = False
                        return

    def _handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_LEFT,  pygame.K_a): self.player.move_left()
                if event.key in (pygame.K_RIGHT, pygame.K_d): self.player.move_right()
                if event.key == pygame.K_ESCAPE:               self.running = False

    # ── Update ────────────────────────────────────────────────────────────────

    def _update(self):
        # Road scroll
        self.road_offset  += self.scroll_speed
        self.distance_px  += self.scroll_speed
        self.distance_m    = self.distance_px / PX_PER_METRE

        # Score  =  coin score + distance points + power-up bonus  (Practice 11)
        self.score = self.coin_score + int(self.distance_m * 2) + self.powerup_bonus

        if self.distance_m >= RACE_DISTANCE_M:
            self.finished = True
            return

        # Difficulty (Practice 11 enemy-speed scaling + new scaling)
        self._scale_difficulty()

        # Spawn timers
        self.t_traffic += 1; self.t_obstacle += 1; self.t_coin += 1
        self.t_powerup += 1; self.t_event   += 1; self.t_hazard += 1

        if self.t_traffic >= self.traffic_iv:
            self._spawn_traffic();  self.t_traffic = 0
        if self.t_obstacle >= self.obstacle_iv:
            self._spawn_obstacle(); self.t_obstacle = 0
        if self.t_coin >= self.coin_iv:
            self._spawn_coin();     self.t_coin = 0
        if self.t_powerup >= self.powerup_iv:
            self._spawn_powerup();  self.t_powerup = 0
        if self.t_event >= self.event_iv:
            self._spawn_event();    self.t_event = 0
        if self.t_hazard >= self.hazard_iv:
            self._spawn_hazard();   self.t_hazard = 0

        # Nitro timer
        if self.nitro_on:
            self.nitro_ticks -= 1
            if self.nitro_ticks <= 0:
                self.nitro_on       = False
                self.active_pu_type = None

        self.player.update()
        pr = self.player.get_rect()

        # Traffic
        for car in self.traffic[:]:
            car.update(self.scroll_speed)
            if car.off_screen():
                self.traffic.remove(car); continue
            if car.get_rect().colliderect(pr):
                if self._handle_traffic_collision():
                    self.running = False; return
                self.traffic.remove(car)

        # Obstacles
        for obs in self.obstacles[:]:
            obs.update(self.scroll_speed)
            if obs.off_screen():
                self.obstacles.remove(obs); continue
            if obs.get_rect().colliderect(pr):
                if self._handle_obstacle_collision(obs):
                    self.running = False; return
                self.obstacles.remove(obs)

        # Coins  (Practice 10 + weighted Practice 11)
        for coin in self.coins[:]:
            coin.update(self.scroll_speed)
            if coin.off_screen():
                self.coins.remove(coin); continue
            if coin.get_rect().colliderect(pr):
                self.coins_collected += 1
                self.coin_score      += coin.value * 10
                # Practice 11: increase base speed every 5 coins
                if self.coins_collected % 5 == 0:
                    self.base_speed = min(self.base_speed + 0.4, 14.0)
                self.coins.remove(coin)

        # Power-ups
        for pu in self.powerups[:]:
            pu.update(self.scroll_speed)
            if pu.expired() or pu.off_screen():
                self.powerups.remove(pu); continue
            if pu.get_rect().colliderect(pr):
                self._collect_powerup(pu)
                self.powerups.remove(pu)

        # Road events (nitro strip / speed bump)
        for ev in self.events[:]:
            ev.update(self.scroll_speed)
            if ev.off_screen():
                self.events.remove(ev); continue
            if ev.get_rect().colliderect(pr):
                if ev.type == "nitro_strip" and not self.nitro_on:
                    self.scroll_speed = min(self.scroll_speed * 1.35, self.base_speed * 3.0)
                    self.powerup_bonus += 12
                elif ev.type == "speed_bump":
                    self.scroll_speed = max(2.0, self.scroll_speed * 0.68)

        # Lane hazards (slow zones)
        for hz in self.hazards[:]:
            hz.update(self.scroll_speed)
            if hz.off_screen():
                self.hazards.remove(hz); continue
            if hz.get_rect().colliderect(pr):
                self.scroll_speed = max(2.0, self.scroll_speed * 0.93)

    # ── Draw ──────────────────────────────────────────────────────────────────

    def _draw_road(self):
        self.screen.fill(DARK_BG)
        pygame.draw.rect(self.screen, ROAD_SIDE, (0,       0, ROAD_L, SCREEN_H))
        pygame.draw.rect(self.screen, ROAD_SIDE, (ROAD_R,  0, SCREEN_W - ROAD_R, SCREEN_H))
        pygame.draw.rect(self.screen, ROAD_COLOR, (ROAD_L, 0, ROAD_W, SCREEN_H))
        pygame.draw.line(self.screen, WHITE, (ROAD_L, 0), (ROAD_L, SCREEN_H), 3)
        pygame.draw.line(self.screen, WHITE, (ROAD_R, 0), (ROAD_R, SCREEN_H), 3)
        # Dashed lane dividers (Practice 10)
        for lane in range(1, NUM_LANES):
            lx   = ROAD_L + lane * LANE_W
            off  = int(self.road_offset) % 60
            y    = -off
            while y < SCREEN_H:
                pygame.draw.rect(self.screen, LANE_LINE, (lx - 2, y, 4, 38))
                y += 60

    def _draw_hud(self):
        # Dark panel behind HUD
        panel = pygame.Surface((SCREEN_W, 58), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 175))
        self.screen.blit(panel, (0, 0))

        # Score
        self.screen.blit(
            self.f_hud.render(f"Score: {self.score}", True, YELLOW), (10, 9)
        )
        # Coins
        self.screen.blit(
            self.f_hud.render(f"Coins: {self.coins_collected}", True, (210, 185, 45)), (10, 33)
        )

        # Progress bar
        bar_w = 210
        bar_x = SCREEN_W // 2 - bar_w // 2
        progress = min(1.0, self.distance_m / RACE_DISTANCE_M)
        pygame.draw.rect(self.screen, DARK_GRAY, (bar_x, 10, bar_w, 16), border_radius=5)
        pygame.draw.rect(self.screen, GREEN,     (bar_x, 10, int(bar_w * progress), 16), border_radius=5)
        pygame.draw.rect(self.screen, WHITE,     (bar_x, 10, bar_w, 16), 1, border_radius=5)

        dist_txt = self.f_small.render(
            f"{int(self.distance_m)} / {RACE_DISTANCE_M} m", True, WHITE
        )
        self.screen.blit(dist_txt, (SCREEN_W // 2 - dist_txt.get_width() // 2, 29))

        # Speed
        spd = self.f_small.render(f"{int(self.scroll_speed * 12)} km/h", True, WHITE)
        self.screen.blit(spd, (SCREEN_W - spd.get_width() - 10, 9))

        # Active power-up display
        if self.active_pu_type == "nitro":
            remaining = self.nitro_ticks / FPS
            label = f"NITRO  {remaining:.1f}s"
            pu_col = ORANGE
        elif self.active_pu_type == "shield":
            label  = "SHIELD  ON"
            pu_col = CYAN
        else:
            label, pu_col = None, None

        if label:
            pu_rect = pygame.Rect(SCREEN_W - 138, 29, 128, 22)
            pygame.draw.rect(self.screen, pu_col, pu_rect, border_radius=5)
            pu_s = self.f_small.render(label, True, BLACK)
            self.screen.blit(pu_s, (pu_rect.centerx - pu_s.get_width() // 2, pu_rect.y + 3))

    def _draw(self):
        self._draw_road()

        # Back-to-front draw order
        for hz  in self.hazards:   hz.draw(self.screen)
        for ev  in self.events:    ev.draw(self.screen)
        for obs in self.obstacles: obs.draw(self.screen)
        for c   in self.coins:     c.draw(self.screen)
        for pu  in self.powerups:  pu.draw(self.screen)
        for car in self.traffic:   car.draw(self.screen)

        self.player.draw(self.screen, shielded=self.shielded, nitro=self.nitro_on)
        self._draw_hud()

    # ── Result ────────────────────────────────────────────────────────────────

    def _result(self) -> dict:
        return {
            "score":    self.score,
            "distance": int(self.distance_m),
            "coins":    self.coins_collected,
        }
