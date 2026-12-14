import random
import sys
import pygame
import style

# запуск
pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()
clock = pygame.time.Clock()
gfx = style.StyleEngine()

# переменные
balance = 1200000
bal_digits = list(str(balance))
start_balance = 1200000
bet = 100
screen_mode = "MENU"
sound_on = True
theme_id = 0
machine_type = 0
unlocked_themes = [True, False, False, False]

# сессия
session_won = 0
session_lost = 0
session_mine = 0
session_summary = None

# баланс меню
menu_mine_buffer = 0
menu_payout_timer = 0.0
menu_display_bal = float(balance)

# настройки
settings_msg = "ВЫБЕРИТЕ СТИЛЬ ЗАЛА"
settings_msg_col = style.GRAY

# кликер
clicker_squash = 0.0
clicker_earned = 0
clicker_clicks = 0
auto_mine = False
auto_mine_price = 20000
auto_timer = 0.0
power_levels = [5, 15, 35, 75, 150]
power_lvl = 0
power_cost = 15000
click_power = 5
speed_levels = [1.0, 0.75, 0.5, 0.35, 0.2]
speed_lvl = 0
speed_cost = 25000
auto_interval = 1.0

# рычаг
lever_pull = 0.0
dragging_lever = False
lever_triggered = False

# ленты
base_cells = [0] * 8 + [1] * 8 + [2] * 6 + [3] * 4 + [4] * 2 + [5] * 2
strips = [random.sample(base_cells, len(base_cells)) for _ in range(3)]

# карусель
carousel_ring = [0, 1, 2, 3, 4, 5] * 2
wheel_rings = [
    [0, 1, 2, 3, 4, 5, 0, 1, 2, 3, 4, 5, 0, 1, 2],
    [0, 1, 2, 3, 4, 5, 0, 1, 2, 3],
    [0, 1, 2, 3, 4, 5],
]
for wr in wheel_rings:
    random.shuffle(wr)

# вращение
offsets = [0.0, 0.0, 0.0]
target_offsets = [0.0, 0.0, 0.0]
reel_spinning = [False, False, False]
bounces = [0.0, 0.0, 0.0]
bounce_vel = [0.0, 0.0, 0.0]
last_tick_cell = [0, 0, 0]
spinning = False
result_syms = [0, 1, 2]

# плашка комбо
combo_toast_t = 0.0
combo_toast_max = 2.4
combo_toast_syms = [0, 1, 2]
combo_toast_win = False

# статус
status_text = "ТЯНИ РЫЧАГ ИЛИ ПРОБЕЛ"
status_bad = False
win_flash = 0.0
anim_t = 0.0
running = True


# баланс
def fix_balance():
    global balance, bal_digits
    if balance < 0:
        balance = 0
    bal_digits = list(str(balance))


# ставка
def clamp_bet():
    global bet
    max_step = (balance // 100) * 100
    if max_step < 100:
        bet = 100
    else:
        if bet < 100:
            bet = 100
        elif bet > max_step:
            bet = max_step


# сброс буфера
def flush_menu_mine(instant=False):
    global balance, menu_mine_buffer, menu_payout_timer, menu_display_bal
    if menu_mine_buffer > 0:
        balance += menu_mine_buffer
        menu_mine_buffer = 0
        fix_balance()
    menu_payout_timer = 0.0
    if instant:
        menu_display_bal = float(balance)


# выход в меню
def exit_game_to_menu():
    global screen_mode, dragging_lever, combo_toast_t, session_summary
    global session_won, session_lost, session_mine, balance, menu_display_bal, menu_payout_timer

    if session_mine > 0:
        balance += session_mine
        fix_balance()
    menu_display_bal = float(balance)
    menu_payout_timer = 0.0

    screen_mode = "MENU"
    dragging_lever = False
    combo_toast_t = 0.0
    gfx.clear_effects()
    session_summary = {"won": session_won, "lost": session_lost, "mine": session_mine}
    session_won = 0
    session_lost = 0
    session_mine = 0
    gfx.play_sound("click", sound_on)


# смена режима
def switch_machine(step):
    global machine_type, offsets, bounces, bounce_vel, status_text, status_bad
    if spinning:
        return
    avail = [i for i, ok in enumerate(unlocked_themes) if ok]
    if len(avail) <= 1:
        status_text = "ОТКРОЙ ЗАЛЫ ДЛЯ НОВЫХ РУЛЕТОК"
        status_bad = True
        gfx.play_sound("tick", sound_on)
        return
    cur = avail.index(machine_type) if machine_type in avail else 0
    machine_type = avail[(cur + step) % len(avail)]
    offsets = [0.0, 0.0, 0.0]
    bounces = [0.0, 0.0, 0.0]
    bounce_vel = [0.0, 0.0, 0.0]
    status_bad = False
    status_text = f"РЕЖИМ: {style.MACHINE_NAMES[machine_type]}"
    gfx.play_sound("click", sound_on)


# шаг до цели
def calc_steps(ring, cur_idx, target_sym, min_steps):
    n = len(ring)
    pos = (cur_idx + min_steps) % n
    extra = 0
    while ring[(pos + extra) % n] != target_sym:
        extra += 1
    return min_steps + extra


# запуск крутки
def start_spin():
    global balance, spinning, status_text, status_bad, win_flash, combo_toast_t, session_lost
    if spinning:
        return
    if balance < bet:
        status_text = "МАЛО ДЕНЕГ! ИДИ В ЗАРАБОТОК"
        status_bad = True
        gfx.play_sound("tick", sound_on)
        return

    balance -= bet
    session_lost += bet
    fix_balance()
    spinning = True
    win_flash = 0.0
    combo_toast_t = 0.0
    status_bad = False
    status_text = "БАРАБАНЫ КРУТЯТСЯ..."
    gfx.play_sound("lever", sound_on)

    # случайный выбор
    picks = [
        random.randint(0, 5),
        random.randint(0, 5),
        random.randint(0, 5),
    ]
    result_syms[:] = picks

    if machine_type == 1:
        # карусель
        target_sec = random.randint(0, 11)
        cur_sec = int(round(offsets[0] / style.CELL_H)) % 12
        steps = 24 + (target_sec - (cur_sec + 24)) % 12

        for k in range(12):
            carousel_ring[k] = strips[0][(k * 2) % 30]
        carousel_ring[(target_sec - 1) % 12] = picks[0]
        carousel_ring[target_sec] = picks[1]
        carousel_ring[(target_sec + 1) % 12] = picks[2]

        for i in range(3):
            target_offsets[i] = offsets[i] + (steps + i * 4) * style.CELL_H
            reel_spinning[i] = True
            last_tick_cell[i] = int(offsets[i] // style.CELL_H)
    else:
        # барабаны / колесо
        rings = wheel_rings if machine_type == 3 else strips
        base_min = 20 if machine_type == 3 else 22
        step_inc = 12 if machine_type == 3 else 16

        for i in range(3):
            r_len = len(rings[i])
            cur_slot = int(round(offsets[i] / style.CELL_H)) % r_len
            steps = calc_steps(rings[i], cur_slot, picks[i], base_min + i * step_inc)
            target_offsets[i] = offsets[i] + steps * style.CELL_H
            reel_spinning[i] = True
            last_tick_cell[i] = int(offsets[i] // style.CELL_H)


# расчет комбо
def get_win_info(s0, s1, s2):
    if s0 == 5 and s1 == 5 and s2 == 5:
        return 150, "3 КОРОНЫ!"
    elif s0 == 4 and s1 == 4 and s2 == 4:
        return 75, "3 АЛМАЗА!"
    elif s0 == 3 and s1 == 3 and s2 == 3:
        return 35, "3 КЛЕВЕРА!"
    elif s0 == 2 and s1 == 2 and s2 == 2:
        return 20, "3 КОЛОКОЛА!"
    elif s0 == 1 and s1 == 1 and s2 == 1:
        return 10, "3 ЛИМОНА!"
    elif s0 == 0 and s1 == 0 and s2 == 0:
        return 5, "3 ВИШНИ!"
    elif (s0 == 5 and s1 == 5) or (s1 == 5 and s2 == 5):
        return 15, "2 КОРОНЫ!"
    elif (s0 == 4 and s1 == 4) or (s1 == 4 and s2 == 4):
        return 8, "2 АЛМАЗА!"
    elif (s0 == 3 and s1 == 3) or (s1 == 3 and s2 == 3):
        return 4, "2 КЛЕВЕРА!"
    elif (s0 == 2 and s1 == 2) or (s1 == 2 and s2 == 2):
        return 3, "2 КОЛОКОЛА!"
    elif (s0 == 0 and s1 == 0) or (s1 == 0 and s2 == 0):
        return 2, "2 ВИШНИ!"
    elif (s0 == 1 and s1 == 1) or (s1 == 1 and s2 == 1):
        return 1, "ВОЗВРАТ x1"
    else:
        if (s0 == 5 or s1 == 5 or s2 == 5) and (s0 == 4 or s1 == 4 or s2 == 4):
            return 2, "ЛЮКС-БОНУС!"
        else:
            return 0, ""


# проверка победы
def check_win():
    global balance, status_text, status_bad, win_flash
    global combo_toast_t, combo_toast_syms, combo_toast_win, session_won

    s0, s1, s2 = result_syms
    mult, win_name = get_win_info(s0, s1, s2)

    combo_toast_syms = [s0, s1, s2]
    combo_toast_win = mult > 0
    combo_toast_t = combo_toast_max

    if mult > 0:
        prize = bet * mult
        balance += prize
        session_won += prize
        fix_balance()
        status_text = f"{win_name} +{style.fmt_money(prize)}"
        status_bad = False
        win_flash = 1.6
        gfx.play_sound("win", sound_on)
        gfx.spawn_win_coins(min(40, 12 + mult // 2))
        gfx.spawn_float_text(150, 96, f"+{style.fmt_money(prize)}", style.GOLD_TEXT)
    else:
        status_text = "МИМО! КРУТИ ЕЩЕ"
        status_bad = False

    clamp_bet()


# главный цикл
while running:
    dt = min(0.05, clock.tick(60) / 1000.0)
    anim_t += dt
    mouse_pos = gfx.screen_to_virtual(pygame.mouse.get_pos())
    mouse_down = pygame.mouse.get_pressed()[0]

    # события
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            running = False

        elif ev.type == pygame.KEYDOWN:
            if screen_mode == "MENU" and session_summary is not None:
                if ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                    session_summary = None
                    gfx.play_sound("click", sound_on)
            elif ev.key == pygame.K_ESCAPE:
                if screen_mode == "HELP":
                    screen_mode = "GAME"
                    gfx.play_sound("click", sound_on)
                elif screen_mode == "GAME":
                    exit_game_to_menu()
                elif screen_mode != "MENU":
                    flush_menu_mine(instant=True)
                    screen_mode = "MENU"
                    combo_toast_t = 0.0
                    gfx.clear_effects()
                    gfx.play_sound("click", sound_on)
            elif ev.key == pygame.K_SPACE:
                if screen_mode == "MENU":
                    flush_menu_mine(instant=True)
                    clamp_bet()
                    screen_mode = "GAME"
                    gfx.play_sound("click", sound_on)
                elif screen_mode == "GAME" and not spinning:
                    lever_pull = 1.0
                    start_spin()

        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            pos = gfx.screen_to_virtual(ev.pos)

            # клики меню
            if screen_mode == "MENU":
                if session_summary is not None:
                    if style.MENU_BTNS["summary_ok"].collidepoint(pos):
                        session_summary = None
                        gfx.play_sound("click", sound_on)
                elif style.MENU_BTNS["play"].collidepoint(pos):
                    flush_menu_mine(instant=True)
                    clamp_bet()
                    screen_mode = "GAME"
                    gfx.play_sound("click", sound_on)
                elif style.MENU_BTNS["clicker"].collidepoint(pos):
                    flush_menu_mine(instant=True)
                    screen_mode = "CLICKER"
                    gfx.play_sound("click", sound_on)
                elif style.MENU_BTNS["settings"].collidepoint(pos):
                    flush_menu_mine(instant=True)
                    screen_mode = "SETTINGS"
                    settings_msg = "ВЫБЕРИТЕ СТИЛЬ ЗАЛА"
                    settings_msg_col = style.GRAY
                    gfx.play_sound("click", sound_on)
                elif style.MENU_BTNS["exit"].collidepoint(pos):
                    running = False

            # клики игры
            elif screen_mode == "GAME":
                if style.GAME_BTNS["menu"].collidepoint(pos):
                    exit_game_to_menu()
                elif style.GAME_BTNS["help"].collidepoint(pos):
                    screen_mode = "HELP"
                    dragging_lever = False
                    gfx.play_sound("click", sound_on)
                elif style.GAME_BTNS["mode_prev"].collidepoint(pos):
                    switch_machine(-1)
                elif style.GAME_BTNS["mode_next"].collidepoint(pos):
                    switch_machine(1)
                elif style.GAME_BTNS["bet_minus"].collidepoint(pos) and not spinning:
                    bet = max(100, bet - 100)
                    clamp_bet()
                    gfx.play_sound("tick", sound_on)
                elif style.GAME_BTNS["bet_plus"].collidepoint(pos) and not spinning:
                    if bet + 100 <= balance:
                        bet += 100
                    clamp_bet()
                    gfx.play_sound("tick", sound_on)
                elif style.GAME_BTNS["bet_max"].collidepoint(pos) and not spinning:
                    bet = (balance // 100) * 100 if balance >= 100 else 100
                    gfx.play_sound("click", sound_on)
                elif style.LEVER_HITBOX.collidepoint(pos) and not spinning:
                    dragging_lever = True
                    lever_triggered = False

            # клики кликера
            elif screen_mode == "CLICKER":
                if style.CLICKER_BTNS["menu"].collidepoint(pos):
                    menu_display_bal = float(balance)
                    menu_payout_timer = 0.0
                    screen_mode = "MENU"
                    gfx.clear_effects()
                    gfx.play_sound("click", sound_on)
                elif style.CLICKER_BTNS["diamond"].collidepoint(pos):
                    balance += click_power
                    fix_balance()
                    clicker_earned += click_power
                    clicker_clicks += 1
                    clicker_squash = 1.0
                    gfx.play_sound("click", sound_on)
                    gfx.spawn_click_sparks(pos[0], pos[1], 10, style.CYAN_TEXT)
                    gfx.spawn_float_text(pos[0], pos[1] - 12, f"+{style.fmt_money(click_power)}", style.GREEN_TEXT)
                elif style.CLICKER_BTNS["buy_auto"].collidepoint(pos):
                    if not auto_mine and balance >= auto_mine_price:
                        balance -= auto_mine_price
                        fix_balance()
                        clamp_bet()
                        auto_mine = True
                        auto_timer = 0.0
                        gfx.play_sound("win", sound_on)
                    elif not auto_mine:
                        gfx.play_sound("tick", sound_on)
                elif style.CLICKER_BTNS["up_power"].collidepoint(pos):
                    if power_lvl < len(power_levels) - 1 and balance >= power_cost:
                        balance -= power_cost
                        fix_balance()
                        clamp_bet()
                        power_lvl += 1
                        click_power = power_levels[power_lvl]
                        power_cost = int(round(power_cost * 2.2))
                        gfx.play_sound("win", sound_on)
                    else:
                        gfx.play_sound("tick", sound_on)
                elif style.CLICKER_BTNS["up_speed"].collidepoint(pos):
                    if auto_mine and speed_lvl < len(speed_levels) - 1 and balance >= speed_cost:
                        balance -= speed_cost
                        fix_balance()
                        clamp_bet()
                        speed_lvl += 1
                        auto_interval = speed_levels[speed_lvl]
                        speed_cost = int(round(speed_cost * 2.3))
                        gfx.play_sound("win", sound_on)
                    else:
                        gfx.play_sound("tick", sound_on)

            # клики настроек
            elif screen_mode == "SETTINGS":
                if style.SETTINGS_BTNS["menu"].collidepoint(pos):
                    flush_menu_mine(instant=True)
                    screen_mode = "MENU"
                    gfx.play_sound("click", sound_on)
                elif style.SETTINGS_BTNS["sound"].collidepoint(pos):
                    sound_on = not sound_on
                    gfx.play_sound("click", sound_on)
                else:
                    for idx, card in enumerate(style.SETTINGS_BTNS["cards"]):
                        if card.collidepoint(pos):
                            price = style.THEMES[idx]["price"]
                            if unlocked_themes[idx]:
                                theme_id = idx
                                settings_msg = f"ВЫБРАН: {style.THEMES[idx]['name']}"
                                settings_msg_col = style.GREEN_TEXT
                                gfx.play_sound("click", sound_on)
                            elif balance >= price:
                                balance -= price
                                fix_balance()
                                clamp_bet()
                                unlocked_themes[idx] = True
                                theme_id = idx
                                machine_type = idx
                                offsets = [0.0, 0.0, 0.0]
                                bounces = [0.0, 0.0, 0.0]
                                bounce_vel = [0.0, 0.0, 0.0]
                                settings_msg = f"ОТКРЫТ: {style.THEMES[idx]['name']}"
                                settings_msg_col = style.GOLD_TEXT
                                gfx.play_sound("win", sound_on)
                            else:
                                settings_msg = "НЕ ХВАТАЕТ ДЕНЕГ!"
                                settings_msg_col = style.RED_TEXT
                                gfx.play_sound("tick", sound_on)

            # клики справки
            elif screen_mode == "HELP":
                if style.HELP_BTNS["back"].collidepoint(pos):
                    screen_mode = "GAME"
                    gfx.play_sound("click", sound_on)

        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            if dragging_lever:
                dragging_lever = False
                if lever_pull >= 0.45 and not lever_triggered and not spinning:
                    start_spin()
                lever_triggered = False

    # движение рычага
    if dragging_lever:
        raw = (mouse_pos[1] - style.LEVER_TOP_Y) / float(style.LEVER_BOT_Y - style.LEVER_TOP_Y)
        lever_pull = max(0.0, min(1.0, raw))
        if lever_pull >= 0.72 and not lever_triggered and not spinning:
            lever_triggered = True
            start_spin()
    elif lever_pull > 0.0:
        lever_pull = max(0.0, lever_pull - dt * 5.2)

    # вращение барабанов
    for i in range(3):
        if reel_spinning[i]:
            dist_left = target_offsets[i] - offsets[i]
            speed = 460.0 if dist_left > 140.0 else max(150.0, dist_left * 3.2)
            offsets[i] += speed * dt

            cur_cell = int(offsets[i] // style.CELL_H)
            if cur_cell > last_tick_cell[i]:
                last_tick_cell[i] = cur_cell
                gfx.play_sound("tick", sound_on)

            if offsets[i] >= target_offsets[i]:
                wrap_len = 12 if machine_type == 1 else (len(wheel_rings[i]) if machine_type == 3 else 30)
                offsets[i] = float(target_offsets[i] % (wrap_len * style.CELL_H))
                reel_spinning[i] = False
                bounces[i] = 7.5
                bounce_vel[i] = -70.0
                gfx.play_sound("tick", sound_on)
                if spinning and not any(reel_spinning):
                    spinning = False
                    check_win()
        elif abs(bounces[i]) > 0.1 or abs(bounce_vel[i]) > 1.0:
            bounce_vel[i] = (bounce_vel[i] - bounces[i] * 220.0 * dt) * max(0.0, 1.0 - 11.0 * dt)
            bounces[i] += bounce_vel[i] * dt
        else:
            bounces[i] = 0.0
            bounce_vel[i] = 0.0

    # таймеры
    win_flash = max(0.0, win_flash - dt)
    combo_toast_t = max(0.0, combo_toast_t - dt)
    clicker_squash = max(0.0, clicker_squash - dt * 6.5)

    # автошахта
    if auto_mine:
        auto_timer += dt
        if auto_timer >= auto_interval:
            auto_timer -= auto_interval
            clicker_earned += click_power

            if screen_mode in ("GAME", "HELP"):
                session_mine += click_power
            elif screen_mode == "CLICKER":
                balance += click_power
                fix_balance()
                clicker_squash = 1.0
                gfx.play_sound("click", sound_on)
                gfx.spawn_click_sparks(132, 108, 7, style.GOLD_TEXT)
                gfx.spawn_float_text(132, 92, f"+{style.fmt_money(click_power)}", style.GOLD_TEXT)
            else:
                menu_mine_buffer += click_power

    # выплата меню
    if screen_mode in ("MENU", "SETTINGS") and auto_mine:
        menu_payout_timer += dt
        if menu_payout_timer >= 15.0:
            menu_payout_timer -= 15.0
            flush_menu_mine(instant=False)

    # перебор цифр
    if menu_display_bal != float(balance):
        diff = float(balance) - menu_display_bal
        step = max(1.0, abs(diff) * 4.5 * dt)
        if abs(diff) <= step:
            menu_display_bal = float(balance)
        else:
            menu_display_bal += step if diff > 0 else -step

    # музыка
    gfx.update_music(theme_id, sound_on)
    gfx.update_effects(dt)

    # отрисовка
    power_maxed = power_lvl >= len(power_levels) - 1
    speed_maxed = speed_lvl >= len(speed_levels) - 1
    state = {
        "balance": balance,
        "menu_display_bal": menu_display_bal,
        "bal_digits": bal_digits,
        "start_balance": start_balance,
        "session_won": session_won,
        "session_lost": session_lost,
        "session_mine": session_mine,
        "session_summary": session_summary,
        "bet": bet,
        "theme_id": theme_id,
        "machine_type": machine_type,
        "unlocked_themes": unlocked_themes,
        "sound_on": sound_on,
        "anim_t": anim_t,
        "strips": strips,
        "carousel_ring": carousel_ring,
        "wheel_rings": wheel_rings,
        "offsets": offsets,
        "bounces": bounces,
        "reel_spinning": reel_spinning,
        "spinning": spinning,
        "lever_pull": lever_pull,
        "status_text": status_text,
        "status_bad": status_bad,
        "win_flash": win_flash,
        "combo_toast_t": combo_toast_t,
        "combo_toast_max": combo_toast_max,
        "combo_toast_syms": combo_toast_syms,
        "combo_toast_win": combo_toast_win,
        "clicker_squash": clicker_squash,
        "clicker_earned": clicker_earned,
        "clicker_clicks": clicker_clicks,
        "auto_mine": auto_mine,
        "auto_mine_price": auto_mine_price,
        "auto_timer": auto_timer,
        "auto_interval": auto_interval,
        "click_power": click_power,
        "power_lvl": power_lvl,
        "power_cost": power_cost,
        "power_maxed": power_maxed,
        "next_power": power_levels[power_lvl] if power_maxed else power_levels[power_lvl + 1],
        "speed_lvl": speed_lvl,
        "speed_cost": speed_cost,
        "speed_maxed": speed_maxed,
        "next_speed": speed_levels[speed_lvl] if speed_maxed else speed_levels[speed_lvl + 1],
        "settings_msg": settings_msg,
        "settings_msg_col": settings_msg_col,
    }

    gfx.begin_frame(theme_id)
    if screen_mode == "MENU":
        gfx.draw_menu(state, mouse_pos, mouse_down)
    elif screen_mode == "GAME":
        gfx.draw_game(state, mouse_pos, mouse_down)
    elif screen_mode == "CLICKER":
        gfx.draw_clicker(state, mouse_pos, mouse_down)
    elif screen_mode == "SETTINGS":
        gfx.draw_settings(state, mouse_pos, mouse_down)
    elif screen_mode == "HELP":
        gfx.draw_help(state, mouse_pos, mouse_down)
    gfx.end_frame()

# выход
pygame.quit()
sys.exit()