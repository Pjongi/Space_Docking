import random
import time
import threading
import readchar
from readchar import key
from rich.live import Live
from rich.layout import Layout
from rich.panel import Panel
from rich.align import Align
from rich.table import Table
from rich import box

BG_COLOR = "on #050a10"
GRID_COLOR = "#1a2b3c"
HUD_DIM = "blue"
HUD_ACTIVE = "bright_cyan"
WARN_COLOR = "bold red"
OK_COLOR = "bold green"

ALIGN_TOLERANCE_X = 3.5
ALIGN_TOLERANCE_Y = 2.5
TARGET_DIST = 5.0
MAX_SPEED = 2.0

SPRITE_FAR = ["·"]
SPRITE_MID = [" ▄▀▀▄ ", " ▀▄▄▀ "]
SPRITE_CLOSE = ["  ▗▄▄▄▄▄▖  ", " ▐█▀   ▀█▌ ", " ▐█▄   ▄█▌ ", "  ▝▀▀▀▀▀▘  "]
SPRITE_MASSIVE = [
    "▟█████████████████████▙",
    "██▛▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▜██",
    "██▌ ░░░░░░░░░░░░░░░ ▐██",
    "██▌ ░░░░░░   ░░░░░░ ▐██",
    "██▌ ░░░   (+)   ░░░ ▐██",
    "██▌ ░░░░░░   ░░░░░░ ▐██",
    "██▌ ░░░░░░░░░░░░░░░ ▐██",
    "██▙▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▟██",
    "▜█████████████████████▛"
]


class Spacecraft:
    def __init__(self):
        self.x = random.randint(-15, 15)
        self.y = random.randint(-10, 10)
        self.dist = 180.0
        self.vel = 0.0
        self.drift_x = random.uniform(-0.04, 0.04)
        self.drift_y = random.uniform(-0.02, 0.02)
        self.log = ["> SYSTEM INITIALIZED", "> ORBITAL INSERTION COMPLETE"]
        self.status = "APPROACH"
        self.is_ready = False
        self.running = True

    def update(self):
        if self.status == "DOCKED": return
        self.x += self.drift_x
        self.y += self.drift_y
        self.dist -= self.vel
        if self.dist < 0: self.dist = 0

        aligned = abs(self.x) < ALIGN_TOLERANCE_X and abs(self.y) < ALIGN_TOLERANCE_Y
        close = self.dist < TARGET_DIST
        slow = 0 <= self.vel <= MAX_SPEED
        self.is_ready = aligned and close and slow

    def thrust(self, dx, dy):
        self.drift_x += dx
        self.drift_y += dy

    def engine(self, amount):
        self.vel += amount

    def try_dock(self):
        if self.is_ready:
            self.status = "DOCKED"
            self.log.append(f"[{OK_COLOR}]>>> HARD DOCK CONFIRMED <<<[/]")
        else:
            self.log.append(f"[{WARN_COLOR}]>>> DOCKING FAILED - CHECK PARAMETERS <<<[/]")


def draw_text(grid, text, y, x, color=None, width=100, height=36):
    if y < 0 or y >= height: return
    for i, char in enumerate(text):
        gx = x + i
        if 0 <= gx < width:
            style = f"[{color}]" if color else ""
            end_style = "[/]" if color else ""
            grid[y][gx] = f"{style}{char}{end_style}"


def draw_sprite(grid, sprite, center_y, center_x, color, width, height):
    sprite_h = len(sprite)
    start_y = int(center_y - (sprite_h // 2))
    start_x = int(center_x - (len(sprite[0]) // 2)) if sprite_h > 0 else 0

    for r in range(sprite_h):
        gy = start_y + r
        if gy < 0 or gy >= height: continue
        row_str = sprite[r]
        for c in range(len(row_str)):
            gx = start_x + c
            if 0 <= gx < width:
                char = row_str[c]
                if char != " ":
                    grid[gy][gx] = f"[{color}]{char}[/]"


def make_radar(ship, width=100, height=36):
    center_x, center_y = width // 2, height // 2

    if ship.status == "DOCKED":
        hud_color, main_color = "black on green", OK_COLOR
    elif ship.is_ready:
        hud_color = OK_COLOR if int(time.time() * 4) % 2 == 0 else "green"
        main_color = OK_COLOR
    else:
        hud_color, main_color = HUD_DIM, HUD_ACTIVE

    grid = [[" " for _ in range(width)] for _ in range(height)]

    for y in range(0, height, 8):
        for x in range(0, width, 16):
            grid[y][x] = f"[{GRID_COLOR}]·[/]"

    for x in range(width):
        if x % 2 == 0:
            char = "─" if abs(x - center_x) > 4 else "═"
            grid[center_y][x] = f"[{GRID_COLOR}]{char}[/]"
    for y in range(height):
        if y % 2 == 0:
            char = "│" if abs(y - center_y) > 2 else "║"
            grid[y][center_x] = f"[{GRID_COLOR}]{char}[/]"
    grid[center_y][center_x] = f"[{OK_COLOR}]+[/]"

    parallax = 1.0 + (120.0 / (ship.dist + 1.0))
    tgt_x = center_x + (ship.x * parallax)
    tgt_y = center_y + (ship.y * parallax * 0.5)

    if ship.dist > 120:
        sprite, col = SPRITE_FAR, HUD_DIM
    elif ship.dist > 60:
        sprite, col = SPRITE_MID, "cyan"
    elif ship.dist > 15:
        sprite, col = SPRITE_CLOSE, "bright_cyan"
    else:
        sprite, col = SPRITE_MASSIVE, "white" if not ship.is_ready else "black on green"

    draw_sprite(grid, sprite, tgt_y, tgt_x, col, width, height)

    bar_height = height - 6
    fill_level = 1.0 - (min(ship.dist, 200.0) / 200.0)
    fill_idx = int(fill_level * bar_height)

    for i in range(bar_height):
        y = height - 4 - i
        is_filled = i < fill_idx
        char = "█" if is_filled else "░"
        col = OK_COLOR if ship.dist < TARGET_DIST else (HUD_ACTIVE if is_filled else GRID_COLOR)
        grid[y][4] = f"[{col}]{char}[/]"
        grid[y][5] = f"[{col}]{char}[/]"

    marker_y = height - 4 - fill_idx
    marker_text = f"◄ {ship.dist:.1f}m"
    draw_text(grid, marker_text, marker_y, 7, color=OK_COLOR, width=width, height=height)

    render_text = "".join(["".join(row) + "\n" for row in grid])

    return Panel(
        Align.center(render_text),
        title=f"[{hud_color}] ORBITAL DOCKING SYSTEM v1.0 [/]",
        style=f"white {BG_COLOR}",
        border_style=main_color if ship.is_ready else HUD_DIM,
        box=box.HEAVY
    )


def make_info(ship):
    grid = Table.grid(expand=True)
    grid.add_column(justify="left", width=12)
    grid.add_column(justify="right")

    def fc(v, l): return OK_COLOR if abs(v) <= l else WARN_COLOR

    grid.add_row("VELOCITY", f"[{fc(ship.vel, MAX_SPEED)}]{ship.vel:+.2f} m/s[/]")
    grid.add_row("DRIFT X", f"[{fc(ship.x, ALIGN_TOLERANCE_X)}]{ship.drift_x:+.2f}[/]")
    grid.add_row("DRIFT Y", f"[{fc(ship.y, ALIGN_TOLERANCE_Y)}]{ship.drift_y:+.2f}[/]")

    st, st_s = ("SECURED", "black on green") if ship.status == "DOCKED" else \
        ("READY", "reverse green") if ship.is_ready else \
            ("MANUAL", "blue")
    grid.add_row("\nSTATUS", f"\n[{st_s}] {st} [/]")
    return Panel(grid, title="FLIGHT DATA", style=f"cyan {BG_COLOR}", border_style="blue")


def get_layout(ship):
    layout = Layout()
    layout.split_row(Layout(name="sidebar", size=30), Layout(name="main"))
    layout["sidebar"].split_column(Layout(name="info", size=14), Layout(name="log"))
    layout["sidebar"]["info"].update(make_info(ship))
    layout["sidebar"]["log"].update(Panel("\n".join(ship.log[-15:]), title="LOG", style=f"dim white {BG_COLOR}"))
    layout["main"].update(make_radar(ship))
    return layout


def input_thread(ship):
    while ship.running:
        k = readchar.readkey()
        if k == 'q':
            ship.running = False; break
        elif k == key.UP:
            ship.thrust(0, 0.01)
        elif k == key.DOWN:
            ship.thrust(0, -0.01)
        elif k == key.LEFT:
            ship.thrust(0.02, 0)
        elif k == key.RIGHT:
            ship.thrust(-0.02, 0)
        elif k == 'w':
            ship.engine(0.05)
        elif k == 's':
            ship.engine(-0.05)
        elif k == key.ENTER:
            ship.try_dock()


if __name__ == "__main__":
    ship = Spacecraft()
    t = threading.Thread(target=input_thread, args=(ship,), daemon=True)
    t.start()

    with Live(get_layout(ship), refresh_per_second=20, screen=True) as live:
        while ship.running:
            ship.update()
            live.update(get_layout(ship))
            time.sleep(0.05)