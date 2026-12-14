import math
import os
import struct
import wave
import pygame

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

OUTLINE = (20, 12, 28, 255)
TRANSPARENT = (0, 0, 0, 0)

# единая 16-битная палитра
PAL = {
    "cherry_dark": (152, 20, 44, 255),
    "cherry_mid": (216, 40, 62, 255),
    "cherry_light": (244, 88, 96, 255),
    "cherry_shine": (255, 214, 214, 255),
    "stem_dark": (34, 92, 42, 255),
    "stem_light": (72, 152, 64, 255),
    "leaf_dark": (44, 124, 52, 255),
    "leaf_light": (104, 192, 76, 255),

    "lemon_dark": (176, 118, 20, 255),
    "lemon_mid": (236, 192, 36, 255),
    "lemon_light": (255, 232, 88, 255),
    "lemon_shine": (255, 252, 212, 255),

    "gold_deep": (132, 72, 20, 255),
    "gold_dark": (176, 108, 28, 255),
    "gold_mid": (224, 160, 40, 255),
    "gold_light": (252, 216, 76, 255),
    "gold_shine": (255, 250, 196, 255),

    "clover_deep": (22, 84, 42, 255),
    "clover_dark": (36, 126, 58, 255),
    "clover_mid": (58, 176, 80, 255),
    "clover_light": (112, 220, 112, 255),
    "clover_shine": (200, 252, 184, 255),

    "dia_deep": (24, 62, 138, 255),
    "dia_dark": (38, 106, 196, 255),
    "dia_mid": (72, 176, 238, 255),
    "dia_light": (148, 230, 255, 255),
    "dia_shine": (242, 252, 255, 255),

    "ruby_dark": (156, 20, 48, 255),
    "ruby_mid": (224, 44, 72, 255),
    "ruby_shine": (255, 196, 204, 255),
    "velvet": (128, 24, 52, 255),

    "chip_dark": (132, 22, 40, 255),
    "chip_mid": (204, 42, 62, 255),
    "chip_light": (236, 84, 96, 255),
    "white": (244, 244, 248, 255),
    "gray": (192, 196, 212, 255),
    "steel_dark": (84, 96, 118, 255),
    "steel_mid": (146, 164, 188, 255),
    "wood_dark": (96, 52, 24, 255),
    "wood_mid": (150, 86, 40, 255),
    "wood_light": (192, 122, 62, 255),
    "spark": (255, 248, 180, 255),
    "spark_cyan": (210, 248, 255, 255),
}


def new_grid(w=32, h=32):
    return [[TRANSPARENT for _ in range(w)] for _ in range(h)]


def put_px(grid, x, y, color):
    h = len(grid)
    w = len(grid[0])
    if 0 <= x < w and 0 <= y < h:
        grid[y][x] = color


def fill_ellipse(grid, cx, cy, rx, ry, color):
    h = len(grid)
    w = len(grid[0])
    for y in range(max(1, int(cy - ry - 1)), min(h - 1, int(cy + ry + 2))):
        for x in range(max(1, int(cx - rx - 1)), min(w - 1, int(cx + rx + 2))):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                grid[y][x] = color


def draw_line(grid, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        put_px(grid, x, y, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def add_outline(grid, outline_color=OUTLINE):
    h = len(grid)
    w = len(grid[0])
    out = [row[:] for row in grid]
    for y in range(h):
        for x in range(w):
            if grid[y][x][3] == 0:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h and grid[ny][nx][3] > 0:
                        out[y][x] = outline_color
                        break
    return out


def grid_to_surface(grid):
    h = len(grid)
    w = len(grid[0])
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):
        for x in range(w):
            c = grid[y][x]
            if c[3] > 0:
                surf.set_at((x, y), c)
    return surf


def make_sheet(frames):
    fw = frames[0].get_width()
    fh = frames[0].get_height()
    sheet = pygame.Surface((fw * len(frames), fh), pygame.SRCALPHA)
    for i, fr in enumerate(frames):
        sheet.blit(fr, (i * fw, 0))
    return sheet


# --- 1. Спрайты символов 32x32 (4 кадра = 128x32) ---

def draw_cherry_frame(frame_idx):
    g = new_grid(32, 32)
    sway = (0, 1, 0, -1)[frame_idx]
    bob = (0, -1, 0, 0)[frame_idx]

    # веточки
    top_x, top_y = 16, 5
    lx, ly = 10 + sway, 20 + bob
    rx, ry = 21 + sway, 22 + bob
    for t in range(13):
        f = t / 12.0
        sx = int(top_x + (lx - top_x) * (f ** 0.85) - math.sin(f * math.pi) * 2)
        sy = int(top_y + (ly - top_y) * f)
        put_px(g, sx, sy, PAL["stem_dark"])
        put_px(g, sx + 1, sy, PAL["stem_light"])

        sx2 = int(top_x + (rx - top_x) * (f ** 0.85) + math.sin(f * math.pi) * 2)
        sy2 = int(top_y + (ry - top_y) * f)
        put_px(g, sx2, sy2, PAL["stem_dark"])
        put_px(g, sx2 + 1, sy2, PAL["stem_light"])

    # листик сверху
    for dy in range(-2, 3):
        for dx in range(-4, 5):
            if (dx * dx) / 16.0 + (dy * dy) / 4.5 <= 1.0:
                col = PAL["leaf_light"] if dy < 0 else PAL["leaf_dark"]
                put_px(g, 19 + dx + sway // 2, 6 + dy, col)
    put_px(g, 16, 4, PAL["stem_dark"])
    put_px(g, 17, 4, PAL["stem_light"])

    # две вишни (правая чуть ниже, левая чуть впереди)
    for cx, cy in ((rx, ry), (lx, ly)):
        fill_ellipse(g, cx, cy, 5.2, 5.0, PAL["cherry_dark"])
        fill_ellipse(g, cx - 0.5, cy - 0.6, 4.3, 4.1, PAL["cherry_mid"])
        fill_ellipse(g, cx - 1.2, cy - 1.2, 2.7, 2.5, PAL["cherry_light"])
        # ямка у черенка
        put_px(g, cx, cy - 4, PAL["cherry_dark"])
        put_px(g, cx - 1, cy - 4, PAL["cherry_dark"])
        # блик
        glint_shift = 1 if frame_idx == 2 else 0
        put_px(g, cx - 2 + glint_shift, cy - 2, PAL["cherry_shine"])
        put_px(g, cx - 2 + glint_shift, cy - 1, PAL["cherry_shine"])
        put_px(g, cx - 1 + glint_shift, cy - 2, PAL["cherry_shine"])

    g = add_outline(g)
    return grid_to_surface(g)


def draw_lemon_frame(frame_idx):
    g = new_grid(32, 32)
    cx, cy = 16, 16
    for y in range(6, 27):
        for x in range(4, 28):
            # наклонённый лимон
            nx = (x - cx) * 0.85 + (y - cy) * 0.48
            ny = -(x - cx) * 0.48 + (y - cy) * 0.85
            r = (nx / 10.2) ** 2 + (ny / 6.6) ** 2
            # заострённые кончики по краям
            tip = max(0.0, (abs(nx) - 7.0) * 0.14)
            if r + tip * 0.3 <= 1.0:
                if ny > 2.2 or nx > 4.5:
                    col = PAL["lemon_dark"]
                elif ny < -1.8:
                    col = PAL["lemon_light"]
                else:
                    col = PAL["lemon_mid"]
                put_px(g, x, y, col)

    # зелёный листик слева сверху
    for dy in range(-2, 2):
        for dx in range(-3, 3):
            if (dx * dx) / 9.0 + (dy * dy) / 3.5 <= 1.0:
                put_px(g, 9 + dx, 10 + dy, PAL["leaf_light"] if dy < 0 else PAL["leaf_dark"])

    # переливающийся пиксельный блик по диагонали
    shine_pts = [
        [(11, 13), (12, 12), (13, 12), (11, 14)],
        [(13, 12), (14, 11), (15, 11), (13, 13)],
        [(16, 11), (17, 11), (18, 12), (16, 12)],
        [(12, 13), (13, 12), (14, 12), (12, 14)],
    ][frame_idx]
    for sx, sy in shine_pts:
        if g[sy][sx][3] > 0:
            put_px(g, sx, sy, PAL["lemon_shine"])

    # текстурные поры кожуры
    for px, py in ((19, 17), (15, 19), (21, 14), (12, 18)):
        if g[py][px][3] > 0:
            put_px(g, px, py, PAL["lemon_dark"])

    g = add_outline(g)
    return grid_to_surface(g)


def draw_bell_frame(frame_idx):
    g = new_grid(32, 32)
    tilt = (0, 1, 0, -1)[frame_idx]

    # язычок колокола снизу
    fill_ellipse(g, 16 + tilt * 2, 24, 2.6, 2.3, PAL["gold_deep"])
    put_px(g, 15 + tilt * 2, 23, PAL["gold_mid"])

    # верхнее кольцо
    fill_ellipse(g, 16, 6, 2.4, 2.1, PAL["gold_dark"])
    put_px(g, 15, 5, PAL["gold_light"])

    # корпус колокола
    for y in range(7, 24):
        t = (y - 7) / 16.0
        half_w = 4.2 + (t ** 1.35) * 6.5
        if y >= 20:
            half_w += (y - 19) * 0.7
        shift = int(round(tilt * (t * 1.2)))
        for x in range(int(16 - half_w + shift), int(16 + half_w + 1 + shift)):
            rel = (x - (16 + shift)) / max(1.0, half_w)
            if y >= 21:
                col = PAL["gold_dark"] if rel > 0.2 else PAL["gold_mid"]
            elif rel < -0.35:
                col = PAL["gold_light"]
            elif rel > 0.45:
                col = PAL["gold_dark"]
            else:
                col = PAL["gold_mid"]
            put_px(g, x, y, col)

    # световой блик слева вдоль корпуса
    shine_offset = (0, 0, 1, 0)[frame_idx]
    for y in range(10, 20):
        t = (y - 7) / 16.0
        half_w = 4.2 + (t ** 1.35) * 6.5
        shift = int(round(tilt * (t * 1.2)))
        sx = int(16 + shift - half_w * 0.45) + shine_offset
        put_px(g, sx, y, PAL["gold_shine"])
        if y in (12, 13, 14):
            put_px(g, sx + 1, y, PAL["gold_shine"])

    g = add_outline(g)
    return grid_to_surface(g)


def draw_clover_frame(frame_idx):
    g = new_grid(32, 32)
    # стебель
    for t in range(10):
        sx = 15 + int(t * 0.35)
        sy = 17 + t
        put_px(g, sx, sy, PAL["clover_deep"])
        put_px(g, sx + 1, sy, PAL["clover_mid"])

    # 4 листа (верх-лево, верх-право, низ-лево, низ-право)
    leaves = [
        (11, 11, -1, -1),
        (20, 11, 1, -1),
        (11, 19, -1, 1),
        (20, 19, 1, 1),
    ]
    for lx, ly, dx_dir, dy_dir in leaves:
        fill_ellipse(g, lx, ly, 4.4, 4.2, PAL["clover_dark"])
        fill_ellipse(g, lx - dx_dir * 0.4, ly - dy_dir * 0.4, 3.4, 3.2, PAL["clover_mid"])
        fill_ellipse(g, lx - 0.8, ly - 0.8, 1.9, 1.8, PAL["clover_light"])
        # прожилка к центру
        draw_line(g, lx, ly, 16, 15, PAL["clover_deep"])

    # центр листа
    fill_ellipse(g, 16, 15, 2.1, 2.1, PAL["clover_light"])
    put_px(g, 15, 14, PAL["clover_shine"])

    g = add_outline(g)

    # мерцающая искра на 4 кадрах
    spark_pos = [(8, 7), (23, 8), (24, 21), (8, 22)][frame_idx]
    sx, sy = spark_pos
    put_px(g, sx, sy, PAL["spark"])
    if frame_idx in (1, 3):
        put_px(g, sx - 1, sy, PAL["clover_shine"])
        put_px(g, sx + 1, sy, PAL["clover_shine"])
        put_px(g, sx, sy - 1, PAL["clover_shine"])
        put_px(g, sx, sy + 1, PAL["clover_shine"])

    return grid_to_surface(g)


def draw_diamond_frame(frame_idx):
    g = new_grid(32, 32)
    # верхняя корона алмаза (y=7..13) и нижний павильон (y=14..25)
    for y in range(7, 14):
        t = (y - 7) / 6.0
        hw = int(round(6 + t * 5))
        for x in range(16 - hw, 16 + hw + 1):
            if y <= 9:
                col = PAL["dia_light"] if x < 18 else PAL["dia_mid"]
            else:
                if x < 12:
                    col = PAL["dia_light"]
                elif x > 20:
                    col = PAL["dia_dark"]
                else:
                    col = PAL["dia_mid"]
            put_px(g, x, y, col)

    for y in range(14, 26):
        t = (y - 14) / 11.0
        hw = max(0, int(round(11 * (1.0 - t))))
        for x in range(16 - hw, 16 + hw + 1):
            if x < 13:
                col = PAL["dia_mid"]
            elif x > 18:
                col = PAL["dia_deep"]
            else:
                col = PAL["dia_dark"]
            put_px(g, x, y, col)

    # внутренние грани (линии)
    draw_line(g, 5, 13, 26, 13, PAL["dia_light"])
    draw_line(g, 11, 7, 13, 13, PAL["dia_shine"])
    draw_line(g, 20, 7, 19, 13, PAL["dia_dark"])
    draw_line(g, 13, 13, 16, 24, PAL["dia_light"])
    draw_line(g, 19, 13, 16, 24, PAL["dia_deep"])

    # бегущий блик по граням
    band = frame_idx * 4 + 8
    for y in range(8, 22):
        for x in range(6, 26):
            if g[y][x][3] > 0 and abs((x + y) - (band + 12)) <= 1:
                put_px(g, x, y, PAL["dia_shine"])

    g = add_outline(g)

    # внешняя вспышка блика
    sp = [(25, 7), (26, 10), (7, 8), (16, 4)][frame_idx]
    put_px(g, sp[0], sp[1], PAL["spark_cyan"])
    if frame_idx % 2 == 1:
        put_px(g, sp[0] - 1, sp[1], PAL["dia_shine"])
        put_px(g, sp[0] + 1, sp[1], PAL["dia_shine"])

    return grid_to_surface(g)


def draw_crown_frame(frame_idx):
    g = new_grid(32, 32)
    # бархатная подкладка внутри короны
    for y in range(12, 20):
        for x in range(8, 24):
            put_px(g, x, y, PAL["velvet"])

    # 3 зубца короны
    peaks = [(8, 9), (16, 7), (24, 9)]
    for y in range(9, 23):
        for x in range(5, 27):
            in_crown = False
            if y >= 16:
                in_crown = (5 <= x <= 26)
            else:
                for px, py in peaks:
                    if y >= py:
                        spread = (y - py) * 0.65 + 1.2
                        if abs(x - px) <= spread:
                            in_crown = True
                            break
            if in_crown:
                if y >= 21:
                    col = PAL["gold_dark"]
                elif y >= 18:
                    col = PAL["gold_mid"]
                elif x < 12:
                    col = PAL["gold_light"]
                elif x > 20:
                    col = PAL["gold_dark"]
                else:
                    col = PAL["gold_mid"]
                put_px(g, x, y, col)

    # шарики на кончиках зубцов
    for px, py in peaks:
        fill_ellipse(g, px, py - 1, 1.8, 1.8, PAL["gold_light"])
        put_px(g, px - 1, py - 2, PAL["gold_shine"])

    # нижний обод с рубинами
    draw_line(g, 6, 18, 25, 18, PAL["gold_light"])
    for rx in (10, 16, 22):
        fill_ellipse(g, rx, 20, 1.7, 1.5, PAL["ruby_dark"])
        put_px(g, rx, 20, PAL["ruby_mid"])
        put_px(g, rx - 1, 19, PAL["ruby_shine"])

    # перелив света по зубцам
    shine_x = (8, 16, 23, 12)[frame_idx]
    for dy in range(10, 18):
        if g[dy][shine_x][3] > 0:
            put_px(g, shine_x, dy, PAL["gold_shine"])

    g = add_outline(g)

    # сияние над короной
    sparkles = [(16, 3), (6, 6), (26, 6), (16, 4)]
    sx, sy = sparkles[frame_idx]
    put_px(g, sx, sy, PAL["spark"])
    if frame_idx in (0, 2):
        put_px(g, sx - 1, sy, PAL["gold_shine"])
        put_px(g, sx + 1, sy, PAL["gold_shine"])
        put_px(g, sx, sy - 1, PAL["gold_shine"])
        put_px(g, sx, sy + 1, PAL["gold_shine"])

    return grid_to_surface(g)


# --- 2. Вспомогательные пиксельные спрайты ---

def make_coin_sheet():
    # 96x16 px — 6 кадров вращающейся монеты 16x16 px
    widths = [5.4, 4.0, 2.1, 1.0, 2.1, 4.0]
    frames = []
    for idx, rx in enumerate(widths):
        g = new_grid(16, 16)
        cx, cy = 8, 8
        for y in range(2, 14):
            for x in range(2, 14):
                dx = (x - cx) / rx
                dy = (y - cy) / 5.4
                if dx * dx + dy * dy <= 1.0:
                    if rx <= 1.5:
                        col = PAL["gold_mid"] if y % 2 == 0 else PAL["gold_light"]
                    else:
                        if dx > 0.35 or dy > 0.45:
                            col = PAL["gold_dark"]
                        elif dx < -0.35 and dy < -0.1:
                            col = PAL["gold_shine"]
                        else:
                            col = PAL["gold_light"] if dy < 0 else PAL["gold_mid"]
                    put_px(g, x, y, col)
        # вертикальная прорезь в центре на широких кадрах
        if rx >= 2.1:
            for y in range(5, 11):
                put_px(g, cx, y, PAL["gold_dark"])
                if rx >= 4.0 and idx in (0, 1):
                    put_px(g, cx - 1, y, PAL["gold_shine"])
        g = add_outline(g)
        frames.append(grid_to_surface(g))
    return make_sheet(frames)


def make_chip_sprite():
    # 32x32 px — покерная фишка с белыми насечками
    g = new_grid(32, 32)
    cx, cy = 16, 16
    for y in range(2, 30):
        for x in range(2, 30):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist <= 13.0:
                if dist >= 9.2:
                    # внешний обод с 8 белыми секторами-насечками
                    angle = math.atan2(dy, dx)
                    sector = int(((angle + math.pi) / (2 * math.pi)) * 16) % 2
                    if sector == 0:
                        col = PAL["white"] if dy < 6 else PAL["gray"]
                    else:
                        col = PAL["chip_light"] if dy < -2 else (PAL["chip_dark"] if dy > 5 else PAL["chip_mid"])
                elif dist >= 7.6:
                    # белое внутреннее кольцо
                    col = PAL["white"] if dy < 4 else PAL["gray"]
                elif dist >= 3.2:
                    col = PAL["chip_mid"] if dy < 4 else PAL["chip_dark"]
                else:
                    # сердцевина
                    col = PAL["white"] if dist < 2.2 else PAL["chip_light"]
                put_px(g, x, y, col)

    g = add_outline(g)
    return grid_to_surface(g)


def make_pickaxe_sprite():
    # 32x32 px — пиксельная кирка с деревянной рукоятью и алмазным/стальным наконечником
    g = new_grid(32, 32)

    # деревянная рукоять по диагонали от (6, 25) к (23, 8)
    for t in range(18):
        hx = 6 + t
        hy = 25 - t
        put_px(g, hx, hy, PAL["wood_mid"])
        put_px(g, hx + 1, hy, PAL["wood_dark"])
        put_px(g, hx, hy - 1, PAL["wood_light"])
    # обмотка на конце рукояти
    for px, py in ((6, 25), (7, 25), (7, 24)):
        put_px(g, px, py, PAL["gold_dark"])

    # стальная/алмазная дуга обуха и заострённые наконечники
    arc_pts = [
        (11, 6), (12, 6), (13, 6), (14, 6), (15, 7), (16, 7),
        (17, 7), (18, 8), (19, 8), (20, 9), (21, 10), (22, 11),
        (23, 12), (24, 13), (24, 14), (25, 15), (25, 16), (25, 17), (26, 18), (26, 19),
    ]
    for idx, (ax, ay) in enumerate(arc_pts):
        # алмазные концы по краям дуги, сталь ближе к центру
        is_tip = (idx <= 5) or (idx >= len(arc_pts) - 6)
        if is_tip:
            put_px(g, ax, ay, PAL["dia_light"])
            put_px(g, ax + 1, ay, PAL["dia_mid"])
            put_px(g, ax, ay + 1, PAL["dia_dark"])
            put_px(g, ax + 1, ay + 1, PAL["dia_deep"])
        else:
            put_px(g, ax, ay, PAL["steel_mid"])
            put_px(g, ax + 1, ay, PAL["steel_mid"])
            put_px(g, ax, ay + 1, PAL["steel_dark"])
            put_px(g, ax + 1, ay + 1, PAL["steel_dark"])

    # острые кончики и блик
    put_px(g, 10, 7, PAL["dia_shine"])
    put_px(g, 25, 20, PAL["dia_shine"])
    put_px(g, 12, 6, PAL["dia_shine"])
    put_px(g, 24, 17, PAL["dia_shine"])

    # центральная муфта крепления на рукояти
    for dx in range(-1, 3):
        for dy in range(-1, 3):
            if abs(dx) + abs(dy) <= 2:
                put_px(g, 21 + dx, 10 + dy, PAL["steel_mid"] if dy <= 0 else PAL["steel_dark"])
    put_px(g, 21, 9, PAL["white"])

    g = add_outline(g)
    return grid_to_surface(g)


# --- 3. 8-битные звуки (wave, struct, math) ---

def save_wav(path, samples, sample_rate=22050):
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for s in samples:
            clamped = max(-1.0, min(1.0, s))
            frames += struct.pack("<h", int(clamped * 32767))
        wf.writeframes(bytes(frames))


def square_wave(phase, duty=0.5):
    frac = phase - math.floor(phase)
    return 1.0 if frac < duty else -1.0


def triangle_wave(phase):
    frac = phase - math.floor(phase)
    return 4.0 * abs(frac - 0.5) - 1.0


def make_lever_wav(path):
    sr = 22050
    dur = 0.24
    n = int(sr * dur)
    samples = []
    phase = 0.0
    for i in range(n):
        t = i / sr
        # первая фаза: звонкий щелчок, вторая: механический спуск вниз, конец: фиксатор
        if t < 0.035:
            freq = 680.0 - t * 6000.0
            env = 0.45 * (1.0 - t / 0.035)
            val = square_wave(phase, 0.25) * env
        elif t < 0.19:
            u = (t - 0.035) / 0.155
            freq = 320.0 - 200.0 * u
            # легкий треск зубьев шестерни
            ratchet = 1.0 if int(u * 12) % 2 == 0 else 0.55
            env = 0.35 * (1.0 - 0.4 * u) * ratchet
            val = square_wave(phase, 0.5) * env
        else:
            u = (t - 0.19) / 0.05
            freq = 140.0 - 60.0 * u
            env = 0.50 * (1.0 - u)
            val = triangle_wave(phase) * env
        phase += freq / sr
        samples.append(val)
    save_wav(path, samples, sr)


def make_tick_wav(path):
    sr = 22050
    dur = 0.042
    n = int(sr * dur)
    samples = []
    phase = 0.0
    for i in range(n):
        t = i / sr
        u = t / dur
        freq = 780.0 - 480.0 * u
        env = 0.34 * ((1.0 - u) ** 2.2)
        val = square_wave(phase, 0.35) * env
        phase += freq / sr
        samples.append(val)
    save_wav(path, samples, sr)


def make_win_wav(path):
    sr = 22050
    notes = [
        (523.25, 0.075),  # C5
        (659.25, 0.075),  # E5
        (783.99, 0.075),  # G5
        (1046.50, 0.095), # C6
        (783.99, 0.075),  # G5
        (1046.50, 0.18),  # C6
    ]
    samples = []
    for idx, (freq, ndur) in enumerate(notes):
        count = int(sr * ndur)
        phase = 0.0
        for i in range(count):
            u = i / count
            vib = 1.0 + (0.012 * math.sin(2 * math.pi * 14.0 * (i / sr)) if idx == len(notes) - 1 else 0.0)
            env = 0.36 * (1.0 - 0.65 * (u ** 1.6))
            if u < 0.06:
                env *= u / 0.06
            val = square_wave(phase, 0.25 if idx < 5 else 0.5) * env
            phase += (freq * vib) / sr
            samples.append(val)
    save_wav(path, samples, sr)


def make_click_wav(path):
    sr = 22050
    dur = 0.085
    n = int(sr * dur)
    samples = []
    phase = 0.0
    for i in range(n):
        t = i / sr
        u = t / dur
        freq = 920.0 if t < 0.032 else 1380.0
        env = 0.32 * (1.0 - u) ** 1.4
        val = square_wave(phase, 0.4) * env
        phase += freq / sr
        samples.append(val)
    save_wav(path, samples, sr)


def _note_env(u, attack=0.04, decay=1.4):
    if u < attack:
        return u / max(0.001, attack)
    return max(0.0, (1.0 - (u - attack) / max(0.001, 1.0 - attack)) ** decay)


def make_bgm_0_wav(path):
    # КЛАССИКА: лёгкий джазовый шагающий бас и аккорды старого Вегаса (6.4 сек)
    sr = 22050
    step_dur = 0.40  # 150 BPM четверть
    walk = [
        130.81, 164.81, 196.00, 220.00,  # C3 E3 G3 A3
        174.61, 220.00, 261.63, 293.66,  # F3 A3 C4 D4
        196.00, 246.94, 293.66, 349.23,  # G3 B3 D4 F4
        130.81, 196.00, 164.81, 196.00,  # C3 G3 E3 G3
    ]
    chords = [
        (261.63, 329.63, 392.00), (261.63, 329.63, 392.00),
        (349.23, 440.00, 523.25), (349.23, 440.00, 523.25),
        (392.00, 493.88, 587.33), (392.00, 493.88, 587.33),
        (261.63, 329.63, 392.00), (392.00, 493.88, 587.33),
    ]
    n_step = int(sr * step_dur)
    samples = []
    bp = 0.0
    cp = [0.0, 0.0, 0.0]
    for idx, bf in enumerate(walk):
        cf_set = chords[idx // 2]
        for i in range(n_step):
            u = i / n_step
            b_env = _note_env(u, 0.05, 1.2)
            bass = triangle_wave(bp) * 0.16 * b_env
            bp += bf / sr

            # мягкий свинговый аккорд на слабой доле (idx % 2 == 1)
            chord_val = 0.0
            if idx % 2 == 1 and u < 0.7:
                c_env = _note_env(u / 0.7, 0.06, 1.8)
                for k in range(3):
                    chord_val += square_wave(cp[k], 0.25) * 0.032 * c_env
                    cp[k] += cf_set[k] / sr
            else:
                for k in range(3):
                    cp[k] += cf_set[k] / sr
            samples.append(bass + chord_val)
    save_wav(path, samples, sr)


def make_bgm_1_wav(path):
    # ЗОЛОТОЙ ЗАЛ: торжественный королевский вальс (3/4, 6.0 сек)
    sr = 22050
    step_dur = 0.25  # 1/8 ноты: 6 шагов на такт (1.5с), 4 такта = 6.0с
    bass_seq = [
        196.00, 392.00, 493.88, 392.00, 493.88, 587.33,  # G3 -> G4 B4
        261.63, 392.00, 523.25, 392.00, 523.25, 659.25,  # C4 -> G4 C5 E5
        293.66, 440.00, 587.33, 440.00, 587.33, 739.99,  # D4 -> A4 D5 F#5
        196.00, 392.00, 493.88, 587.33, 493.88, 392.00,  # G3 арпеджио вниз
    ]
    mel_seq = [
        783.99, 0.0, 987.77, 1174.66, 0.0, 987.77,
        1046.50, 0.0, 1318.51, 1046.50, 0.0, 783.99,
        880.00, 0.0, 1174.66, 1046.50, 0.0, 880.00,
        783.99, 987.77, 1174.66, 987.77, 783.99, 0.0,
    ]
    n_step = int(sr * step_dur)
    samples = []
    ap = 0.0
    mp = 0.0
    for idx in range(len(bass_seq)):
        af = bass_seq[idx]
        mf = mel_seq[idx]
        for i in range(n_step):
            u = i / n_step
            a_env = _note_env(u, 0.04, 1.3)
            arp = triangle_wave(ap) * (0.14 if idx % 6 == 0 else 0.09) * a_env
            ap += af / sr

            mel = 0.0
            if mf > 0.0:
                m_env = _note_env(u, 0.05, 1.5)
                mel = triangle_wave(mp) * 0.09 * m_env
                mp += mf / sr
            samples.append(arp + mel)
    save_wav(path, samples, sr)


def make_bgm_2_wav(path):
    # НЕОН 80-Х: синтвейв октавный бас + арпеджио (6.4 сек)
    sr = 22050
    step_dur = 0.20  # 150 BPM восьмая, 32 шага = 6.4с
    roots = [110.00, 87.31, 130.81, 98.00]  # A2, F2, C3, G2
    lead = [
        440.00, 523.25, 659.25, 523.25, 440.00, 659.25, 880.00, 659.25,
        349.23, 440.00, 523.25, 440.00, 349.23, 523.25, 698.46, 523.25,
        523.25, 659.25, 783.99, 659.25, 523.25, 783.99, 1046.50, 783.99,
        392.00, 493.88, 587.33, 493.88, 392.00, 587.33, 783.99, 587.33,
    ]
    n_step = int(sr * step_dur)
    samples = []
    bp = 0.0
    lp = 0.0
    for idx in range(32):
        root = roots[idx // 8]
        bf = root if idx % 2 == 0 else root * 2.0
        lf = lead[idx]
        for i in range(n_step):
            u = i / n_step
            b_env = _note_env(u, 0.03, 1.5)
            l_env = _note_env(u, 0.04, 1.8)
            bass = square_wave(bp, 0.30) * 0.10 * b_env
            arpe = square_wave(lp, 0.18) * 0.055 * l_env
            bp += bf / sr
            lp += lf / sr
            samples.append(bass + arpe)
    save_wav(path, samples, sr)


def make_bgm_3_wav(path):
    # ИЗУМРУД ЛЮКС: спокойная VIP-мелодия с мягким басом и кристальными переливами (6.4 сек)
    sr = 22050
    step_dur = 0.40  # 16 шагов = 6.4с
    bass_notes = [
        146.83, 146.83, 220.00, 146.83,  # Dm
        196.00, 196.00, 293.66, 196.00,  # G
        130.81, 130.81, 196.00, 130.81,  # Cmaj
        110.00, 110.00, 164.81, 110.00,  # Am/Asus
    ]
    chimes = [
        1046.50, 1318.51, 1567.98, 1318.51,
        1174.66, 1479.98, 1760.00, 1479.98,
        1046.50, 1318.51, 1975.53, 1567.98,
        987.77, 1318.51, 1661.22, 1318.51,
    ]
    n_step = int(sr * step_dur)
    samples = []
    bp = 0.0
    cp = 0.0
    for idx in range(16):
        bf = bass_notes[idx]
        cf = chimes[idx]
        for i in range(n_step):
            u = i / n_step
            b_env = _note_env(u, 0.08, 1.0)
            c_env = _note_env(u, 0.05, 2.2)
            # мягкий синусно-треугольный бас и кристальный колокольчик
            bass = (math.sin(2 * math.pi * bp) * 0.7 + triangle_wave(bp) * 0.3) * 0.14 * b_env
            chime = math.sin(2 * math.pi * cp) * 0.075 * c_env
            bp += bf / sr
            cp += cf / sr
            samples.append(bass + chime)
    save_wav(path, samples, sr)


def main():
    pygame.init()
    os.makedirs(ASSETS_DIR, exist_ok=True)

    generators = {
        "cherry.png": draw_cherry_frame,
        "lemon.png": draw_lemon_frame,
        "bell.png": draw_bell_frame,
        "clover.png": draw_clover_frame,
        "diamond.png": draw_diamond_frame,
        "crown.png": draw_crown_frame,
    }

    for filename, fn in generators.items():
        frames = [fn(i) for i in range(4)]
        sheet = make_sheet(frames)
        pygame.image.save(sheet, os.path.join(ASSETS_DIR, filename))

    pygame.image.save(make_coin_sheet(), os.path.join(ASSETS_DIR, "coin.png"))
    pygame.image.save(make_chip_sprite(), os.path.join(ASSETS_DIR, "chip.png"))
    pygame.image.save(make_pickaxe_sprite(), os.path.join(ASSETS_DIR, "pickaxe.png"))

    make_lever_wav(os.path.join(ASSETS_DIR, "lever.wav"))
    make_tick_wav(os.path.join(ASSETS_DIR, "tick.wav"))
    make_win_wav(os.path.join(ASSETS_DIR, "win.wav"))
    make_click_wav(os.path.join(ASSETS_DIR, "click.wav"))

    make_bgm_0_wav(os.path.join(ASSETS_DIR, "bgm_0.wav"))
    make_bgm_1_wav(os.path.join(ASSETS_DIR, "bgm_1.wav"))
    make_bgm_2_wav(os.path.join(ASSETS_DIR, "bgm_2.wav"))
    make_bgm_3_wav(os.path.join(ASSETS_DIR, "bgm_3.wav"))

    print("Ассеты успешно сгенерированы в:", ASSETS_DIR)


if __name__ == "__main__":
    main()
