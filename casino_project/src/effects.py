import math
import os
import random
import pygame
from config import ASSETS_DIR, GOLD_TEXT, SYMBOL_FILES, VIRTUAL_H, VIRTUAL_W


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


class AssetStore:
    def __init__(self):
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
        self._load_all()

    def _load_all(self):
        for fname in SYMBOL_FILES:
            path = os.path.join(ASSETS_DIR, fname)
            sheet = pygame.image.load(path).convert_alpha()
            frames = []
            for i in range(4):
                fr = pygame.Surface((32, 32), pygame.SRCALPHA)
                fr.blit(sheet, (0, 0), (i * 32, 0, 32, 32))
                frames.append(fr)
            self.symbol_frames.append(frames)
            self.symbol_icons_16.append(pygame.transform.scale(frames[0], (16, 16)))

        coin_sheet = pygame.image.load(os.path.join(ASSETS_DIR, "coin.png")).convert_alpha()
        for i in range(6):
            fr = pygame.Surface((16, 16), pygame.SRCALPHA)
            fr.blit(coin_sheet, (0, 0), (i * 16, 0, 16, 16))
            self.coin_frames.append(fr)

        self.chip_img = pygame.image.load(os.path.join(ASSETS_DIR, "chip.png")).convert_alpha()
        pick_raw = pygame.image.load(os.path.join(ASSETS_DIR, "pickaxe.png")).convert_alpha()
        self.pickaxe_img = pygame.transform.scale(pygame.transform.flip(pick_raw, True, False), (48, 48))

        # громкость эффектов (tick потише)
        sound_volumes = {
            "lever": 0.65,
            "tick": 0.28,
            "win": 0.70,
            "click": 0.55,
        }
        for sname, vol in sound_volumes.items():
            spath = os.path.join(ASSETS_DIR, f"{sname}.wav")
            try:
                if pygame.mixer.get_init():
                    snd = pygame.mixer.Sound(spath)
                    snd.set_volume(vol)
                    self.sounds[sname] = snd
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

    def play_sound(self, name, enabled=True):
        if enabled:
            snd = self.sounds.get(name)
            if snd is not None:
                snd.play()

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
                self.music_channel.set_volume(0.42)
                self.music_channel.play(self.bgms[theme_id], loops=-1)
                self.current_bgm = theme_id
                self.music_playing = True