import os
import pygame

VIRTUAL_W = 340
VIRTUAL_H = 240
WINDOW_W = 1020
WINDOW_H = 720
SCALE = WINDOW_W // VIRTUAL_W

# путь из src/ на уровень выше в casino_project/assets
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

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

# 4 стилистики автомата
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