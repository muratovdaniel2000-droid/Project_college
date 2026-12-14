import math
import random
import pygame

# реэкспорт констант для main.py
from config import (
    ASSETS_DIR,
    CELL_H,
    CLICKER_BTNS,
    CREAM,
    CYAN_TEXT,
    GAME_BTNS,
    GOLD_TEXT,
    GRAY,
    GREEN_TEXT,
    HELP_BTNS,
    LEVER_BOT_Y,
    LEVER_HITBOX,
    LEVER_KNOB_X,
    LEVER_PIVOT,
    LEVER_TOP_Y,
    MACHINE_NAMES,
    MENU_BTNS,
    OUTLINE_COL,
    PAYLINE_Y,
    RED_TEXT,
    REEL_H,
    REEL_W,
    REEL_X,
    REEL_Y,
    SCALE,
    SETTINGS_BTNS,
    SYMBOL_FILES,
    SYMBOL_NAMES_RU,
    THEMES,
    VIRTUAL_H,
    VIRTUAL_W,
    WHITE,
    WINDOW_H,
    WINDOW_W,
    fmt_money,
)
from effects import AssetStore, CoinParticle, FloatText, SparkParticle
from pixel_font import PixelFont


class StyleEngine:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption("Однорукий бандит | project college")
        self.canvas = pygame.Surface((VIRTUAL_W, VIRTUAL_H))

        self.font_xs = PixelFont(scale_x=1, scale_y=1, spacing=1, bold=False)
        self.font_sm = PixelFont(scale_x=1, scale_y=1, spacing=1, bold=False)
        self.font_md = PixelFont(scale_x=1, scale_y=1, spacing=1, bold=False)
        self.font_lg = PixelFont(scale_x=2, scale_y=2, spacing=1, bold=False)
        self.font_xl = PixelFont(scale_x=2, scale_y=2, spacing=1, bold=False)

        self.assets = AssetStore()
        self.symbol_frames = self.assets.symbol_frames
        self.symbol_icons_16 = self.assets.symbol_icons_16
        self.coin_frames = self.assets.coin_frames
        self.chip_img = self.assets.chip_img
        self.pickaxe_img = self.assets.pickaxe_img

        self.bg_cache = {}
        self.last_theme_id = 0

        self.coins = []
        self.sparks = []
        self.floats = []
        self.ambient = [
            [random.uniform(8, VIRTUAL_W - 8), random.uniform(8,
                                                              VIRTUAL_H - 8), random.uniform(10.0, 22.0), i % 2]
            for i in range(20)
        ]
        self.reel_shade = self._make_reel_shade()

    def update_music(self, theme_id, sound_on):
        self.assets.update_music(theme_id, sound_on)

    def play_sound(self, name, enabled=True):
        self.assets.play_sound(name, enabled)

    def _make_reel_shade(self):
        shade = pygame.Surface((REEL_W, REEL_H), pygame.SRCALPHA)
        for y in range(14):
            alpha = int(130 * ((1.0 - y / 14.0) ** 1.6))
            pygame.draw.line(shade, (10, 6, 14, alpha),
                             (0, y), (REEL_W - 1, y))
            pygame.draw.line(shade, (10, 6, 14, alpha),
                             (0, REEL_H - 1 - y), (REEL_W - 1, REEL_H - 1 - y))
        return shade

    def _get_bg(self, theme_id):
        if theme_id in self.bg_cache:
            return self.bg_cache[theme_id]

        t = THEMES[theme_id]
        bg = pygame.Surface((VIRTUAL_W, VIRTUAL_H))
        ca = t["cloth_a"]
        cb = t["cloth_b"]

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
                    if ((x // 16) + (y // 16)) % 2 == 0:
                        r, g, b = min(255, r + 4), min(255,
                                                       g + 8), min(255, b + 4)
                elif theme_id == 1:
                    lx = abs((x % 24) - 12)
                    ly = abs((y % 24) - 12)
                    if lx + ly == 12:
                        r, g, b = 152, 92, 34
                elif theme_id == 2:
                    if y < 145:
                        fade = y / 145.0
                        r = int(14 + fade * 26)
                        g = int(12 + fade * 10)
                        b = int(42 + fade * 40)
                    else:
                        r, g, b = 16, 14, 44
                elif theme_id == 3:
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

        if theme_id == 1:
            crown_pts = [(1, 0), (3, 0), (5, 0), (1, 1), (2, 1), (3, 1),
                         (4, 1), (5, 1), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2)]
            for ox, oy in ((10, 24), (VIRTUAL_W - 18, 24), (10, VIRTUAL_H - 18), (VIRTUAL_W - 18, VIRTUAL_H - 18)):
                for px, py in crown_pts:
                    bg.set_at((ox + px, oy + py), t["trim_mid"])
        elif theme_id == 2:
            rng = random.Random(80)
            for i in range(42):
                sx = rng.randint(8, VIRTUAL_W - 9)
                sy = rng.randint(8, 136)
                bg.set_at((sx, sy), (180, 245, 255) if i %
                          2 == 0 else (255, 140, 230))
            pygame.draw.line(bg, (255, 76, 196), (5, 145),
                             (VIRTUAL_W - 6, 145))
            for gy in (152, 162, 175, 192, 214):
                pygame.draw.line(bg, (48, 148, 192), (5, gy),
                                 (VIRTUAL_W - 6, gy))
            for k in range(-7, 8):
                pygame.draw.line(bg, (48, 148, 192), (170 +
                                 k * 14, 145), (170 + k * 42, VIRTUAL_H - 5))

        pygame.draw.rect(
            bg, OUTLINE_COL, (2, 2, VIRTUAL_W - 4, VIRTUAL_H - 4), 1)
        pygame.draw.rect(bg, t["trim_mid"],
                         (3, 3, VIRTUAL_W - 6, VIRTUAL_H - 6), 1)
        pygame.draw.rect(bg, t["trim_dark"],
                         (4, 4, VIRTUAL_W - 8, VIRTUAL_H - 8), 1)
        for cx, cy in ((6, 6), (VIRTUAL_W - 8, 6), (6, VIRTUAL_H - 8), (VIRTUAL_W - 8, VIRTUAL_H - 8)):
            pygame.draw.rect(bg, t["trim_light"], (cx, cy, 2, 2))

        self.bg_cache[theme_id] = bg
        return bg

    def spawn_win_coins(self, count=22):
        for _ in range(count):
            self.coins.append(CoinParticle(
                random.randint(100, 232), random.randint(135, 165)))

    def spawn_click_sparks(self, x, y, count=10, color=CYAN_TEXT):
        for _ in range(count):
            self.sparks.append(SparkParticle(x, y, color))

    def spawn_float_text(self, x, y, text, color=GOLD_TEXT):
        self.floats.append(FloatText(x, y, text, color))

    def update_effects(self, dt):
        self.coins = [c for c in self.coins if c.update(dt)]
        self.sparks = [s for s in self.sparks if s.update(dt)]
        self.floats = [f for f in self.floats if f.update(dt)]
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
        return int(pos[0] * VIRTUAL_W / WINDOW_W), int(pos[1] * VIRTUAL_H / WINDOW_H)

    def draw_text(self, text, x, y, font=None, color=WHITE, shadow=True, center=False, right=False, vcenter=False):
        if font is None:
            font = self.font_md
        surf = font.render(text, color, shadow=shadow)
        w, h = font.size(text)

        dx = int(round(x - w / 2.0)) if center else (int(round(x - w))
                                                     if right else int(round(x)))
        dy = int(round(y - h / 2.0)) if vcenter else int(round(y))
        self.canvas.blit(surf, (dx, dy))
        return float(w)

    def draw_panel(self, rect, fill_col, border_light, border_dark):
        pygame.draw.rect(self.canvas, fill_col, rect)
        pygame.draw.rect(self.canvas, OUTLINE_COL, rect, 1)
        inner = rect.inflate(-2, -2)
        pygame.draw.line(self.canvas, border_light,
                         inner.topleft, inner.topright)
        pygame.draw.line(self.canvas, border_light,
                         inner.topleft, inner.bottomleft)
        pygame.draw.line(self.canvas, border_dark,
                         inner.bottomleft, inner.bottomright)
        pygame.draw.line(self.canvas, border_dark,
                         inner.topright, inner.bottomright)

    def draw_button(self, rect, label, mouse_pos, mouse_down, theme_id, accent=False, disabled=False, font=None):
        t = THEMES[theme_id]
        hovered = rect.collidepoint(mouse_pos) and not disabled
        pressed = hovered and mouse_down

        base = t["btn_accent"] if accent else t["btn_bg"]
        if disabled:
            base = (48, 48, 56)
        elif hovered:
            base = tuple(min(255, c + 24) for c in base)

        r = rect.move(0, 1) if pressed else rect
        top_c = (84, 86, 98) if disabled else (
            t["trim_mid"] if accent else (140, 146, 166))
        bot_c = tuple(max(0, c - 28) for c in base)
        self.draw_panel(r, base, top_c, bot_c)

        if label:
            txt_col = GRAY if disabled else (CREAM if accent else WHITE)
            f = font or (self.font_sm if r.h <= 16 else self.font_md)
            self.draw_text(label, r.x + r.w / 2.0, r.y + r.h / 2.0,
                           font=f, color=txt_col, center=True, vcenter=True)

    def _draw_particles_canvas(self):
        for s in self.sparks:
            pygame.draw.rect(self.canvas, s.color,
                             (int(s.x), int(s.y), s.size, s.size))
        for c in self.coins:
            self.canvas.blit(self.coin_frames[int(
                c.frame) % 6], (int(c.x) - 8, int(c.y) - 8))
        for f in self.floats:
            self.draw_text(f.text, f.x, f.y, font=self.font_md,
                           color=f.color, center=True, vcenter=True)

    def begin_frame(self, theme_id):
        self.last_theme_id = theme_id
        self.canvas.blit(self._get_bg(theme_id), (0, 0))
        if theme_id == 1:
            for p in self.ambient:
                col = GOLD_TEXT if p[3] == 0 else (255, 192, 72)
                sz = 2 if p[3] == 0 else 1
                pygame.draw.rect(self.canvas, col,
                                 (int(p[0]), int(p[1]), sz, sz))
        elif theme_id == 3:
            for p in self.ambient:
                col = CYAN_TEXT if p[3] == 0 else (116, 255, 196)
                sz = 2 if p[3] == 0 else 1
                pygame.draw.rect(self.canvas, col,
                                 (int(p[0]), int(p[1]), sz, sz))

    def end_frame(self):
        self._draw_particles_canvas()
        pygame.transform.scale(self.canvas, (WINDOW_W, WINDOW_H), self.screen)
        pygame.display.flip()

    # --- Экраны ---

    def _draw_session_summary(self, state, mouse_pos, mouse_down):
        t = THEMES[state["theme_id"]]
        summary = state["session_summary"]

        dim = pygame.Surface((VIRTUAL_W, VIRTUAL_H), pygame.SRCALPHA)
        dim.fill((8, 6, 14, 185))
        self.canvas.blit(dim, (0, 0))

        modal = pygame.Rect(48, 44, 244, 152)
        self.draw_panel(modal, t["wood_mid"], t["trim_light"], t["wood_dark"])
        pygame.draw.rect(self.canvas, (22, 18, 28), (54, 50, 232, 140))
        pygame.draw.rect(self.canvas, t["trim_mid"], (54, 50, 232, 140), 1)

        hdr = pygame.Rect(58, 54, 224, 20)
        self.draw_panel(hdr, t["marquee"], t["trim_light"], t["trim_dark"])
        self.draw_text("ИТОГИ ИГРОВОЙ СЕССИИ", 170, 64, font=self.font_md,
                       color=GOLD_TEXT, center=True, vcenter=True)

        won = summary["won"]
        lost = summary["lost"]
        net = won - lost
        mine_ses = summary["mine"]

        self.draw_text("ВЫИГРАНО:", 66, 86, font=self.font_sm,
                       color=CREAM, vcenter=True)
        self.draw_text(fmt_money(won), 274, 86, font=self.font_sm,
                       color=GREEN_TEXT, right=True, vcenter=True)

        self.draw_text("ПРОИГРАНО:", 66, 102, font=self.font_sm,
                       color=CREAM, vcenter=True)
        self.draw_text(fmt_money(lost), 274, 102, font=self.font_sm,
                       color=RED_TEXT, right=True, vcenter=True)

        pygame.draw.line(self.canvas, t["trim_dark"], (64, 113), (276, 113))

        if net > 0:
            net_str, net_col = f"+{fmt_money(net)}", GREEN_TEXT
        elif net < 0:
            net_str, net_col = fmt_money(net), RED_TEXT
        else:
            net_str, net_col = "$0", WHITE
        self.draw_text("ИТОГ:", 66, 124, font=self.font_md,
                       color=GOLD_TEXT, vcenter=True)
        self.draw_text(net_str, 274, 124, font=self.font_md,
                       color=net_col, right=True, vcenter=True)

        pygame.draw.line(self.canvas, t["trim_dark"], (64, 136), (276, 136))

        self.draw_text("НА ШАХТЕ:", 66, 149, font=self.font_sm,
                       color=CYAN_TEXT, vcenter=True)
        self.draw_text(fmt_money(mine_ses), 274, 149, font=self.font_sm,
                       color=CYAN_TEXT, right=True, vcenter=True)

        self.draw_button(MENU_BTNS["summary_ok"], "ОК", mouse_pos,
                         mouse_down, state["theme_id"], accent=True)

    def draw_menu(self, state, mouse_pos, mouse_down):
        t = THEMES[state["theme_id"]]
        anim_t = state["anim_t"]
        sym_frame = int(anim_t * 6.0) % 4
        coin_frame = int(anim_t * 10.0) % 6
        has_modal = state["session_summary"] is not None
        ui_pos = (-1, -1) if has_modal else mouse_pos
        ui_down = False if has_modal else mouse_down

        banner = pygame.Rect(42, 16, 256, 48)
        self.draw_panel(banner, t["wood_mid"], t["trim_light"], t["wood_dark"])
        pygame.draw.rect(self.canvas, t["marquee"], (48, 22, 244, 36))
        pygame.draw.rect(self.canvas, OUTLINE_COL, (48, 22, 244, 36), 1)

        phase = int(anim_t * 4.0) % 2
        for i in range(13):
            bx = 54 + i * 19
            col_top = t["bulb_a"] if (i + phase) % 2 == 0 else t["bulb_b"]
            col_bot = t["bulb_b"] if (i + phase) % 2 == 0 else t["bulb_a"]
            pygame.draw.rect(self.canvas, col_top, (bx, 18, 3, 2))
            pygame.draw.rect(self.canvas, col_bot, (bx, 60, 3, 2))

        self.canvas.blit(self.symbol_frames[5][sym_frame], (52, 24))
        self.canvas.blit(self.symbol_frames[4][sym_frame], (256, 24))

        self.draw_text("ОДНОРУКИЙ БАНДИТ", 170, 33, font=self.font_xl,
                       color=GOLD_TEXT, center=True, vcenter=True)
        self.draw_text("ШКОЛЬНЫЙ ПРОЕКТ", 170, 49, font=self.font_sm,
                       color=CREAM, center=True, vcenter=True)

        disp_bal = int(round(state["menu_display_bal"]))
        rolling = disp_bal != state["balance"]
        bal_str = f"БАЛАНС: {fmt_money(disp_bal)}"
        bal_w = self.font_md.size(bal_str)[0]
        start_x = int(170 - (bal_w + 20) / 2)
        self.canvas.blit(self.coin_frames[coin_frame], (start_x, 69))
        self.draw_text(bal_str, start_x + 20, 77, font=self.font_md,
                       color=GOLD_TEXT if rolling else WHITE, vcenter=True)

        self.draw_button(MENU_BTNS["play"], "ИГРАТЬ",
                         ui_pos, ui_down, state["theme_id"], accent=True)
        self.draw_button(MENU_BTNS["clicker"], "ЗАРАБОТОК",
                         ui_pos, ui_down, state["theme_id"])
        self.draw_button(MENU_BTNS["settings"], "НАСТРОЙКИ",
                         ui_pos, ui_down, state["theme_id"])
        self.draw_button(MENU_BTNS["exit"], "ВЫХОД",
                         ui_pos, ui_down, state["theme_id"])

        theme_name = THEMES[state["theme_id"]]["name"]
        self.draw_text(f"ЗАЛ: {theme_name}", 170, 203, font=self.font_sm,
                       color=t["trim_light"], center=True, vcenter=True)
        self.draw_text("ПРОБЕЛ - БЫСТРЫЙ ВХОД В ИГРУ", 170, 214,
                       font=self.font_xs, color=GRAY, center=True, vcenter=True)
        self.draw_text("By Daniel", 9, 227, font=self.font_xs,
                       color=GRAY, vcenter=True)
        self.draw_text("Стиль сделан с помощью ИИ", 331, 227,
                       font=self.font_xs, color=GRAY, right=True, vcenter=True)

        if has_modal:
            self._draw_session_summary(state, mouse_pos, mouse_down)

    def _draw_hall_decor(self, theme_id, anim_t, win_flash):
        t = THEMES[theme_id]
        if theme_id == 1:
            for cx in (22, 296):
                pygame.draw.rect(
                    self.canvas, t["wood_dark"], (cx - 2, 30, 20, 6))
                pygame.draw.rect(
                    self.canvas, t["trim_mid"], (cx - 1, 31, 18, 4))
                pygame.draw.rect(
                    self.canvas, t["trim_light"], (cx - 1, 31, 18, 1))
                pygame.draw.rect(
                    self.canvas, t["trim_dark"], (cx + 2, 36, 12, 142))
                pygame.draw.rect(
                    self.canvas, t["trim_mid"], (cx + 4, 36, 8, 142))
                pygame.draw.line(
                    self.canvas, t["trim_light"], (cx + 6, 36), (cx + 6, 177))
                pygame.draw.line(
                    self.canvas, t["trim_light"], (cx + 9, 36), (cx + 9, 177))
                pygame.draw.rect(
                    self.canvas, t["wood_dark"], (cx - 2, 178, 20, 7))
                pygame.draw.rect(
                    self.canvas, t["trim_mid"], (cx - 1, 179, 18, 5))
            for cx in (56, 228):
                pygame.draw.polygon(self.canvas, OUTLINE_COL, [
                                    (cx, 22), (cx + 3, 15), (cx + 8, 19), (cx + 13, 15), (cx + 16, 22)])
                pygame.draw.polygon(self.canvas, t["trim_mid"], [
                                    (cx + 1, 21), (cx + 3, 17), (cx + 8, 20), (cx + 13, 17), (cx + 15, 21)])
                pygame.draw.rect(self.canvas, (232, 36, 68),
                                 (cx + 7, 19, 3, 2))
        elif theme_id == 2:
            pulse = 12 if (int(anim_t * 6) % 2 == 0 or win_flash > 0) else 0
            cyan_tube = (min(255, 64 + pulse), min(255, 226 + pulse), 255)
            mag_tube = (255, min(255, 68 + pulse), min(255, 196 + pulse))
            for lx in (40, 296):
                pygame.draw.rect(self.canvas, OUTLINE_COL,
                                 (lx - 1, 32, 9, 146))
                pygame.draw.rect(self.canvas, cyan_tube, (lx, 34, 3, 142))
                pygame.draw.rect(self.canvas, mag_tube, (lx + 4, 34, 3, 142))
            for sx, dir_x in ((58, 1), (242, -1)):
                pygame.draw.line(self.canvas, cyan_tube,
                                 (sx, 24), (sx - 4 * dir_x, 30), 2)
                pygame.draw.line(self.canvas, mag_tube,
                                 (sx - 4 * dir_x, 30), (sx, 36), 2)
        elif theme_id == 3:
            for px in (24, 298):
                pygame.draw.rect(self.canvas, OUTLINE_COL, (px, 44, 18, 124))
                pygame.draw.rect(
                    self.canvas, t["wood_mid"], (px + 1, 45, 16, 122))
                pygame.draw.rect(
                    self.canvas, t["trim_light"], (px + 2, 46, 14, 120), 1)
                self.canvas.blit(self.symbol_icons_16[4], (px + 1, 68))
                self.canvas.blit(self.symbol_icons_16[4], (px + 1, 118))
            self.canvas.blit(self.symbol_icons_16[4], (58, 18))
            self.canvas.blit(self.symbol_icons_16[4], (226, 18))

    def _draw_machine_slots(self, state, anim_t, sym_frame, win_flash):
        for r_idx in range(3):
            rx = REEL_X[r_idx]
            reel_rect = pygame.Rect(rx, REEL_Y, REEL_W, REEL_H)
            pygame.draw.rect(self.canvas, (238, 234, 222), reel_rect)
            pygame.draw.rect(self.canvas, OUTLINE_COL, reel_rect, 1)

            self.canvas.set_clip(reel_rect.inflate(-2, -2))
            strip = state["strips"][r_idx]
            strip_len = len(strip)
            scroll_px = state["offsets"][r_idx]
            bounce_px = state["bounces"][r_idx]
            base_cell = int(scroll_px // CELL_H)
            sub_px = scroll_px % CELL_H

            for rel in range(-2, 3):
                sym_idx = strip[(base_cell + rel) % strip_len]
                fr_idx = 0 if state["reel_spinning"][r_idx] else sym_frame
                spr = self.symbol_frames[sym_idx][fr_idx]
                draw_y = int(PAYLINE_Y - 16 - rel *
                             CELL_H + sub_px + bounce_px)
                self.canvas.blit(spr, (rx + (REEL_W - 32) // 2, draw_y))

            self.canvas.blit(self.reel_shade, (rx, REEL_Y))
            self.canvas.set_clip(None)

        line_col = GOLD_TEXT if (win_flash > 0 and int(
            anim_t * 14) % 2 == 0) else (216, 36, 48)
        pygame.draw.polygon(self.canvas, line_col, [
                            (64, PAYLINE_Y - 3), (71, PAYLINE_Y), (64, PAYLINE_Y + 3)])
        pygame.draw.polygon(self.canvas, line_col, [
                            (236, PAYLINE_Y - 3), (229, PAYLINE_Y), (236, PAYLINE_Y + 3)])
        for lx in range(74, 226, 4):
            pygame.draw.line(self.canvas, line_col,
                             (lx, PAYLINE_Y), (lx + 1, PAYLINE_Y))

    def _draw_machine_carousel(self, state, t, anim_t, win_flash):
        cx, cy = 150, 106
        ring = state["carousel_ring"]
        ptr = int(round(state["offsets"][0] / CELL_H)) % 12
        active_arc = {(ptr - 1) % 12, ptr, (ptr + 1) % 12}

        pygame.draw.circle(self.canvas, OUTLINE_COL, (cx, cy), 48)
        pygame.draw.circle(self.canvas, t["wood_dark"], (cx, cy), 47)
        pygame.draw.circle(self.canvas, t["trim_mid"], (cx, cy), 47, 1)
        pygame.draw.circle(self.canvas, (230, 224, 210), (cx, cy), 44, 18)

        spin_deg = (state["offsets"][0] * 0.9) + \
            (anim_t * 18.0 if not state["spinning"] else 0.0)
        for s_i in range(6):
            ang = math.radians(spin_deg + s_i * 60.0)
            pygame.draw.line(self.canvas, t["trim_dark"], (cx, cy), (int(
                cx + math.cos(ang) * 24), int(cy + math.sin(ang) * 24)), 2)

        for k in range(12):
            ang = math.radians(-90.0 + k * 30.0)
            sx = int(cx + math.cos(ang) * 35)
            sy = int(cy + math.sin(ang) * 35)
            is_center = k == ptr
            is_arc = (k in active_arc) and (not state["reel_spinning"][0])
            if is_center or is_arc:
                glow = GOLD_TEXT if (
                    is_center or win_flash > 0) else t["bulb_a"]
                pygame.draw.circle(self.canvas, OUTLINE_COL, (sx, sy), 11)
                pygame.draw.circle(self.canvas, glow, (sx, sy), 10, 2)
            self.canvas.blit(self.symbol_icons_16[ring[k]], (sx - 8, sy - 8))

        pygame.draw.circle(self.canvas, OUTLINE_COL, (cx, cy), 17)
        pygame.draw.circle(self.canvas, t["marquee"], (cx, cy), 15)
        pygame.draw.circle(self.canvas, t["trim_light"], (cx, cy), 15, 1)
        p_ang = math.radians(-90.0 + (state["offsets"][0] / CELL_H) * 30.0)
        ax, ay = int(cx + math.cos(p_ang) * 22), int(cy + math.sin(p_ang) * 22)
        pygame.draw.line(self.canvas, OUTLINE_COL, (cx, cy), (ax, ay), 4)
        pygame.draw.line(self.canvas, GOLD_TEXT, (cx, cy), (ax, ay), 2)
        pygame.draw.circle(self.canvas, t["trim_light"], (cx, cy), 4)

    def _draw_machine_matrix(self, state, t, anim_t, sym_frame, win_flash):
        row_ys = (58, 90, 122)
        for r_idx in range(3):
            ry = row_ys[r_idx]
            row_rect = pygame.Rect(73, ry, 154, 30)
            pygame.draw.rect(self.canvas, (238, 234, 222), row_rect)
            pygame.draw.rect(self.canvas, OUTLINE_COL, row_rect, 1)
            self.canvas.set_clip(row_rect.inflate(-2, -2))

            strip = state["strips"][r_idx]
            strip_len = len(strip)
            scroll_px = state["offsets"][r_idx]
            bounce_px = state["bounces"][r_idx]
            base_cell = int(scroll_px // CELL_H)
            sub_px = scroll_px % CELL_H
            dir_sign = -1 if r_idx == 1 else 1

            for rel in range(-3, 4):
                sym_idx = strip[(base_cell + rel) % strip_len]
                fr_idx = 0 if state["reel_spinning"][r_idx] else sym_frame
                spr = self.symbol_frames[sym_idx][fr_idx]
                draw_x = int(150 - 16 + dir_sign *
                             (-rel * CELL_H + sub_px + bounce_px))
                self.canvas.blit(spr, (draw_x, ry - 1))

            self.canvas.set_clip(None)

        laser_col = GOLD_TEXT if (win_flash > 0 and int(
            anim_t * 14) % 2 == 0) else t["bulb_a"]
        pygame.draw.polygon(self.canvas, laser_col, [
                            (146, 52), (154, 52), (150, 58)])
        pygame.draw.polygon(self.canvas, laser_col, [
                            (146, 160), (154, 160), (150, 154)])
        for ly in range(58, 154, 4):
            pygame.draw.line(self.canvas, laser_col, (150, ly), (150, ly + 2))

    def _draw_machine_wheel(self, state, t, anim_t, win_flash):
        cx, cy = 150, 108
        rings = state["wheel_rings"]
        radii = (40, 26, 13)

        pygame.draw.circle(self.canvas, OUTLINE_COL, (cx, cy), 49)
        pygame.draw.circle(self.canvas, t["wood_dark"], (cx, cy), 48)

        for r_idx in range(3):
            ring = rings[r_idx]
            r_len = len(ring)
            rad = radii[r_idx]
            dir_sign = -1.0 if r_idx == 1 else 1.0
            slot_pos = state["offsets"][r_idx] / \
                CELL_H + state["bounces"][r_idx] / 20.0

            ring_bg = (232, 228, 218) if r_idx % 2 == 0 else (208, 214, 226)
            pygame.draw.circle(self.canvas, OUTLINE_COL, (cx, cy), rad + 8)
            pygame.draw.circle(self.canvas, ring_bg, (cx, cy), rad + 7)
            pygame.draw.circle(
                self.canvas, t["trim_mid"], (cx, cy), rad + 7, 1)

            for k in range(r_len):
                ang = math.radians(-90.0 + dir_sign *
                                   (k - slot_pos) * (360.0 / r_len))
                sx = int(cx + math.cos(ang) * rad)
                sy = int(cy + math.sin(ang) * rad)
                self.canvas.blit(
                    self.symbol_icons_16[ring[k]], (sx - 8, sy - 8))

        pygame.draw.circle(self.canvas, OUTLINE_COL, (cx, cy), 6)
        pygame.draw.circle(self.canvas, t["marquee"], (cx, cy), 5)

        ptr_col = GOLD_TEXT if (win_flash > 0 and int(
            anim_t * 14) % 2 == 0) else t["trim_light"]
        pygame.draw.rect(self.canvas, OUTLINE_COL, (140, 56, 20, 48), 2)
        pygame.draw.rect(self.canvas, ptr_col, (141, 57, 18, 46), 1)
        pygame.draw.polygon(self.canvas, ptr_col, [
                            (145, 52), (155, 52), (150, 58)])

    def _draw_combo_toast(self, state, t, sym_frame):
        toast_t = state["combo_toast_t"]
        if toast_t <= 0.0:
            return

        total = state["combo_toast_max"]
        elapsed = total - toast_t
        prog = elapsed / \
            0.22 if elapsed < 0.22 else (
                toast_t / 0.25 if toast_t < 0.25 else 1.0)
        ease = 1.0 - (1.0 - prog) * (1.0 - prog)

        box_w, box_h = 210, 44
        box_x = 164 - box_w // 2
        box_y = int(round(-box_h - 4 + (3 - (-box_h - 4)) * ease))

        rect = pygame.Rect(box_x, box_y, box_w, box_h)
        is_win = state["combo_toast_win"]
        self.draw_panel(rect, t["marquee"] if is_win else t["wood_dark"],
                        GOLD_TEXT if is_win else t["trim_light"], t["trim_dark"] if is_win else OUTLINE_COL)
        pygame.draw.rect(self.canvas, (22, 18, 28), rect.inflate(-4, -4))

        syms = state["combo_toast_syms"]
        fr_idx = sym_frame if is_win else 0
        for i in range(3):
            cx = (164 - 64) + i * 64
            cy = box_y + box_h // 2
            slot_r = pygame.Rect(cx - 18, cy - 18, 36, 36)
            pygame.draw.rect(self.canvas, (34, 28, 44), slot_r)
            pygame.draw.rect(
                self.canvas, t["trim_mid"] if is_win else t["trim_dark"], slot_r, 1)
            self.canvas.blit(
                self.symbol_frames[syms[i]][fr_idx], (cx - 16, cy - 16))

    def draw_game(self, state, mouse_pos, mouse_down):
        t = THEMES[state["theme_id"]]
        anim_t = state["anim_t"]
        sym_frame = int(anim_t * 6.0) % 4
        win_flash = state["win_flash"]
        m_type = state["machine_type"]
        multi_unlocked = sum(1 for u in state["unlocked_themes"] if u) > 1

        self._draw_hall_decor(state["theme_id"], anim_t, win_flash)

        self.draw_button(GAME_BTNS["menu"], "МЕНЮ",
                         mouse_pos, mouse_down, state["theme_id"])
        self.draw_button(GAME_BTNS["mode_prev"], "<", mouse_pos, mouse_down,
                         state["theme_id"], disabled=not multi_unlocked or state["spinning"])
        mode_pill = pygame.Rect(80, 5, 168, 15)
        self.draw_panel(mode_pill, t["wood_dark"], t["trim_mid"], OUTLINE_COL)
        mode_txt = MACHINE_NAMES[m_type] if multi_unlocked else "СЛОТЫ 3X3 [ЗАЛЫ]"
        self.draw_text(mode_txt, 164, 12.5, font=self.font_xs,
                       color=GOLD_TEXT if multi_unlocked else GRAY, center=True, vcenter=True)
        self.draw_button(GAME_BTNS["mode_next"], ">", mouse_pos, mouse_down,
                         state["theme_id"], disabled=not multi_unlocked or state["spinning"])
        self.draw_button(GAME_BTNS["help"], "ВЫПЛАТЫ", mouse_pos,
                         mouse_down, state["theme_id"], accent=True)

        cab = pygame.Rect(56, 22, 188, 164)
        self.draw_panel(cab, t["wood_mid"], t["wood_light"], t["wood_dark"])
        for gy in range(28, 182, 8):
            pygame.draw.line(self.canvas, t["wood_dark"], (60, gy), (239, gy))

        pygame.draw.rect(self.canvas, t["trim_mid"], (59, 25, 182, 158), 1)
        for rx, ry in ((62, 28), (237, 28), (62, 179), (237, 179), (62, 104), (237, 104)):
            pygame.draw.circle(self.canvas, OUTLINE_COL, (rx, ry), 2)
            pygame.draw.circle(self.canvas, t["trim_light"], (rx, ry), 1)

        marquee = pygame.Rect(68, 28, 164, 22)
        self.draw_panel(marquee, t["marquee"], t["trim_light"], t["trim_dark"])
        phase = int(anim_t * (12.0 if win_flash > 0 else 3.5)) % 2
        for i in range(9):
            bx = 75 + i * 18
            col = t["bulb_a"] if (i + phase) % 2 == 0 else t["bulb_b"]
            pygame.draw.rect(self.canvas, OUTLINE_COL, (bx - 1, 30, 5, 4))
            pygame.draw.rect(self.canvas, col, (bx, 31, 3, 2))
        self.draw_text(t["name"], 150, 41, font=self.font_sm,
                       color=GOLD_TEXT, center=True, vcenter=True)

        bezel = pygame.Rect(68, 54, 164, 104)
        self.draw_panel(bezel, (28, 22, 32), t["trim_dark"], t["trim_light"])
        if m_type == 0:
            self._draw_machine_slots(state, anim_t, sym_frame, win_flash)
        elif m_type == 1:
            self._draw_machine_carousel(state, t, anim_t, win_flash)
        elif m_type == 2:
            self._draw_machine_matrix(state, t, anim_t, sym_frame, win_flash)
        else:
            self._draw_machine_wheel(state, t, anim_t, win_flash)

        status_rect = pygame.Rect(68, 162, 164, 18)
        self.draw_panel(status_rect, (22, 18, 28),
                        t["wood_dark"], t["trim_dark"])
        st_col = GOLD_TEXT if win_flash > 0 else (
            RED_TEXT if state["status_bad"] else CREAM)
        self.draw_text(state["status_text"], 150, 171,
                       font=self.font_sm, color=st_col, center=True, vcenter=True)

        self._draw_lever(state["lever_pull"], state["theme_id"], mouse_pos)

        bot = pygame.Rect(6, 190, 328, 44)
        self.draw_panel(bot, t["wood_dark"], t["trim_mid"], OUTLINE_COL)

        self.canvas.blit(self.chip_img, (12, 196))
        bal_num = int("".join(state["bal_digits"]))
        self.draw_text(f"БАЛАНС: {fmt_money(bal_num)}", 48,
                       202, font=self.font_md, color=WHITE, vcenter=True)

        net = state["session_won"] - state["session_lost"]
        if net > 0:
            net_str, net_col = f"ИТОГ: +{fmt_money(net)}", GREEN_TEXT
        elif net < 0:
            net_str, net_col = f"ИТОГ: {fmt_money(net)}", RED_TEXT
        else:
            net_str, net_col = "ИТОГ: $0", GRAY
        self.draw_text(net_str, 48, 218, font=self.font_sm,
                       color=net_col, vcenter=True)

        self.draw_text(f"СТАВКА: {fmt_money(state['bet'])}", 265, 200,
                       font=self.font_sm, color=GOLD_TEXT, center=True, vcenter=True)
        can_spin = not state["spinning"]
        self.draw_button(GAME_BTNS["bet_minus"], "-", mouse_pos,
                         mouse_down, state["theme_id"], disabled=not can_spin)
        self.draw_button(GAME_BTNS["bet_plus"], "+", mouse_pos,
                         mouse_down, state["theme_id"], disabled=not can_spin)
        self.draw_button(GAME_BTNS["bet_max"], "MAX", mouse_pos, mouse_down,
                         state["theme_id"], accent=True, disabled=not can_spin)

        self._draw_combo_toast(state, t, sym_frame)

    def _draw_lever(self, pull, theme_id, mouse_pos):
        t = THEMES[theme_id]
        px, py = LEVER_PIVOT

        mount = pygame.Rect(243, 102, 14, 24)
        self.draw_panel(mount, t["trim_dark"], t["trim_light"], OUTLINE_COL)

        knob_y = int(LEVER_TOP_Y + pull * (LEVER_BOT_Y - LEVER_TOP_Y))
        kx = LEVER_KNOB_X + int(math.sin(pull * math.pi) * 6)

        pygame.draw.line(self.canvas, OUTLINE_COL, (px, py), (kx, knob_y), 6)
        pygame.draw.line(self.canvas, (176, 184, 200),
                         (px, py), (kx, knob_y), 4)
        pygame.draw.line(self.canvas, WHITE, (px - 1, py - 1),
                         (kx - 1, knob_y - 1), 1)

        ball_col = (244, 68, 76) if LEVER_HITBOX.collidepoint(
            mouse_pos) else (216, 40, 52)
        pygame.draw.circle(self.canvas, OUTLINE_COL, (kx, knob_y), 10)
        pygame.draw.circle(self.canvas, (148, 22, 34), (kx, knob_y), 9)
        pygame.draw.circle(self.canvas, ball_col, (kx - 1, knob_y - 1), 7)
        pygame.draw.circle(self.canvas, (255, 196, 196),
                           (kx - 3, knob_y - 3), 2)

        self.draw_text("РЫЧАГ", 274, 166, font=self.font_xs,
                       color=CREAM, center=True, vcenter=True)

    def draw_clicker(self, state, mouse_pos, mouse_down):
        t = THEMES[state["theme_id"]]
        anim_t = state["anim_t"]
        sym_frame = int(anim_t * 6.0) % 4
        coin_frame = int(anim_t * 10.0) % 6

        self.draw_button(CLICKER_BTNS["menu"], "МЕНЮ",
                         mouse_pos, mouse_down, state["theme_id"])

        bal_box = pygame.Rect(184, 5, 148, 16)
        self.draw_panel(bal_box, t["wood_dark"], t["trim_mid"], OUTLINE_COL)
        self.canvas.blit(self.coin_frames[coin_frame], (188, 5))
        self.draw_text(fmt_money(
            state["balance"]), 326, 13, font=self.font_sm, color=GOLD_TEXT, right=True, vcenter=True)

        self.draw_text("ДОБЫЧА КРИСТАЛЛОВ", 170, 29, font=self.font_lg,
                       color=CYAN_TEXT, center=True, vcenter=True)
        self.draw_text(f"КЛИК ПО АЛМАЗУ: +{fmt_money(state['click_power'])}",
                       170, 43, font=self.font_sm, color=CREAM, center=True, vcenter=True)

        pygame.draw.ellipse(self.canvas, OUTLINE_COL, (66, 152, 80, 16))
        pygame.draw.ellipse(self.canvas, t["trim_dark"], (70, 154, 72, 12))
        pygame.draw.ellipse(self.canvas, t["trim_mid"], (76, 156, 60, 8))

        bob_y = math.sin(anim_t * 3.2) * 3.5
        sq = state["clicker_squash"]
        w = int(84 * (1.0 + sq * 0.22))
        h = int(84 * (1.0 - sq * 0.22))
        scaled_dia = pygame.transform.scale(
            self.symbol_frames[4][sym_frame], (w, h))
        self.canvas.blit(scaled_dia, (106 - w // 2, int(112 + bob_y) - h // 2))

        if state["auto_mine"]:
            prog = min(1.0, state["auto_timer"] /
                       max(0.05, state["auto_interval"]))
            angle = (8.0 - (prog / 0.72) * 48.0) if prog < 0.72 else (-40.0 +
                                                                      ((prog - 0.72) / 0.28) * 66.0)
            rot_pick = pygame.transform.rotate(self.pickaxe_img, angle)
            self.canvas.blit(rot_pick, rot_pick.get_rect(center=(152, 98)))

        shop_box = pygame.Rect(194, 52, 138, 132)
        self.draw_panel(shop_box, (22, 20, 30), t["trim_mid"], t["wood_dark"])

        r_auto = CLICKER_BTNS["buy_auto"]
        if not state["auto_mine"]:
            can_auto = state["balance"] >= state["auto_mine_price"]
            self.draw_button(r_auto, "", mouse_pos, mouse_down,
                             state["theme_id"], accent=can_auto)
            self.draw_text("АВТО-ШАХТА", r_auto.centerx, r_auto.y + 11,
                           font=self.font_xs, color=WHITE, center=True, vcenter=True)
            self.draw_text(f"КУПИТЬ: {fmt_money(state['auto_mine_price'])}", r_auto.centerx, r_auto.y +
                           25, font=self.font_xs, color=GOLD_TEXT if can_auto else RED_TEXT, center=True, vcenter=True)
        else:
            self.draw_panel(r_auto, (28, 64, 44), GREEN_TEXT, OUTLINE_COL)
            self.draw_text("АВТО-ШАХТА: ВКЛ", r_auto.centerx, r_auto.y + 11,
                           font=self.font_xs, color=GREEN_TEXT, center=True, vcenter=True)
            self.draw_text(f"+${state['click_power']} / {state['auto_interval']:.2f}с", r_auto.centerx,
                           r_auto.y + 25, font=self.font_xs, color=CREAM, center=True, vcenter=True)

        r_pwr = CLICKER_BTNS["up_power"]
        if state["power_maxed"]:
            self.draw_button(r_pwr, "", mouse_pos, mouse_down,
                             state["theme_id"], disabled=True)
            self.draw_text("СИЛА УДАРА", r_pwr.centerx, r_pwr.y + 11,
                           font=self.font_xs, color=GREEN_TEXT, center=True, vcenter=True)
            self.draw_text(f"МАКС. (+${state['click_power']})", r_pwr.centerx, r_pwr.y +
                           26, font=self.font_xs, color=GOLD_TEXT, center=True, vcenter=True)
        else:
            can_pwr = state["balance"] >= state["power_cost"]
            self.draw_button(r_pwr, "", mouse_pos, mouse_down,
                             state["theme_id"], accent=can_pwr)
            self.draw_text(f"СИЛА УДАРА ур.{state['power_lvl'] + 1}", r_pwr.centerx,
                           r_pwr.y + 11, font=self.font_xs, color=WHITE, center=True, vcenter=True)
            self.draw_text(f"${state['click_power']}->${state['next_power']} ({fmt_money(state['power_cost'])})", r_pwr.centerx,
                           r_pwr.y + 26, font=self.font_xs, color=GOLD_TEXT if can_pwr else RED_TEXT, center=True, vcenter=True)

        r_spd = CLICKER_BTNS["up_speed"]
        if not state["auto_mine"]:
            self.draw_button(r_spd, "", mouse_pos, mouse_down,
                             state["theme_id"], disabled=True)
            self.draw_text("СКОРОСТЬ КИРКИ", r_spd.centerx, r_spd.y + 11,
                           font=self.font_xs, color=GRAY, center=True, vcenter=True)
            self.draw_text("НУЖНА АВТО-ШАХТА", r_spd.centerx, r_spd.y +
                           26, font=self.font_xs, color=GRAY, center=True, vcenter=True)
        elif state["speed_maxed"]:
            self.draw_button(r_spd, "", mouse_pos, mouse_down,
                             state["theme_id"], disabled=True)
            self.draw_text("СКОРОСТЬ КИРКИ", r_spd.centerx, r_spd.y + 11,
                           font=self.font_xs, color=GREEN_TEXT, center=True, vcenter=True)
            self.draw_text(f"МАКС. ({state['auto_interval']:.2f}с)", r_spd.centerx,
                           r_spd.y + 26, font=self.font_xs, color=GOLD_TEXT, center=True, vcenter=True)
        else:
            can_spd = state["balance"] >= state["speed_cost"]
            self.draw_button(r_spd, "", mouse_pos, mouse_down,
                             state["theme_id"], accent=can_spd)
            self.draw_text(f"СКОРОСТЬ ур.{state['speed_lvl'] + 1}", r_spd.centerx,
                           r_spd.y + 11, font=self.font_xs, color=WHITE, center=True, vcenter=True)
            self.draw_text(f"{state['auto_interval']:.2f}->{state['next_speed']:.2f}с ({fmt_money(state['speed_cost'])})",
                           r_spd.centerx, r_spd.y + 26, font=self.font_xs, color=GOLD_TEXT if can_spd else RED_TEXT, center=True, vcenter=True)

        stat_box = pygame.Rect(12, 192, 316, 38)
        self.draw_panel(stat_box, t["wood_dark"], t["trim_mid"], OUTLINE_COL)
        self.draw_text(f"ДОБЫТО: {fmt_money(state['clicker_earned'])} | КЛИКОВ: {state['clicker_clicks']}",
                       170, 203, font=self.font_sm, color=GREEN_TEXT, center=True, vcenter=True)
        auto_line = f"КИРКА В МЕНЮ И СЛОТАХ (+${state['click_power']}/{state['auto_interval']:.2f}с)" if state[
            "auto_mine"] else "АВТО-ШАХТА ЗА $20,000 ДЛЯ ПАССИВНОГО ДОХОДА"
        self.draw_text(auto_line, 170, 219, font=self.font_xs,
                       color=GRAY, center=True, vcenter=True)

    def draw_settings(self, state, mouse_pos, mouse_down):
        self.draw_button(
            SETTINGS_BTNS["menu"], "МЕНЮ", mouse_pos, mouse_down, state["theme_id"])
        self.draw_text("ЗАЛЫ И НАСТРОЙКИ", 170, 12, font=self.font_md,
                       color=GOLD_TEXT, center=True, vcenter=True)
        self.draw_text(fmt_money(
            state["balance"]), 332, 12, font=self.font_sm, color=WHITE, right=True, vcenter=True)

        for idx, card in enumerate(SETTINGS_BTNS["cards"]):
            th = THEMES[idx]
            unlocked = state["unlocked_themes"][idx]
            selected = state["theme_id"] == idx

            bg_col = th["wood_mid"] if unlocked else (34, 34, 42)
            if card.collidepoint(mouse_pos):
                bg_col = tuple(min(255, c + 16) for c in bg_col)
            b_light = GOLD_TEXT if selected else (
                th["trim_mid"] if unlocked else (88, 92, 108))
            b_dark = th["wood_dark"] if unlocked else (20, 20, 26)
            self.draw_panel(card, bg_col, b_light, b_dark)

            sw_x, sw_y = card.x + 7, card.y + 7
            pygame.draw.rect(self.canvas, th["cloth_b"], (sw_x, sw_y, 28, 28))
            pygame.draw.rect(
                self.canvas, th["trim_mid"], (sw_x, sw_y, 28, 28), 1)
            if idx == 0:
                pygame.draw.rect(
                    self.canvas, th["wood_mid"], (sw_x + 5, sw_y + 5, 18, 18))
                pygame.draw.rect(
                    self.canvas, th["marquee"], (sw_x + 7, sw_y + 7, 14, 6))
                pygame.draw.circle(
                    self.canvas, th["trim_light"], (sw_x + 14, sw_y + 18), 2)
            elif idx == 1:
                pygame.draw.rect(
                    self.canvas, th["trim_mid"], (sw_x + 4, sw_y + 6, 3, 18))
                pygame.draw.rect(
                    self.canvas, th["trim_mid"], (sw_x + 21, sw_y + 6, 3, 18))
                pygame.draw.polygon(self.canvas, th["trim_light"], [
                                    (sw_x + 9, sw_y + 12), (sw_x + 14, sw_y + 6), (sw_x + 19, sw_y + 12)])
                pygame.draw.rect(self.canvas, (232, 36, 68),
                                 (sw_x + 13, sw_y + 10, 2, 2))
            elif idx == 2:
                pygame.draw.line(
                    self.canvas, th["bulb_b"], (sw_x + 1, sw_y + 16), (sw_x + 26, sw_y + 16))
                pygame.draw.line(
                    self.canvas, th["bulb_a"], (sw_x + 5, sw_y + 4), (sw_x + 5, sw_y + 24), 2)
                pygame.draw.line(
                    self.canvas, th["bulb_b"], (sw_x + 22, sw_y + 4), (sw_x + 22, sw_y + 24), 2)
            else:
                pygame.draw.rect(
                    self.canvas, th["wood_light"], (sw_x + 4, sw_y + 4, 20, 20), 1)
                self.canvas.blit(self.symbol_icons_16[4], (sw_x + 6, sw_y + 6))

            self.draw_text(th["name"], card.x + 41, card.y + 13, font=self.font_sm,
                           color=WHITE if unlocked else GRAY, vcenter=True)
            self.draw_text(th["tagline"], card.x + 41, card.y + 26, font=self.font_xs,
                           color=th["trim_light"] if unlocked else GRAY, vcenter=True)
            self.draw_text(f"Игра: {th['machine_name']}", card.x + 41, card.y + 39,
                           font=self.font_xs, color=CYAN_TEXT if unlocked else GRAY, vcenter=True)

            if selected:
                status, scol = "АКТИВЕН", GREEN_TEXT
            elif unlocked:
                status, scol = "ОТКРЫТО (ВЫБРАТЬ)", CREAM
            else:
                can_buy = state["balance"] >= th["price"]
                status = f"КУПИТЬ: {fmt_money(th['price'])}"
                scol = GOLD_TEXT if can_buy else RED_TEXT

            self.draw_text(status, card.x + 8, card.y + 58,
                           font=self.font_sm, color=scol, vcenter=True)

        snd_label = "ЗВУК: ВКЛ" if state["sound_on"] else "ЗВУК: ВЫКЛ"
        self.draw_button(SETTINGS_BTNS["sound"], snd_label, mouse_pos,
                         mouse_down, state["theme_id"], accent=state["sound_on"])
        self.draw_text(state["settings_msg"], 250, 209, font=self.font_sm,
                       color=state["settings_msg_col"], center=True, vcenter=True)

    def draw_help(self, state, mouse_pos, mouse_down):
        t = THEMES[state["theme_id"]]
        self.draw_button(HELP_BTNS["back"], "НАЗАД", mouse_pos,
                         mouse_down, state["theme_id"], accent=True)
        self.draw_text("ТАБЛИЦА ВЫПЛАТ", 184, 12, font=self.font_md,
                       color=GOLD_TEXT, center=True, vcenter=True)

        box = pygame.Rect(10, 26, 320, 206)
        self.draw_panel(box, (22, 20, 30), t["trim_mid"], t["wood_dark"])
        pygame.draw.line(self.canvas, t["trim_dark"], (170, 32), (170, 184))

        self.draw_text("3 ОДИНАКОВЫХ", 90, 36, font=self.font_sm,
                       color=GOLD_TEXT, center=True, vcenter=True)
        self.draw_text("2 ОДИНАКОВЫХ", 250, 36, font=self.font_sm,
                       color=CYAN_TEXT, center=True, vcenter=True)

        triples = [(5, "Корона", "x150"), (4, "Алмаз", "x75"), (3, "Клевер", "x35"),
                   (2, "Колокол", "x20"), (1, "Лимон", "x10"), (0, "Вишни", "x5")]
        for row_i, (sym_id, name, mult) in enumerate(triples):
            ry = 48 + row_i * 22
            ico = self.symbol_icons_16[sym_id]
            for k in range(3):
                self.canvas.blit(ico, (16 + k * 17, ry))
            self.draw_text(name, 70, ry + 8, font=self.font_xs,
                           color=WHITE, vcenter=True)
            self.draw_text(mult, 162, ry + 8, font=self.font_sm,
                           color=GOLD_TEXT, right=True, vcenter=True)

        doubles = [(5, "Короны", "x15"), (4, "Алмаза", "x8"), (3, "Клевера", "x4"),
                   (2, "Колокола", "x3"), (0, "Вишни", "x2"), (1, "Лимона", "x1")]
        for row_i, (sym_id, name, mult) in enumerate(doubles):
            ry = 48 + row_i * 22
            ico = self.symbol_icons_16[sym_id]
            for k in range(2):
                self.canvas.blit(ico, (178 + k * 17, ry))
            self.draw_text(name, 216, ry + 8, font=self.font_xs,
                           color=WHITE, vcenter=True)
            self.draw_text(mult, 322, ry + 8, font=self.font_sm,
                           color=CYAN_TEXT, right=True, vcenter=True)

        pygame.draw.line(self.canvas, t["trim_dark"], (18, 186), (322, 186))
        self.draw_text("ЛЮКС-БОНУС:", 20, 203, font=self.font_sm,
                       color=GOLD_TEXT, vcenter=True)
        self.canvas.blit(self.symbol_icons_16[5], (102, 195))
        self.draw_text("+", 122, 203, font=self.font_sm,
                       color=WHITE, vcenter=True)
        self.canvas.blit(self.symbol_icons_16[4], (132, 195))
        self.draw_text("ВМЕСТЕ НА ЛИНИИ: x2", 156, 203,
                       font=self.font_sm, color=GREEN_TEXT, vcenter=True)
        self.draw_text("СТАВКА ОТ $100 ДО MAX | ШАГ $100", 170, 220,
                       font=self.font_xs, color=GRAY, center=True, vcenter=True)
