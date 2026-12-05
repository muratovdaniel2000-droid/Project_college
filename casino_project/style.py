import math
import os
import random
import pygame

VIRTUAL_W = 340
VIRTUAL_H = 240
WINDOW_W = 1020
WINDOW_H = 720

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# параметры барабанов и рычага
REEL_X = [74, 128, 182]
REEL_Y = 59
REEL_W = 44
REEL_H = 94
CELL_H = 36
PAYLINE_Y = REEL_Y + REEL_H // 2  # 106

LEVER_PIVOT = (250, 114)
LEVER_KNOB_X = 274
LEVER_TOP_Y = 62
LEVER_BOT_Y = 148
LEVER_HITBOX = pygame.Rect(246, 46, 48, 120)

# кнопки экранов
MENU_BTNS = {
    "play": pygame.Rect(98, 90, 144, 22),
    "clicker": pygame.Rect(98, 118, 144, 22),
    "settings": pygame.Rect(98, 146, 144, 22),
    "exit": pygame.Rect(98, 174, 144, 22),
    "summary_ok": pygame.Rect(114, 166, 112, 20),
}

GAME_BTNS = {
    "menu": pygame.Rect(8, 5, 48, 15),
    "mode_prev": pygame.Rect(62, 5, 16, 15),
    "mode_next": pygame.Rect(250, 5, 16, 15),
    "help": pygame.Rect(272, 5, 60, 15),
    "bet_minus": pygame.Rect(204, 210, 32, 18),
    "bet_plus": pygame.Rect(240, 210, 32, 18),
    "bet_max": pygame.Rect(276, 210, 50, 18),
}

MACHINE_NAMES = [
    "СЛОТЫ 3X3",
    "КАРУСЕЛЬ 12",
    "НЕОН-МАТРИЦА",
    "VIP-КОЛЕСО",
]

CLICKER_BTNS = {
    "menu": pygame.Rect(8, 5, 50, 15),
    "diamond": pygame.Rect(58, 64, 96, 96),
    "buy_auto": pygame.Rect(198, 56, 130, 36),
    "up_power": pygame.Rect(198, 98, 130, 38),
    "up_speed": pygame.Rect(198, 142, 130, 38),
}

SETTINGS_BTNS = {
    "menu": pygame.Rect(8, 5, 50, 15),
    "sound": pygame.Rect(14, 198, 150, 22),
    "cards": [
        pygame.Rect(14, 34, 150, 72),
        pygame.Rect(176, 34, 150, 72),
        pygame.Rect(14, 114, 150, 72),
        pygame.Rect(176, 114, 150, 72),
    ],
}

HELP_BTNS = {
    "back": pygame.Rect(8, 5, 56, 15),
}

# 4 стилистики автомата для магазина
THEMES = [
    {
        "id": 0,
        "name": "КЛАССИКА",
        "price": 0,
        "tagline": "Джаз + Классика",
        "machine_name": "Слоты 3x3",
        "cloth_a": (20, 68, 42),
        "cloth_b": (24, 82, 50),
        "wood_dark": (62, 26, 16),
        "wood_mid": (96, 44, 24),
        "wood_light": (126, 62, 34),
        "trim_dark": (148, 96, 24),
        "trim_mid": (218, 158, 44),
        "trim_light": (252, 224, 112),
        "marquee": (152, 26, 40),
        "bulb_a": (255, 228, 100),
        "bulb_b": (255, 92, 92),
        "btn_bg": (54, 72, 58),
        "btn_accent": (176, 48, 56),
    },
    {
        "id": 1,
        "name": "ЗОЛОТОЙ ЗАЛ",
        "price": 30000,
        "tagline": "Колонны + Вальс",
        "machine_name": "Карусель",
        "cloth_a": (72, 18, 32),
        "cloth_b": (88, 24, 42),
        "wood_dark": (38, 22, 12),
        "wood_mid": (74, 46, 20),
        "wood_light": (112, 72, 30),
        "trim_dark": (164, 112, 20),
        "trim_mid": (236, 184, 52),
        "trim_light": (255, 242, 148),
        "marquee": (184, 68, 20),
        "bulb_a": (255, 244, 140),
        "bulb_b": (255, 168, 56),
        "btn_bg": (84, 48, 34),
        "btn_accent": (196, 124, 28),
    },
    {
        "id": 2,
        "name": "НЕОН 80-Х",
        "price": 50000,
        "tagline": "Неон + Синтвейв",
        "machine_name": "Неон-матрица",
        "cloth_a": (18, 18, 54),
        "cloth_b": (26, 26, 74),
        "wood_dark": (24, 18, 44),
        "wood_mid": (44, 34, 82),
        "wood_light": (66, 52, 116),
        "trim_dark": (32, 136, 172),
        "trim_mid": (64, 218, 244),
        "trim_light": (196, 250, 255),
        "marquee": (132, 28, 148),
        "bulb_a": (72, 244, 255),
        "bulb_b": (255, 76, 196),
        "btn_bg": (42, 38, 86),
        "btn_accent": (192, 46, 148),
    },
    {
        "id": 3,
        "name": "ИЗУМРУД ЛЮКС",
        "price": 100000,
        "tagline": "Платина + VIP-трек",
        "machine_name": "VIP-колесо",
        "cloth_a": (12, 46, 48),
        "cloth_b": (18, 64, 66),
        "wood_dark": (28, 34, 46),
        "wood_mid": (68, 78, 98),
        "wood_light": (128, 144, 168),
        "trim_dark": (36, 144, 108),
        "trim_mid": (192, 214, 228),
        "trim_light": (244, 252, 255),
        "marquee": (78, 38, 136),
        "bulb_a": (116, 255, 196),
        "bulb_b": (224, 244, 255),
        "btn_bg": (34, 54, 62),
        "btn_accent": (46, 152, 116),
    },
]

SYMBOL_FILES = [
    "cherry.png",
    "lemon.png",
    "bell.png",
    "clover.png",
    "diamond.png",
    "crown.png",
]

SYMBOL_NAMES_RU = [
    "Вишни",
    "Лимон",
    "Колокол",
    "Клевер",
    "Алмаз",
    "Корона",
]

OUTLINE_COL = (18, 12, 24)
WHITE = (244, 244, 248)
CREAM = (255, 242, 200)
GRAY = (168, 174, 188)
GREEN_TEXT = (104, 236, 124)
RED_TEXT = (248, 92, 96)
GOLD_TEXT = (255, 218, 84)
CYAN_TEXT = (116, 232, 255)


def fmt_money(amount):
    sign = "-" if amount < 0 else ""
    s = f"{abs(int(amount)):,}"
    return f"{sign}${s}"


# --- Встроенный 16-битный пиксельный шрифт 8x8 с полной кириллицей ---
PIXEL_GLYPHS_8X8 = {
    " ": (".....", ".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#..", "....."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#..", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#..", "....."),
    ",": (".....", ".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."),
    ":": (".....", ".....", "..#..", ".....", ".....", "..#..", ".....", "....."),
    ";": (".....", ".....", "..#..", ".....", ".....", "..#..", "..#..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", ".....", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#....", "....."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#.", "....."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#...", "....."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###.", "....."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###.", "....."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#.", "....."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#...", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#..", "....."),
    "%": ("##..#", "##.#.", "..#..", ".#...", "#.##.", "#..##", ".....", "....."),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###.", "....."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###.", "....."),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####", "....."),
    "3": (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###.", "....."),
    "4": ("...##", "..#.#", ".#..#", "#...#", "#####", "....#", "....#", "....."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###.", "....."),
    "6": (".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###.", "....."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#...", "....."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###.", "....."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###.", "....."),
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", "....."),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####.", "....."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###.", "....."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####.", "....."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####", "....."),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#....", "....."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###.", "....."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", "....."),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###.", "....."),
    "J": ("..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##..", "....."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#", "....."),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####", "....."),
    "M": ("#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#", "....."),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#", "....."),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#....", "....."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#", "....."),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#", "....."),
    "S": (".###.", "#...#", "#....", ".###.", "....#", "#...#", ".###.", "....."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "....."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."),
    "V": ("#...#", "#...#", "#...#", "#...#", ".#.#.", ".#.#.", "..#..", "....."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#", "....."),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#", "....."),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", "....."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####", "....."),
    "А": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", "....."),
    "Б": ("#####", "#....", "#....", "####.", "#...#", "#...#", "####.", "....."),
    "В": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####.", "....."),
    "Г": ("#####", "#....", "#....", "#....", "#....", "#....", "#....", "....."),
    "Д": ("..##.", ".#..#", ".#..#", ".#..#", ".#..#", "#####", "#...#", "....."),
    "Е": ("#####", "#....", "#....", "####.", "#....", "#....", "#####", "....."),
    "Ё": (".#.#.", "#####", "#....", "####.", "#....", "#....", "#####", "....."),
    "Ж": ("#.#.#", "#.#.#", ".###.", "..#..", ".###.", "#.#.#", "#.#.#", "....."),
    "З": (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###.", "....."),
    "И": ("#...#", "#..##", "#.#.#", "##..#", "#...#", "#...#", "#...#", "....."),
    "Й": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", "#...#", "....."),
    "К": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#", "....."),
    "Л": ("..###", ".#..#", ".#..#", ".#..#", ".#..#", "#...#", "#...#", "....."),
    "М": ("#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#", "....."),
    "Н": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", "....."),
    "О": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."),
    "П": ("#####", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", "....."),
    "Р": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#....", "....."),
    "С": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###.", "....."),
    "Т": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "....."),
    "У": ("#...#", "#...#", ".#.#.", "..#..", "..#..", ".#...", "#....", "....."),
    "Ф": ("..#..", ".###.", "#.#.#", "#.#.#", ".###.", "..#..", "..#..", "....."),
    "Х": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#", "....."),
    "Ц": ("#..#.", "#..#.", "#..#.", "#..#.", "#..#.", "#####", "....#", "....."),
    "Ч": ("#...#", "#...#", "#...#", ".####", "....#", "....#", "....#", "....."),
    "Ш": ("#.#.#", "#.#.#", "#.#.#", "#.#.#", "#.#.#", "#.#.#", "#####", "....."),
    "Щ": ("#.#.#", "#.#.#", "#.#.#", "#.#.#", "#.#.#", "#####", "....#", "....."),
    "Ъ": ("##...", ".#...", ".#...", ".###.", ".#..#", ".#..#", ".###.", "....."),
    "Ы": ("#...#", "#...#", "#...#", "###.#", "#..##", "#..##", "###.#", "....."),
    "Ь": ("#....", "#....", "#....", "####.", "#...#", "#...#", "####.", "....."),
    "Э": (".###.", "#...#", "....#", "..###", "....#", "#...#", ".###.", "....."),
    "Ю": ("#.##.", "##..#", "#...#", "###.#", "#...#", "##..#", "#.##.", "....."),
    "Я": (".####", "#...#", "#...#", ".####", "..#..", ".#.#.", "#...#", "....."),
}


class PixelFont:
    def __init__(self, scale_x=1, scale_y=1, spacing=1, bold=False):
        self.sx = scale_x
        self.sy = scale_y
        self.spacing = spacing
        self.bold = bold
        self.glyph_w = 5 * scale_x + (1 if bold else 0)
        self.glyph_h = 7 * scale_y
        self.cache = {}

    def size(self, text):
        if not text:
            return (0, self.glyph_h)
        w = len(text) * (self.glyph_w + self.spacing) - self.spacing
        return (max(0, w), self.glyph_h)

    def render(self, text, color, shadow=True):
        key = (text, color, shadow)
        cached = self.cache.get(key)
        if cached is not None:
            return cached

        w, h = self.size(text)
        pad = 2 if shadow else 0
        surf = pygame.Surface((max(1, w + pad), max(1, h + pad)), pygame.SRCALPHA)
        up = text.upper()
        step = self.glyph_w + self.spacing

        for idx, ch in enumerate(up):
            glyph = PIXEL_GLYPHS_8X8.get(ch, PIXEL_GLYPHS_8X8["?"])
            gx = idx * step
            for row_i in range(7):
                row = glyph[row_i]
                py = row_i * self.sy
                for col_i in range(5):
                    if row[col_i] == "#":
                        px = gx + col_i * self.sx
                        pw = self.sx + (1 if self.bold else 0)
                        if shadow:
                            pygame.draw.rect(surf, OUTLINE_COL, (px + 1, py + 1, pw, self.sy))
                        pygame.draw.rect(surf, color, (px, py, pw, self.sy))

        if len(self.cache) > 512:
            self.cache.clear()
        self.cache[key] = surf
        return surf


class CoinParticle:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-110.0, 110.0)
        self.vy = random.uniform(-175.0, -90.0)
        self.frame = random.uniform(0.0, 6.0)
        self.spin_speed = random.uniform(12.0, 20.0)

    def update(self, dt):
        self.vy += 320.0 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.frame = (self.frame + self.spin_speed * dt) % 6.0
        return self.y < VIRTUAL_H + 24


class SparkParticle:
    def __init__(self, x, y, color):
        ang = random.uniform(0.0, math.tau)
        spd = random.uniform(35.0, 95.0)
        self.x = float(x)
        self.y = float(y)
        self.vx = math.cos(ang) * spd
        self.vy = math.sin(ang) * spd - 15.0
        self.life = random.uniform(0.28, 0.55)
        self.max_life = self.life
        self.color = color
        self.size = random.choice((1, 2, 2))

    def update(self, dt):
        self.vy += 120.0 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        return self.life > 0.0


class FloatText:
    def __init__(self, x, y, text, color=GOLD_TEXT):
        self.x = float(x)
        self.y = float(y)
        self.text = text
        self.color = color
        self.life = 0.85

    def update(self, dt):
        self.y -= 28.0 * dt
        self.life -= dt
        return self.life > 0.0


SCALE = WINDOW_W // VIRTUAL_W  # 3x масштаб окна


class StyleEngine:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption("Однорукий бандит | Школьный проект")
        self.canvas = pygame.Surface((VIRTUAL_W, VIRTUAL_H))

        # 16-битные растровые пиксельные шрифты прямо на холсте 340x240
        self.font_xs = PixelFont(scale_x=1, scale_y=1, spacing=1, bold=False)
        self.font_sm = PixelFont(scale_x=1, scale_y=1, spacing=1, bold=False)
        self.font_md = PixelFont(scale_x=1, scale_y=1, spacing=1, bold=False)
        self.font_lg = PixelFont(scale_x=2, scale_y=2, spacing=1, bold=False)
        self.font_xl = PixelFont(scale_x=2, scale_y=2, spacing=1, bold=False)

        self.symbol_frames = []
        self.symbol_icons_16 = []
        self.coin_frames = []
        self.chip_img = None
        self.pickaxe_img = None
        self.sounds = {}
        self.bgms = []
        self.music_channel = None
        self.current_bgm = None
        self.music_playing = False
        self.bg_cache = {}
        self.last_theme_id = 0

        self.coins = []
        self.sparks = []
        self.floats = []
        self.ambient = [
            [random.uniform(8, VIRTUAL_W - 8), random.uniform(8, VIRTUAL_H - 8), random.uniform(10.0, 22.0), i % 2]
            for i in range(20)
        ]
        self.reel_shade = self._make_reel_shade()

        self._load_assets()

    def _load_assets(self):
        for fname in SYMBOL_FILES:
            path = os.path.join(ASSETS_DIR, fname)
            sheet = pygame.image.load(path).convert_alpha()
            frames = []
            for i in range(4):
                fr = pygame.Surface((32, 32), pygame.SRCALPHA)
                fr.blit(sheet, (0, 0), (i * 32, 0, 32, 32))
                frames.append(fr)
            self.symbol_frames.append(frames)
            icon16 = pygame.transform.scale(frames[0], (16, 16))
            self.symbol_icons_16.append(icon16)

        coin_sheet = pygame.image.load(os.path.join(ASSETS_DIR, "coin.png")).convert_alpha()
        for i in range(6):
            fr = pygame.Surface((16, 16), pygame.SRCALPHA)
            fr.blit(coin_sheet, (0, 0), (i * 16, 0, 16, 16))
            self.coin_frames.append(fr)

        self.chip_img = pygame.image.load(os.path.join(ASSETS_DIR, "chip.png")).convert_alpha()
        pick_raw = pygame.image.load(os.path.join(ASSETS_DIR, "pickaxe.png")).convert_alpha()
        pick_flipped = pygame.transform.flip(pick_raw, True, False)
        self.pickaxe_img = pygame.transform.scale(pick_flipped, (48, 48))

        sound_names = ("lever", "tick", "win", "click")
        for sname in sound_names:
            spath = os.path.join(ASSETS_DIR, f"{sname}.wav")
            try:
                if pygame.mixer.get_init():
                    self.sounds[sname] = pygame.mixer.Sound(spath)
            except pygame.error:
                pass

        if pygame.mixer.get_init():
            try:
                pygame.mixer.set_num_channels(8)
                self.music_channel = pygame.mixer.Channel(7)
            except pygame.error:
                self.music_channel = None
            for idx in range(4):
                bpath = os.path.join(ASSETS_DIR, f"bgm_{idx}.wav")
                try:
                    self.bgms.append(pygame.mixer.Sound(bpath))
                except pygame.error:
                    self.bgms.append(None)

    def update_music(self, theme_id, sound_on):
        if self.music_channel is None:
            return
        if not sound_on:
            if self.music_playing:
                self.music_channel.stop()
                self.music_playing = False
                self.current_bgm = None
            return
        if (not self.music_playing) or (self.current_bgm != theme_id):
            if 0 <= theme_id < len(self.bgms) and self.bgms[theme_id] is not None:
                self.music_channel.set_volume(0.22)
                self.music_channel.play(self.bgms[theme_id], loops=-1)
                self.current_bgm = theme_id
                self.music_playing = True

    def _make_reel_shade(self):
        shade = pygame.Surface((REEL_W, REEL_H), pygame.SRCALPHA)
        for y in range(14):
            alpha = int(130 * ((1.0 - y / 14.0) ** 1.6))
            pygame.draw.line(shade, (10, 6, 14, alpha), (0, y), (REEL_W - 1, y))
            pygame.draw.line(
                shade,
                (10, 6, 14, alpha),
                (0, REEL_H - 1 - y),
                (REEL_W - 1, REEL_H - 1 - y),
            )
        return shade

    def _get_bg(self, theme_id):
        if theme_id in self.bg_cache:
            return self.bg_cache[theme_id]

        t = THEMES[theme_id]
        bg = pygame.Surface((VIRTUAL_W, VIRTUAL_H))
        ca = t["cloth_a"]
        cb = t["cloth_b"]

        # базовое сукно с уникальным орнаментом каждого зала и виньеткой
        for y in range(VIRTUAL_H):
            dy = abs(y - VIRTUAL_H * 0.5) / (VIRTUAL_H * 0.5)
            for x in range(VIRTUAL_W):
                dx = abs(x - VIRTUAL_W * 0.5) / (VIRTUAL_W * 0.5)
                dist = max(dx * 0.92, dy)

                if ((x + y) % 2 == 0) or ((x % 4 == 0) and (y % 4 == 2)):
                    r, g, b = cb
                else:
                    r, g, b = ca

                if theme_id == 0:
                    # классическая клетка сукна
                    if ((x // 16) + (y // 16)) % 2 == 0:
                        r, g, b = min(255, r + 4), min(255, g + 8), min(255, b + 4)
                elif theme_id == 1:
                    # золотой ромбовидный узор на бордовом бархате
                    lx = abs((x % 24) - 12)
                    ly = abs((y % 24) - 12)
                    if lx + ly == 12:
                        r, g, b = 152, 92, 34
                elif theme_id == 2:
                    # ретровейв небо сверху
                    if y < 145:
                        fade = y / 145.0
                        r = int(14 + fade * 26)
                        g = int(12 + fade * 10)
                        b = int(42 + fade * 40)
                    else:
                        r, g, b = 16, 14, 44
                elif theme_id == 3:
                    # геометрическая огранка бриллиантов
                    gx = (x % 28) - 14
                    gy = (y % 28) - 14
                    if abs(gx) + abs(gy) == 13 or (abs(gx) == 6 and abs(gy) <= 6):
                        r, g, b = 26, 86, 88

                if dist > 0.72:
                    shade = max(0.38, 1.0 - (dist - 0.72) * 1.9)
                    if (x + y) % 2 == 0:
                        shade *= 0.92
                    r = int(r * shade)
                    g = int(g * shade)
                    b = int(b * shade)
                bg.set_at((x, y), (r, g, b))

        # дополнительные пиксельные детали залов на фоне
        if theme_id == 1:
            # мини-короны в углах
            crown_pts = [(1, 0), (3, 0), (5, 0), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2)]
            for ox, oy in ((10, 24), (VIRTUAL_W - 18, 24), (10, VIRTUAL_H - 18), (VIRTUAL_W - 18, VIRTUAL_H - 18)):
                for px, py in crown_pts:
                    bg.set_at((ox + px, oy + py), t["trim_mid"])
        elif theme_id == 2:
            # звёзды сверху и неоновая сетка перспективы снизу
            rng = random.Random(80)
            for _ in range(42):
                sx = rng.randint(8, VIRTUAL_W - 9)
                sy = rng.randint(8, 136)
                bg.set_at((sx, sy), (180, 245, 255) if _ % 2 == 0 else (255, 140, 230))
            pygame.draw.line(bg, (255, 76, 196), (5, 145), (VIRTUAL_W - 6, 145))
            for gy in (152, 162, 175, 192, 214):
                pygame.draw.line(bg, (48, 148, 192), (5, gy), (VIRTUAL_W - 6, gy))
            for k in range(-7, 8):
                top_x = 170 + k * 14
                bot_x = 170 + k * 42
                pygame.draw.line(bg, (48, 148, 192), (top_x, 145), (bot_x, VIRTUAL_H - 5))

        # рамка по периметру
        pygame.draw.rect(bg, OUTLINE_COL, (2, 2, VIRTUAL_W - 4, VIRTUAL_H - 4), 1)
        pygame.draw.rect(bg, t["trim_mid"], (3, 3, VIRTUAL_W - 6, VIRTUAL_H - 6), 1)
        pygame.draw.rect(bg, t["trim_dark"], (4, 4, VIRTUAL_W - 8, VIRTUAL_H - 8), 1)
        for cx, cy in ((6, 6), (VIRTUAL_W - 8, 6), (6, VIRTUAL_H - 8), (VIRTUAL_W - 8, VIRTUAL_H - 8)):
            pygame.draw.rect(bg, t["trim_light"], (cx, cy, 2, 2))

        self.bg_cache[theme_id] = bg
        return bg

    def play_sound(self, name, enabled=True):
        if not enabled:
            return
        snd = self.sounds.get(name)
        if snd is not None:
            snd.play()

    def spawn_win_coins(self, count=22):
        for _ in range(count):
            cx = random.randint(100, 232)
            cy = random.randint(135, 165)
            self.coins.append(CoinParticle(cx, cy))

    def spawn_click_sparks(self, x, y, count=10, color=CYAN_TEXT):
        for _ in range(count):
            self.sparks.append(SparkParticle(x, y, color))

    def spawn_float_text(self, x, y, text, color=GOLD_TEXT):
        self.floats.append(FloatText(x, y, text, color))

    def update_effects(self, dt):
        self.coins = [c for c in self.coins if c.update(dt)]
        self.sparks = [s for s in self.sparks if s.update(dt)]
        self.floats = [f for f in self.floats if f.update(dt)]
        # фоновые частицы для залов 1 и 3
        for p in self.ambient:
            if self.last_theme_id == 1:
                p[1] += p[2] * dt
                if p[1] > VIRTUAL_H - 6:
                    p[1] = 6.0
                    p[0] = random.uniform(8, VIRTUAL_W - 8)
            elif self.last_theme_id == 3:
                p[1] -= p[2] * dt
                if p[1] < 6:
                    p[1] = VIRTUAL_H - 8.0
                    p[0] = random.uniform(8, VIRTUAL_W - 8)

    def clear_effects(self):
        self.coins.clear()
        self.sparks.clear()
        self.floats.clear()

    def screen_to_virtual(self, pos):
        sx = int(pos[0] * VIRTUAL_W / WINDOW_W)
        sy = int(pos[1] * VIRTUAL_H / WINDOW_H)
        return sx, sy

    def draw_text(self, text, x, y, font=None, color=WHITE, shadow=True, center=False, right=False, vcenter=False):
        if font is None:
            font = self.font_md
        surf = font.render(text, color, shadow=shadow)
        w, h = font.size(text)

        if center:
            dx = int(round(x - w / 2.0))
        elif right:
            dx = int(round(x - w))
        else:
            dx = int(round(x))

        if vcenter:
            dy = int(round(y - h / 2.0))
        else:
            dy = int(round(y))

        self.canvas.blit(surf, (dx, dy))
        return float(w)

    def draw_panel(self, rect, fill_col, border_light, border_dark):
        pygame.draw.rect(self.canvas, fill_col, rect)
        pygame.draw.rect(self.canvas, OUTLINE_COL, rect, 1)
        inner = rect.inflate(-2, -2)
        pygame.draw.line(self.canvas, border_light, inner.topleft, inner.topright)
        pygame.draw.line(self.canvas, border_light, inner.topleft, inner.bottomleft)
        pygame.draw.line(self.canvas, border_dark, inner.bottomleft, inner.bottomright)
        pygame.draw.line(self.canvas, border_dark, inner.topright, inner.bottomright)

    def draw_button(self, rect, label, mouse_pos, mouse_down, theme_id, accent=False, disabled=False, font=None):
        t = THEMES[theme_id]
        hovered = rect.collidepoint(mouse_pos) and not disabled
        pressed = hovered and mouse_down

        base = t["btn_accent"] if accent else t["btn_bg"]
        if disabled:
            base = (48, 48, 56)
        elif hovered:
            base = (
                min(255, base[0] + 24),
                min(255, base[1] + 24),
                min(255, base[2] + 24),
            )

        r = rect.move(0, 1) if pressed else rect
        top_c = t["trim_mid"] if accent else (140, 146, 166)
        bot_c = (
            max(0, base[0] - 28),
            max(0, base[1] - 28),
            max(0, base[2] - 28),
        )
        if disabled:
            top_c = (84, 86, 98)

        self.draw_panel(r, base, top_c, bot_c)

        if label:
            txt_col = GRAY if disabled else (CREAM if accent else WHITE)
            f = font or (self.font_sm if r.h <= 16 else self.font_md)
            cx = r.x + r.w / 2.0
            cy = r.y + r.h / 2.0
            self.draw_text(label, cx, cy, font=f, color=txt_col, center=True, vcenter=True)

    def _draw_particles_canvas(self):
        for s in self.sparks:
            pygame.draw.rect(self.canvas, s.color, (int(s.x), int(s.y), s.size, s.size))
        for c in self.coins:
            fr = self.coin_frames[int(c.frame) % 6]
            self.canvas.blit(fr, (int(c.x) - 8, int(c.y) - 8))
        for f in self.floats:
            self.draw_text(f.text, f.x, f.y, font=self.font_md, color=f.color, center=True, vcenter=True)

    def begin_frame(self, theme_id):
        self.last_theme_id = theme_id
        self.canvas.blit(self._get_bg(theme_id), (0, 0))
        if theme_id == 1:
            for p in self.ambient:
                col = GOLD_TEXT if p[3] == 0 else (255, 192, 72)
                pygame.draw.rect(self.canvas, col, (int(p[0]), int(p[1]), 2 if p[3] == 0 else 1, 2 if p[3] == 0 else 1))
        elif theme_id == 3:
            for p in self.ambient:
                col = CYAN_TEXT if p[3] == 0 else (116, 255, 196)
                pygame.draw.rect(self.canvas, col, (int(p[0]), int(p[1]), 2 if p[3] == 0 else 1, 2 if p[3] == 0 else 1))

    def end_frame(self):
        self._draw_particles_canvas()
        pygame.transform.scale(self.canvas, (WINDOW_W, WINDOW_H), self.screen)
        pygame.display.flip()

    # --- Отрисовка сцен ---

    def _draw_session_summary(self, state, mouse_pos, mouse_down):
        t = THEMES[state["theme_id"]]
        summary = state["session_summary"]

        # затемнение фона за модальным окном
        dim = pygame.Surface((VIRTUAL_W, VIRTUAL_H), pygame.SRCALPHA)
        dim.fill((8, 6, 14, 185))
        self.canvas.blit(dim, (0, 0))

        # крупное окно по центру экрана
        modal = pygame.Rect(48, 44, 244, 152)
        self.draw_panel(modal, t["wood_mid"], t["trim_light"], t["wood_dark"])
        pygame.draw.rect(self.canvas, (22, 18, 28), (54, 50, 232, 140))
        pygame.draw.rect(self.canvas, t["trim_mid"], (54, 50, 232, 140), 1)

        # шапка
        hdr = pygame.Rect(58, 54, 224, 20)
        self.draw_panel(hdr, t["marquee"], t["trim_light"], t["trim_dark"])
        self.draw_text("ИТОГИ ИГРОВОЙ СЕССИИ", 170, 64, font=self.font_md, color=GOLD_TEXT, center=True, vcenter=True)

        won = summary["won"]
        lost = summary["lost"]
        net = won - lost
        mine_ses = summary["mine"]

        # 1. Выиграно
        self.draw_text("ВЫИГРАНО:", 66, 86, font=self.font_sm, color=CREAM, vcenter=True)
        self.draw_text(fmt_money(won), 274, 86, font=self.font_sm, color=GREEN_TEXT, right=True, vcenter=True)

        # 2. Проиграно
        self.draw_text("ПРОИГРАНО:", 66, 102, font=self.font_sm, color=CREAM, vcenter=True)
        self.draw_text(fmt_money(lost), 274, 102, font=self.font_sm, color=RED_TEXT, right=True, vcenter=True)

        pygame.draw.line(self.canvas, t["trim_dark"], (64, 113), (276, 113))

        # 3. Итог (только ставки и выигрыши, без шахты и покупок)
        if net > 0:
            net_str = f"+{fmt_money(net)}"
            net_col = GREEN_TEXT
        elif net < 0:
            net_str = fmt_money(net)
            net_col = RED_TEXT
        else:
            net_str = "$0"
            net_col = WHITE
        self.draw_text("ИТОГ:", 66, 124, font=self.font_md, color=GOLD_TEXT, vcenter=True)
        self.draw_text(net_str, 274, 124, font=self.font_md, color=net_col, right=True, vcenter=True)

        pygame.draw.line(self.canvas, t["trim_dark"], (64, 136), (276, 136))

        # 4. Заработано на шахте (только тики автошахты во время круток)
        self.draw_text("НА ШАХТЕ:", 66, 149, font=self.font_sm, color=CYAN_TEXT, vcenter=True)
        self.draw_text(fmt_money(mine_ses), 274, 149, font=self.font_sm, color=CYAN_TEXT, right=True, vcenter=True)

        self.draw_button(MENU_BTNS["summary_ok"], "ОК", mouse_pos, mouse_down, state["theme_id"], accent=True)

    def draw_menu(self, state, mouse_pos, mouse_down):
        t = THEMES[state["theme_id"]]
        anim_t = state["anim_t"]
        sym_frame = int(anim_t * 6.0) % 4
        coin_frame = int(anim_t * 10.0) % 6
        has_modal = state["session_summary"] is not None
        ui_pos = (-1, -1) if has_modal else mouse_pos
        ui_down = False if has_modal else mouse_down

        # вывеска меню
        banner = pygame.Rect(42, 16, 256, 48)
        self.draw_panel(banner, t["wood_mid"], t["trim_light"], t["wood_dark"])
        pygame.draw.rect(self.canvas, t["marquee"], (48, 22, 244, 36))
        pygame.draw.rect(self.canvas, OUTLINE_COL, (48, 22, 244, 36), 1)

        # мигающие лампочки на вывеске
        phase = int(anim_t * 4.0) % 2
        for i in range(13):
            bx = 54 + i * 19
            col_top = t["bulb_a"] if (i + phase) % 2 == 0 else t["bulb_b"]
            col_bot = t["bulb_b"] if (i + phase) % 2 == 0 else t["bulb_a"]
            pygame.draw.rect(self.canvas, col_top, (bx, 18, 3, 2))
            pygame.draw.rect(self.canvas, col_bot, (bx, 60, 3, 2))

        self.canvas.blit(self.symbol_frames[5][sym_frame], (52, 24))
        self.canvas.blit(self.symbol_frames[4][sym_frame], (256, 24))

        self.draw_text("ОДНОРУКИЙ БАНДИТ", 170, 33, font=self.font_xl, color=GOLD_TEXT, center=True, vcenter=True)
        self.draw_text("ШКОЛЬНЫЙ ПРОЕКТ", 170, 49, font=self.font_sm, color=CREAM, center=True, vcenter=True)

        # баланс в меню (с плавным перебором цифр при обновлении раз в 15с)
        disp_bal = int(round(state["menu_display_bal"]))
        rolling = disp_bal != state["balance"]
        bal_str = f"БАЛАНС: {fmt_money(disp_bal)}"
        bal_w = self.font_md.size(bal_str)[0]
        start_x = int(170 - (bal_w + 20) / 2)
        self.canvas.blit(self.coin_frames[coin_frame], (start_x, 69))
        self.draw_text(bal_str, start_x + 20, 77, font=self.font_md, color=GOLD_TEXT if rolling else WHITE, vcenter=True)

        self.draw_button(MENU_BTNS["play"], "ИГРАТЬ", ui_pos, ui_down, state["theme_id"], accent=True)
        self.draw_button(MENU_BTNS["clicker"], "ЗАРАБОТОК", ui_pos, ui_down, state["theme_id"])
        self.draw_button(MENU_BTNS["settings"], "НАСТРОЙКИ", ui_pos, ui_down, state["theme_id"])
        self.draw_button(MENU_BTNS["exit"], "ВЫХОД", ui_pos, ui_down, state["theme_id"])

        theme_name = THEMES[state["theme_id"]]["name"]
        self.draw_text(f"ЗАЛ: {theme_name}", 170, 203, font=self.font_sm, color=t["trim_light"], center=True, vcenter=True)
        self.draw_text("ПРОБЕЛ - БЫСТРЫЙ ВХОД В ИГРУ", 170, 214, font=self.font_xs, color=GRAY, center=True, vcenter=True)
        self.draw_text("By Daniel", 9, 227, font=self.font_xs, color=GRAY, vcenter=True)
        self.draw_text("Стиль сделан с помощью ИИ", 331, 227, font=self.font_xs, color=GRAY, right=True, vcenter=True)

        if has_modal:
            self._draw_session_summary(state, mouse_pos, mouse_down)

    def _draw_hall_decor(self, theme_id, anim_t, win_flash):
        t = THEMES[theme_id]
        if theme_id == 1:
            # золотые античные колонны по бокам
            for cx in (22, 296):
                pygame.draw.rect(self.canvas, t["wood_dark"], (cx - 2, 30, 20, 6))
                pygame.draw.rect(self.canvas, t["trim_mid"], (cx - 1, 31, 18, 4))
                pygame.draw.rect(self.canvas, t["trim_light"], (cx - 1, 31, 18, 1))
                pygame.draw.rect(self.canvas, t["trim_dark"], (cx + 2, 36, 12, 142))
                pygame.draw.rect(self.canvas, t["trim_mid"], (cx + 4, 36, 8, 142))
                pygame.draw.line(self.canvas, t["trim_light"], (cx + 6, 36), (cx + 6, 177))
                pygame.draw.line(self.canvas, t["trim_light"], (cx + 9, 36), (cx + 9, 177))
                pygame.draw.rect(self.canvas, t["wood_dark"], (cx - 2, 178, 20, 7))
                pygame.draw.rect(self.canvas, t["trim_mid"], (cx - 1, 179, 18, 5))
            # корона с рубинами по краям корпуса
            for cx in (56, 228):
                pygame.draw.polygon(self.canvas, OUTLINE_COL, [(cx, 22), (cx + 3, 15), (cx + 8, 19), (cx + 13, 15), (cx + 16, 22)])
                pygame.draw.polygon(self.canvas, t["trim_mid"], [(cx + 1, 21), (cx + 3, 17), (cx + 8, 20), (cx + 13, 17), (cx + 15, 21)])
                pygame.draw.rect(self.canvas, (232, 36, 68), (cx + 7, 19, 3, 2))

        elif theme_id == 2:
            # светящиеся двойные неоновые трубки (бирюзовая и пурпурная) по бокам
            pulse = 12 if (int(anim_t * 6) % 2 == 0 or win_flash > 0) else 0
            cyan_tube = (min(255, 64 + pulse), min(255, 226 + pulse), 255)
            mag_tube = (255, min(255, 68 + pulse), min(255, 196 + pulse))
            for lx in (40, 296):
                pygame.draw.rect(self.canvas, OUTLINE_COL, (lx - 1, 32, 9, 146))
                pygame.draw.rect(self.canvas, cyan_tube, (lx, 34, 3, 142))
                pygame.draw.rect(self.canvas, mag_tube, (lx + 4, 34, 3, 142))
            for sx, dir_x in ((58, 1), (242, -1)):
                pygame.draw.line(self.canvas, cyan_tube, (sx, 24), (sx - 4 * dir_x, 30), 2)
                pygame.draw.line(self.canvas, mag_tube, (sx - 4 * dir_x, 30), (sx, 36), 2)

        elif theme_id == 3:
            # платиново-серебряные стойки с инкрустированными синими алмазами
            for px in (24, 298):
                pygame.draw.rect(self.canvas, OUTLINE_COL, (px, 44, 18, 124))
                pygame.draw.rect(self.canvas, t["wood_mid"], (px + 1, 45, 16, 122))
                pygame.draw.rect(self.canvas, t["trim_light"], (px + 2, 46, 14, 120), 1)
                self.canvas.blit(self.symbol_icons_16[4], (px + 1, 68))
                self.canvas.blit(self.symbol_icons_16[4], (px + 1, 118))
            self.canvas.blit(self.symbol_icons_16[4], (58, 18))
            self.canvas.blit(self.symbol_icons_16[4], (226, 18))

    def _draw_machine_slots(self, state, t, anim_t, sym_frame, win_flash):
        strips = state["strips"]
        offsets = state["offsets"]
        bounces = state["bounces"]

        for r_idx in range(3):
            rx = REEL_X[r_idx]
            reel_rect = pygame.Rect(rx, REEL_Y, REEL_W, REEL_H)
            pygame.draw.rect(self.canvas, (238, 234, 222), reel_rect)
            pygame.draw.rect(self.canvas, OUTLINE_COL, reel_rect, 1)

            self.canvas.set_clip(reel_rect.inflate(-2, -2))
            strip = strips[r_idx]
            strip_len = len(strip)
            scroll_px = offsets[r_idx]
            bounce_px = bounces[r_idx]
            base_cell = int(scroll_px // CELL_H)
            sub_px = scroll_px % CELL_H

            for rel in range(-2, 3):
                sym_idx = strip[(base_cell + rel) % strip_len]
                fr_idx = 0 if state["reel_spinning"][r_idx] else sym_frame
                spr = self.symbol_frames[sym_idx][fr_idx]
                draw_x = rx + (REEL_W - 32) // 2
                draw_y = int(PAYLINE_Y - 16 - rel * CELL_H + sub_px + bounce_px)
                self.canvas.blit(spr, (draw_x, draw_y))

            self.canvas.blit(self.reel_shade, (rx, REEL_Y))
            self.canvas.set_clip(None)

        line_col = GOLD_TEXT if (win_flash > 0 and int(anim_t * 14) % 2 == 0) else (216, 36, 48)
        pygame.draw.polygon(self.canvas, line_col, [(64, PAYLINE_Y - 3), (71, PAYLINE_Y), (64, PAYLINE_Y + 3)])
        pygame.draw.polygon(self.canvas, line_col, [(236, PAYLINE_Y - 3), (229, PAYLINE_Y), (236, PAYLINE_Y + 3)])
        for lx in range(74, 226, 4):
            pygame.draw.line(self.canvas, line_col, (lx, PAYLINE_Y), (lx + 1, PAYLINE_Y))

    def _draw_machine_carousel(self, state, t, anim_t, sym_frame, win_flash):
        cx, cy = 150, 106
        ring = state["carousel_ring"]
        ptr = int(round(state["offsets"][0] / CELL_H)) % 12
        active_arc = {(ptr - 1) % 12, ptr, (ptr + 1) % 12}

        pygame.draw.circle(self.canvas, OUTLINE_COL, (cx, cy), 48)
        pygame.draw.circle(self.canvas, t["wood_dark"], (cx, cy), 47)
        pygame.draw.circle(self.canvas, t["trim_mid"], (cx, cy), 47, 1)
        pygame.draw.circle(self.canvas, (230, 224, 210), (cx, cy), 44, 18)

        spin_deg = (state["offsets"][0] * 0.9) + (anim_t * 18.0 if not state["spinning"] else 0.0)
        for s_i in range(6):
            ang = math.radians(spin_deg + s_i * 60.0)
            ex = int(cx + math.cos(ang) * 24)
            ey = int(cy + math.sin(ang) * 24)
            pygame.draw.line(self.canvas, t["trim_dark"], (cx, cy), (ex, ey), 2)

        for k in range(12):
            ang = math.radians(-90.0 + k * 30.0)
            sx = int(cx + math.cos(ang) * 35)
            sy = int(cy + math.sin(ang) * 35)
            is_center = (k == ptr)
            is_arc = (k in active_arc) and (not state["reel_spinning"][0])
            if is_center or is_arc:
                glow = GOLD_TEXT if (is_center or win_flash > 0) else t["bulb_a"]
                pygame.draw.circle(self.canvas, OUTLINE_COL, (sx, sy), 11)
                pygame.draw.circle(self.canvas, glow, (sx, sy), 10, 2)
            ico = self.symbol_icons_16[ring[k]]
            self.canvas.blit(ico, (sx - 8, sy - 8))

        pygame.draw.circle(self.canvas, OUTLINE_COL, (cx, cy), 17)
        pygame.draw.circle(self.canvas, t["marquee"], (cx, cy), 15)
        pygame.draw.circle(self.canvas, t["trim_light"], (cx, cy), 15, 1)
        p_ang = math.radians(-90.0 + (state["offsets"][0] / CELL_H) * 30.0)
        ax = int(cx + math.cos(p_ang) * 22)
        ay = int(cy + math.sin(p_ang) * 22)
        pygame.draw.line(self.canvas, OUTLINE_COL, (cx, cy), (ax, ay), 4)
        pygame.draw.line(self.canvas, GOLD_TEXT, (cx, cy), (ax, ay), 2)
        pygame.draw.circle(self.canvas, t["trim_light"], (cx, cy), 4)

    def _draw_machine_matrix(self, state, t, anim_t, sym_frame, win_flash):
        strips = state["strips"]
        offsets = state["offsets"]
        bounces = state["bounces"]
        row_ys = (58, 90, 122)

        for r_idx in range(3):
            ry = row_ys[r_idx]
            row_rect = pygame.Rect(73, ry, 154, 30)
            pygame.draw.rect(self.canvas, (238, 234, 222), row_rect)
            pygame.draw.rect(self.canvas, OUTLINE_COL, row_rect, 1)
            self.canvas.set_clip(row_rect.inflate(-2, -2))

            strip = strips[r_idx]
            strip_len = len(strip)
            scroll_px = offsets[r_idx]
            bounce_px = bounces[r_idx]
            base_cell = int(scroll_px // CELL_H)
            sub_px = scroll_px % CELL_H
            dir_sign = -1 if r_idx == 1 else 1

            for rel in range(-3, 4):
                sym_idx = strip[(base_cell + rel) % strip_len]
                fr_idx = 0 if state["reel_spinning"][r_idx] else sym_frame
                spr = self.symbol_frames[sym_idx][fr_idx]
                draw_x = int(150 - 16 + dir_sign * (-rel * CELL_H + sub_px + bounce_px))
                draw_y = ry - 1
                self.canvas.blit(spr, (draw_x, draw_y))

            self.canvas.set_clip(None)

        laser_col = GOLD_TEXT if (win_flash > 0 and int(anim_t * 14) % 2 == 0) else t["bulb_a"]
        pygame.draw.polygon(self.canvas, laser_col, [(146, 52), (154, 52), (150, 58)])
        pygame.draw.polygon(self.canvas, laser_col, [(146, 160), (154, 160), (150, 154)])
        for ly in range(58, 154, 4):
            pygame.draw.line(self.canvas, laser_col, (150, ly), (150, ly + 2))

    def _draw_machine_wheel(self, state, t, anim_t, sym_frame, win_flash):
        cx, cy = 150, 108
        rings = state["wheel_rings"]
        radii = (40, 26, 13)
        offsets = state["offsets"]
        bounces = state["bounces"]

        pygame.draw.circle(self.canvas, OUTLINE_COL, (cx, cy), 49)
        pygame.draw.circle(self.canvas, t["wood_dark"], (cx, cy), 48)

        for r_idx in range(3):
            ring = rings[r_idx]
            r_len = len(ring)
            rad = radii[r_idx]
            dir_sign = -1.0 if r_idx == 1 else 1.0
            slot_pos = offsets[r_idx] / CELL_H + bounces[r_idx] / 20.0

            ring_bg = (232, 228, 218) if r_idx % 2 == 0 else (208, 214, 226)
            pygame.draw.circle(self.canvas, OUTLINE_COL, (cx, cy), rad + 8)
            pygame.draw.circle(self.canvas, ring_bg, (cx, cy), rad + 7)
            pygame.draw.circle(self.canvas, t["trim_mid"], (cx, cy), rad + 7, 1)

            for k in range(r_len):
                ang = math.radians(-90.0 + dir_sign * (k - slot_pos) * (360.0 / r_len))
                sx = int(cx + math.cos(ang) * rad)
                sy = int(cy + math.sin(ang) * rad)
                ico = self.symbol_icons_16[ring[k]]
                self.canvas.blit(ico, (sx - 8, sy - 8))

        pygame.draw.circle(self.canvas, OUTLINE_COL, (cx, cy), 6)
        pygame.draw.circle(self.canvas, t["marquee"], (cx, cy), 5)

        ptr_col = GOLD_TEXT if (win_flash > 0 and int(anim_t * 14) % 2 == 0) else t["trim_light"]
        pygame.draw.rect(self.canvas, OUTLINE_COL, (140, 56, 20, 48), 2)
        pygame.draw.rect(self.canvas, ptr_col, (141, 57, 18, 46), 1)
        pygame.draw.polygon(self.canvas, ptr_col, [(145, 52), (155, 52), (150, 58)])

    def _draw_combo_toast(self, state, t, sym_frame):
        toast_t = state["combo_toast_t"]
        if toast_t <= 0.0:
            return

        total = state["combo_toast_max"]
        elapsed = total - toast_t
        if elapsed < 0.22:
            prog = elapsed / 0.22
        elif toast_t < 0.25:
            prog = toast_t / 0.25
        else:
            prog = 1.0

        ease = 1.0 - (1.0 - prog) * (1.0 - prog)

        # перекрывает блок "< СЛОТЫ 3X3 [ЗАЛЫ] >" и верхнюю вывеску, не закрывая барабаны
        box_w = 210
        box_h = 44
        box_x = 164 - box_w // 2
        target_y = 3
        start_y = -box_h - 4
        box_y = int(round(start_y + (target_y - start_y) * ease))

        rect = pygame.Rect(box_x, box_y, box_w, box_h)
        is_win = state["combo_toast_win"]
        fill = t["marquee"] if is_win else t["wood_dark"]
        b_light = GOLD_TEXT if is_win else t["trim_light"]
        b_dark = t["trim_dark"] if is_win else OUTLINE_COL

        self.draw_panel(rect, fill, b_light, b_dark)
        pygame.draw.rect(self.canvas, (22, 18, 28), rect.inflate(-4, -4))

        # 3 крупных символа 32x32 с большим отступом
        syms = state["combo_toast_syms"]
        step_x = 64
        first_cx = 164 - step_x
        fr_idx = sym_frame if is_win else 0
        for i in range(3):
            cx = first_cx + i * step_x
            cy = box_y + box_h // 2
            slot_r = pygame.Rect(cx - 18, cy - 18, 36, 36)
            pygame.draw.rect(self.canvas, (34, 28, 44), slot_r)
            pygame.draw.rect(self.canvas, t["trim_mid"] if is_win else t["trim_dark"], slot_r, 1)
            spr = self.symbol_frames[syms[i]][fr_idx]
            self.canvas.blit(spr, (cx - 16, cy - 16))

    def draw_game(self, state, mouse_pos, mouse_down):
        t = THEMES[state["theme_id"]]
        anim_t = state["anim_t"]
        sym_frame = int(anim_t * 6.0) % 4
        win_flash = state["win_flash"]
        m_type = state["machine_type"]
        unlocked_count = sum(1 for u in state["unlocked_themes"] if u)
        multi_unlocked = unlocked_count > 1

        # декорации зала вокруг автомата
        self._draw_hall_decor(state["theme_id"], anim_t, win_flash)

        # верхняя панель: МЕНЮ | < РЕЖИМ > | ВЫПЛАТЫ
        self.draw_button(GAME_BTNS["menu"], "МЕНЮ", mouse_pos, mouse_down, state["theme_id"])
        self.draw_button(GAME_BTNS["mode_prev"], "<", mouse_pos, mouse_down, state["theme_id"], disabled=not multi_unlocked or state["spinning"])
        mode_pill = pygame.Rect(80, 5, 168, 15)
        self.draw_panel(mode_pill, t["wood_dark"], t["trim_mid"], OUTLINE_COL)
        mode_txt = MACHINE_NAMES[m_type] if multi_unlocked else "СЛОТЫ 3X3 [ЗАЛЫ]"
        self.draw_text(mode_txt, 164, 12.5, font=self.font_xs, color=GOLD_TEXT if multi_unlocked else GRAY, center=True, vcenter=True)
        self.draw_button(GAME_BTNS["mode_next"], ">", mouse_pos, mouse_down, state["theme_id"], disabled=not multi_unlocked or state["spinning"])
        self.draw_button(GAME_BTNS["help"], "ВЫПЛАТЫ", mouse_pos, mouse_down, state["theme_id"], accent=True)

        # корпус автомата с текстурой и заклёпками
        cab = pygame.Rect(56, 22, 188, 164)
        self.draw_panel(cab, t["wood_mid"], t["wood_light"], t["wood_dark"])
        for gy in range(28, 182, 8):
            pygame.draw.line(self.canvas, t["wood_dark"], (60, gy), (239, gy))

        pygame.draw.rect(self.canvas, t["trim_mid"], (59, 25, 182, 158), 1)
        for rx, ry in ((62, 28), (237, 28), (62, 179), (237, 179), (62, 104), (237, 104)):
            pygame.draw.circle(self.canvas, OUTLINE_COL, (rx, ry), 2)
            pygame.draw.circle(self.canvas, t["trim_light"], (rx, ry), 1)

        # корона автомата и мигающие лампочки
        marquee = pygame.Rect(68, 28, 164, 22)
        self.draw_panel(marquee, t["marquee"], t["trim_light"], t["trim_dark"])
        blink_speed = 12.0 if win_flash > 0 else 3.5
        phase = int(anim_t * blink_speed) % 2
        for i in range(9):
            bx = 75 + i * 18
            col = t["bulb_a"] if (i + phase) % 2 == 0 else t["bulb_b"]
            pygame.draw.rect(self.canvas, OUTLINE_COL, (bx - 1, 30, 5, 4))
            pygame.draw.rect(self.canvas, col, (bx, 31, 3, 2))
        self.draw_text(t["name"], 150, 41, font=self.font_sm, color=GOLD_TEXT, center=True, vcenter=True)

        # окно игрового поля (4 типа рулеток)
        bezel = pygame.Rect(68, 54, 164, 104)
        self.draw_panel(bezel, (28, 22, 32), t["trim_dark"], t["trim_light"])
        if m_type == 0:
            self._draw_machine_slots(state, t, anim_t, sym_frame, win_flash)
        elif m_type == 1:
            self._draw_machine_carousel(state, t, anim_t, sym_frame, win_flash)
        elif m_type == 2:
            self._draw_machine_matrix(state, t, anim_t, sym_frame, win_flash)
        else:
            self._draw_machine_wheel(state, t, anim_t, sym_frame, win_flash)

        # строка статуса под барабанами
        status_rect = pygame.Rect(68, 162, 164, 18)
        self.draw_panel(status_rect, (22, 18, 28), t["wood_dark"], t["trim_dark"])
        st_col = GOLD_TEXT if win_flash > 0 else (RED_TEXT if state["status_bad"] else CREAM)
        self.draw_text(state["status_text"], 150, 171, font=self.font_sm, color=st_col, center=True, vcenter=True)

        # интерактивный рычаг справа
        self._draw_lever(state["lever_pull"], state["theme_id"], mouse_pos)

        # нижняя панель управления
        bot = pygame.Rect(6, 190, 328, 44)
        self.draw_panel(bot, t["wood_dark"], t["trim_mid"], OUTLINE_COL)

        # фишка, баланс (заморожен от шахты во время игры) и чистый игровой итог сессии
        self.canvas.blit(self.chip_img, (12, 196))
        bal_num = int("".join(state["bal_digits"]))
        self.draw_text(f"БАЛАНС: {fmt_money(bal_num)}", 48, 202, font=self.font_md, color=WHITE, vcenter=True)

        net = state["session_won"] - state["session_lost"]
        if net > 0:
            net_str = f"ИТОГ: +{fmt_money(net)}"
            net_col = GREEN_TEXT
        elif net < 0:
            net_str = f"ИТОГ: {fmt_money(net)}"
            net_col = RED_TEXT
        else:
            net_str = "ИТОГ: $0"
            net_col = GRAY
        self.draw_text(net_str, 48, 218, font=self.font_sm, color=net_col, vcenter=True)

        # блок ставки
        self.draw_text(f"СТАВКА: {fmt_money(state['bet'])}", 265, 200, font=self.font_sm, color=GOLD_TEXT, center=True, vcenter=True)
        can_spin = not state["spinning"]
        self.draw_button(GAME_BTNS["bet_minus"], "-", mouse_pos, mouse_down, state["theme_id"], disabled=not can_spin)
        self.draw_button(GAME_BTNS["bet_plus"], "+", mouse_pos, mouse_down, state["theme_id"], disabled=not can_spin)
        self.draw_button(GAME_BTNS["bet_max"], "MAX", mouse_pos, mouse_down, state["theme_id"], accent=True, disabled=not can_spin)

        # верхнее уведомление с 3 выпавшими символами по центру
        self._draw_combo_toast(state, t, sym_frame)

    def _draw_lever(self, pull, theme_id, mouse_pos):
        t = THEMES[theme_id]
        px, py = LEVER_PIVOT

        # крепление рычага на правом боку автомата
        mount = pygame.Rect(243, 102, 14, 24)
        self.draw_panel(mount, t["trim_dark"], t["trim_light"], OUTLINE_COL)

        # вычисляем положение шарика рычага по pull (0.0 .. 1.0)
        knob_y = int(LEVER_TOP_Y + pull * (LEVER_BOT_Y - LEVER_TOP_Y))
        # лёгкая дуга при движении
        arc_x = int(math.sin(pull * math.pi) * 6)
        kx = LEVER_KNOB_X + arc_x

        # стержень
        pygame.draw.line(self.canvas, OUTLINE_COL, (px, py), (kx, knob_y), 6)
        pygame.draw.line(self.canvas, (176, 184, 200), (px, py), (kx, knob_y), 4)
        pygame.draw.line(self.canvas, WHITE, (px - 1, py - 1), (kx - 1, knob_y - 1), 1)

        # шарик ручки
        hover = LEVER_HITBOX.collidepoint(mouse_pos)
        ball_col = (244, 68, 76) if hover else (216, 40, 52)
        pygame.draw.circle(self.canvas, OUTLINE_COL, (kx, knob_y), 10)
        pygame.draw.circle(self.canvas, (148, 22, 34), (kx, knob_y), 9)
        pygame.draw.circle(self.canvas, ball_col, (kx - 1, knob_y - 1), 7)
        pygame.draw.circle(self.canvas, (255, 196, 196), (kx - 3, knob_y - 3), 2)

        self.draw_text("РЫЧАГ", 274, 166, font=self.font_xs, color=CREAM, center=True, vcenter=True)

    def draw_clicker(self, state, mouse_pos, mouse_down):
        t = THEMES[state["theme_id"]]
        anim_t = state["anim_t"]
        sym_frame = int(anim_t * 6.0) % 4
        coin_frame = int(anim_t * 10.0) % 6

        self.draw_button(CLICKER_BTNS["menu"], "МЕНЮ", mouse_pos, mouse_down, state["theme_id"])

        bal_box = pygame.Rect(184, 5, 148, 16)
        self.draw_panel(bal_box, t["wood_dark"], t["trim_mid"], OUTLINE_COL)
        self.canvas.blit(self.coin_frames[coin_frame], (188, 5))
        self.draw_text(fmt_money(state["balance"]), 326, 13, font=self.font_sm, color=GOLD_TEXT, right=True, vcenter=True)

        self.draw_text("ДОБЫЧА КРИСТАЛЛОВ", 170, 29, font=self.font_lg, color=CYAN_TEXT, center=True, vcenter=True)
        self.draw_text(f"КЛИК ПО АЛМАЗУ: +{fmt_money(state['click_power'])}", 170, 43, font=self.font_sm, color=CREAM, center=True, vcenter=True)

        # постамент под алмазом слева
        pygame.draw.ellipse(self.canvas, OUTLINE_COL, (66, 152, 80, 16))
        pygame.draw.ellipse(self.canvas, t["trim_dark"], (70, 154, 72, 12))
        pygame.draw.ellipse(self.canvas, t["trim_mid"], (76, 156, 60, 8))

        # плавающий и сжимающийся алмаз
        bob_y = math.sin(anim_t * 3.2) * 3.5
        sq = state["clicker_squash"]
        w = int(84 * (1.0 + sq * 0.22))
        h = int(84 * (1.0 - sq * 0.22))
        base_dia = self.symbol_frames[4][sym_frame]
        scaled_dia = pygame.transform.scale(base_dia, (w, h))

        dx = 106 - w // 2
        dy = int(112 + bob_y) - h // 2
        self.canvas.blit(scaled_dia, (dx, dy))

        # кирка автодобычи, бьющая в такт таймеру
        if state["auto_mine"]:
            prog = min(1.0, state["auto_timer"] / max(0.05, state["auto_interval"]))
            if prog < 0.72:
                angle = 8.0 - (prog / 0.72) * 48.0
            else:
                u = (prog - 0.72) / 0.28
                angle = -40.0 + u * 66.0
            rot_pick = pygame.transform.rotate(self.pickaxe_img, angle)
            pr = rot_pick.get_rect(center=(152, 98))
            self.canvas.blit(rot_pick, pr)

        # правая панель улучшений автодобычи
        shop_box = pygame.Rect(194, 52, 138, 132)
        self.draw_panel(shop_box, (22, 20, 30), t["trim_mid"], t["wood_dark"])

        # кнопка 1: покупка авто-шахты
        r_auto = CLICKER_BTNS["buy_auto"]
        if not state["auto_mine"]:
            can_auto = state["balance"] >= state["auto_mine_price"]
            self.draw_button(r_auto, "", mouse_pos, mouse_down, state["theme_id"], accent=can_auto)
            self.draw_text("АВТО-ШАХТА", r_auto.centerx, r_auto.y + 11, font=self.font_xs, color=WHITE, center=True, vcenter=True)
            self.draw_text(
                f"КУПИТЬ: {fmt_money(state['auto_mine_price'])}",
                r_auto.centerx,
                r_auto.y + 25,
                font=self.font_xs,
                color=GOLD_TEXT if can_auto else RED_TEXT,
                center=True,
                vcenter=True,
            )
        else:
            self.draw_panel(r_auto, (28, 64, 44), GREEN_TEXT, OUTLINE_COL)
            self.draw_text("АВТО-ШАХТА: ВКЛ", r_auto.centerx, r_auto.y + 11, font=self.font_xs, color=GREEN_TEXT, center=True, vcenter=True)
            self.draw_text(
                f"+${state['click_power']} / {state['auto_interval']:.2f}с",
                r_auto.centerx,
                r_auto.y + 25,
                font=self.font_xs,
                color=CREAM,
                center=True,
                vcenter=True,
            )

        # кнопка 2: сила удара
        r_pwr = CLICKER_BTNS["up_power"]
        if state["power_maxed"]:
            self.draw_button(r_pwr, "", mouse_pos, mouse_down, state["theme_id"], disabled=True)
            self.draw_text("СИЛА УДАРА", r_pwr.centerx, r_pwr.y + 11, font=self.font_xs, color=GREEN_TEXT, center=True, vcenter=True)
            self.draw_text(f"МАКС. (+${state['click_power']})", r_pwr.centerx, r_pwr.y + 26, font=self.font_xs, color=GOLD_TEXT, center=True, vcenter=True)
        else:
            can_pwr = state["balance"] >= state["power_cost"]
            self.draw_button(r_pwr, "", mouse_pos, mouse_down, state["theme_id"], accent=can_pwr)
            self.draw_text(f"СИЛА УДАРА ур.{state['power_lvl'] + 1}", r_pwr.centerx, r_pwr.y + 11, font=self.font_xs, color=WHITE, center=True, vcenter=True)
            self.draw_text(
                f"${state['click_power']}->${state['next_power']} ({fmt_money(state['power_cost'])})",
                r_pwr.centerx,
                r_pwr.y + 26,
                font=self.font_xs,
                color=GOLD_TEXT if can_pwr else RED_TEXT,
                center=True,
                vcenter=True,
            )

        # кнопка 3: скорость кирки
        r_spd = CLICKER_BTNS["up_speed"]
        if not state["auto_mine"]:
            self.draw_button(r_spd, "", mouse_pos, mouse_down, state["theme_id"], disabled=True)
            self.draw_text("СКОРОСТЬ КИРКИ", r_spd.centerx, r_spd.y + 11, font=self.font_xs, color=GRAY, center=True, vcenter=True)
            self.draw_text("НУЖНА АВТО-ШАХТА", r_spd.centerx, r_spd.y + 26, font=self.font_xs, color=GRAY, center=True, vcenter=True)
        elif state["speed_maxed"]:
            self.draw_button(r_spd, "", mouse_pos, mouse_down, state["theme_id"], disabled=True)
            self.draw_text("СКОРОСТЬ КИРКИ", r_spd.centerx, r_spd.y + 11, font=self.font_xs, color=GREEN_TEXT, center=True, vcenter=True)
            self.draw_text(f"МАКС. ({state['auto_interval']:.2f}с)", r_spd.centerx, r_spd.y + 26, font=self.font_xs, color=GOLD_TEXT, center=True, vcenter=True)
        else:
            can_spd = state["balance"] >= state["speed_cost"]
            self.draw_button(r_spd, "", mouse_pos, mouse_down, state["theme_id"], accent=can_spd)
            self.draw_text(f"СКОРОСТЬ ур.{state['speed_lvl'] + 1}", r_spd.centerx, r_spd.y + 11, font=self.font_xs, color=WHITE, center=True, vcenter=True)
            self.draw_text(
                f"{state['auto_interval']:.2f}->{state['next_speed']:.2f}с ({fmt_money(state['speed_cost'])})",
                r_spd.centerx,
                r_spd.y + 26,
                font=self.font_xs,
                color=GOLD_TEXT if can_spd else RED_TEXT,
                center=True,
                vcenter=True,
            )

        # статистика кликера внизу
        stat_box = pygame.Rect(12, 192, 316, 38)
        self.draw_panel(stat_box, t["wood_dark"], t["trim_mid"], OUTLINE_COL)
        self.draw_text(
            f"ДОБЫТО: {fmt_money(state['clicker_earned'])} | КЛИКОВ: {state['clicker_clicks']}",
            170,
            203,
            font=self.font_sm,
            color=GREEN_TEXT,
            center=True,
            vcenter=True,
        )
        if state["auto_mine"]:
            auto_line = f"КИРКА В МЕНЮ И СЛОТАХ (+${state['click_power']}/{state['auto_interval']:.2f}с)"
        else:
            auto_line = "АВТО-ШАХТА ЗА $20,000 ДЛЯ ПАССИВНОГО ДОХОДА"
        self.draw_text(auto_line, 170, 219, font=self.font_xs, color=GRAY, center=True, vcenter=True)

    def draw_settings(self, state, mouse_pos, mouse_down):
        t = THEMES[state["theme_id"]]
        self.draw_button(SETTINGS_BTNS["menu"], "МЕНЮ", mouse_pos, mouse_down, state["theme_id"])
        self.draw_text("ЗАЛЫ И НАСТРОЙКИ", 170, 12, font=self.font_md, color=GOLD_TEXT, center=True, vcenter=True)
        self.draw_text(fmt_money(state["balance"]), 332, 12, font=self.font_sm, color=WHITE, right=True, vcenter=True)

        for idx, card in enumerate(SETTINGS_BTNS["cards"]):
            th = THEMES[idx]
            unlocked = state["unlocked_themes"][idx]
            selected = state["theme_id"] == idx
            hovered = card.collidepoint(mouse_pos)

            bg_col = th["wood_mid"] if unlocked else (34, 34, 42)
            if hovered:
                bg_col = (min(255, bg_col[0] + 16), min(255, bg_col[1] + 16), min(255, bg_col[2] + 16))
            b_light = GOLD_TEXT if selected else (th["trim_mid"] if unlocked else (88, 92, 108))
            b_dark = th["wood_dark"] if unlocked else (20, 20, 26)
            self.draw_panel(card, bg_col, b_light, b_dark)

            # мини-превью уникальных элементов зала
            sw_x = card.x + 7
            sw_y = card.y + 7
            pygame.draw.rect(self.canvas, th["cloth_b"], (sw_x, sw_y, 28, 28))
            pygame.draw.rect(self.canvas, th["trim_mid"], (sw_x, sw_y, 28, 28), 1)
            if idx == 0:
                pygame.draw.rect(self.canvas, th["wood_mid"], (sw_x + 5, sw_y + 5, 18, 18))
                pygame.draw.rect(self.canvas, th["marquee"], (sw_x + 7, sw_y + 7, 14, 6))
                pygame.draw.circle(self.canvas, th["trim_light"], (sw_x + 14, sw_y + 18), 2)
            elif idx == 1:
                pygame.draw.rect(self.canvas, th["trim_mid"], (sw_x + 4, sw_y + 6, 3, 18))
                pygame.draw.rect(self.canvas, th["trim_mid"], (sw_x + 21, sw_y + 6, 3, 18))
                pygame.draw.polygon(self.canvas, th["trim_light"], [(sw_x + 9, sw_y + 12), (sw_x + 14, sw_y + 6), (sw_x + 19, sw_y + 12)])
                pygame.draw.rect(self.canvas, (232, 36, 68), (sw_x + 13, sw_y + 10, 2, 2))
            elif idx == 2:
                pygame.draw.line(self.canvas, th["bulb_b"], (sw_x + 1, sw_y + 16), (sw_x + 26, sw_y + 16))
                pygame.draw.line(self.canvas, th["bulb_a"], (sw_x + 5, sw_y + 4), (sw_x + 5, sw_y + 24), 2)
                pygame.draw.line(self.canvas, th["bulb_b"], (sw_x + 22, sw_y + 4), (sw_x + 22, sw_y + 24), 2)
            else:
                pygame.draw.rect(self.canvas, th["wood_light"], (sw_x + 4, sw_y + 4, 20, 20), 1)
                self.canvas.blit(self.symbol_icons_16[4], (sw_x + 6, sw_y + 6))

            self.draw_text(th["name"], card.x + 41, card.y + 13, font=self.font_sm, color=WHITE if unlocked else GRAY, vcenter=True)
            self.draw_text(th["tagline"], card.x + 41, card.y + 26, font=self.font_xs, color=th["trim_light"] if unlocked else GRAY, vcenter=True)
            self.draw_text(f"Игра: {th['machine_name']}", card.x + 41, card.y + 39, font=self.font_xs, color=CYAN_TEXT if unlocked else GRAY, vcenter=True)

            if selected:
                status = "АКТИВЕН"
                scol = GREEN_TEXT
            elif unlocked:
                status = "ОТКРЫТО (ВЫБРАТЬ)"
                scol = CREAM
            else:
                can_buy = state["balance"] >= th["price"]
                status = f"КУПИТЬ: {fmt_money(th['price'])}"
                scol = GOLD_TEXT if can_buy else RED_TEXT

            self.draw_text(status, card.x + 8, card.y + 58, font=self.font_sm, color=scol, vcenter=True)

        snd_label = "ЗВУК: ВКЛ" if state["sound_on"] else "ЗВУК: ВЫКЛ"
        self.draw_button(SETTINGS_BTNS["sound"], snd_label, mouse_pos, mouse_down, state["theme_id"], accent=state["sound_on"])
        self.draw_text(state["settings_msg"], 250, 209, font=self.font_sm, color=state["settings_msg_col"], center=True, vcenter=True)

    def draw_help(self, state, mouse_pos, mouse_down):
        t = THEMES[state["theme_id"]]
        self.draw_button(HELP_BTNS["back"], "НАЗАД", mouse_pos, mouse_down, state["theme_id"], accent=True)
        self.draw_text("ТАБЛИЦА ВЫПЛАТ", 184, 12, font=self.font_md, color=GOLD_TEXT, center=True, vcenter=True)

        box = pygame.Rect(10, 26, 320, 206)
        self.draw_panel(box, (22, 20, 30), t["trim_mid"], t["wood_dark"])

        # вертикальный разделитель
        pygame.draw.line(self.canvas, t["trim_dark"], (170, 32), (170, 184))

        self.draw_text("3 ОДИНАКОВЫХ", 90, 36, font=self.font_sm, color=GOLD_TEXT, center=True, vcenter=True)
        self.draw_text("2 ОДИНАКОВЫХ", 250, 36, font=self.font_sm, color=CYAN_TEXT, center=True, vcenter=True)

        # 3 одинаковых (по убыванию выплаты)
        triples = [
            (5, "Корона", "x150"),
            (4, "Алмаз", "x75"),
            (3, "Клевер", "x35"),
            (2, "Колокол", "x20"),
            (1, "Лимон", "x10"),
            (0, "Вишни", "x5"),
        ]
        for row_i, (sym_id, name, mult) in enumerate(triples):
            ry = 48 + row_i * 22
            ico = self.symbol_icons_16[sym_id]
            for k in range(3):
                self.canvas.blit(ico, (16 + k * 17, ry))
            self.draw_text(name, 70, ry + 8, font=self.font_xs, color=WHITE, vcenter=True)
            self.draw_text(mult, 162, ry + 8, font=self.font_sm, color=GOLD_TEXT, right=True, vcenter=True)

        # 2 одинаковых (на линии)
        doubles = [
            (5, "Короны", "x15"),
            (4, "Алмаза", "x8"),
            (3, "Клевера", "x4"),
            (2, "Колокола", "x3"),
            (0, "Вишни", "x2"),
            (1, "Лимона", "x1"),
        ]
        for row_i, (sym_id, name, mult) in enumerate(doubles):
            ry = 48 + row_i * 22
            ico = self.symbol_icons_16[sym_id]
            for k in range(2):
                self.canvas.blit(ico, (178 + k * 17, ry))
            self.draw_text(name, 216, ry + 8, font=self.font_xs, color=WHITE, vcenter=True)
            self.draw_text(mult, 322, ry + 8, font=self.font_sm, color=CYAN_TEXT, right=True, vcenter=True)

        # люкс-бонус внизу
        pygame.draw.line(self.canvas, t["trim_dark"], (18, 186), (322, 186))
        self.draw_text("ЛЮКС-БОНУС:", 20, 203, font=self.font_sm, color=GOLD_TEXT, vcenter=True)
        self.canvas.blit(self.symbol_icons_16[5], (102, 195))
        self.draw_text("+", 122, 203, font=self.font_sm, color=WHITE, vcenter=True)
        self.canvas.blit(self.symbol_icons_16[4], (132, 195))
        self.draw_text("ВМЕСТЕ НА ЛИНИИ: x2", 156, 203, font=self.font_sm, color=GREEN_TEXT, vcenter=True)
        self.draw_text("СТАВКА ОТ $100 ДО MAX | ШАГ $100", 170, 220, font=self.font_xs, color=GRAY, center=True, vcenter=True)