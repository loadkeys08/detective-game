# Погода и свет: дождь, туман, вспышки молний, луч фонаря в темноте.
import math
import random

import pygame

from engine import audio
from settings import HEIGHT, WIDTH


class Weather:
    def __init__(self, rain=0.0, fog=0.0, lightning=False):
        self.rain, self.fog, self.lightning = rain, fog, lightning
        self.drops = [[random.uniform(0, WIDTH), random.uniform(0, HEIGHT), random.uniform(0.7, 1.3)]
                      for _ in range(int(220 * rain))]
        self.flash, self.next_flash = 0.0, random.uniform(8, 18)
        self.t = 0.0
        self.fog_img = self._make_fog() if fog else None

    @staticmethod
    def _make_fog():
        """Туман: мягкие пятна на широкой полупрозрачной картинке."""
        w, h = WIDTH * 2, HEIGHT
        small = pygame.Surface((w // 8, h // 8), pygame.SRCALPHA)
        for _ in range(26):
            r = random.randint(14, 40)
            blob = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            for k in range(r, 0, -2):
                pygame.draw.circle(blob, (190, 200, 215, int(9 * (1 - k / r) + 1)), (r, r), k)
            small.blit(blob, (random.randint(0, w // 8 - r), random.randint(0, h // 8 - r)))
        return pygame.transform.smoothscale(small, (w, h))

    def update(self, dt):
        self.t += dt
        for d in self.drops:
            d[0] -= 120 * dt * d[2]
            d[1] += 900 * dt * d[2]
            if d[1] > HEIGHT or d[0] < 0:
                d[0], d[1] = random.uniform(0, WIDTH + 200), random.uniform(-60, 0)
        self.flash = max(0.0, self.flash - dt * 1.4)
        if self.lightning:
            self.next_flash -= dt
            if self.next_flash <= 0:
                self.flash, self.next_flash = 1.0, random.uniform(14, 30)
                audio.play("thunder")

    def draw(self, screen):
        if self.fog_img:
            off = int(self.t * 12) % WIDTH
            self.fog_img.set_alpha(int(255 * self.fog))
            screen.blit(self.fog_img, (-off, 0))
        if self.rain:
            for x, y, k in self.drops:
                pygame.draw.line(screen, (150, 165, 190), (x, y), (x + 3, y + 14 * k), 1)
        if self.flash > 0:
            s = pygame.Surface((WIDTH, HEIGHT))
            s.fill((220, 225, 255))
            s.set_alpha(int(150 * self.flash ** 2))
            screen.blit(s, (0, 0))


class Darkness:
    """Тьма с кругом света вокруг игрока. Круг рисуется в половинном размере: быстрее."""

    def __init__(self):
        self.cache = {}

    def hole(self, radius):
        key = int(radius // 4)
        if key not in self.cache:
            r = max(4, int(radius // 2))
            img = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            for k in range(r, 0, -1):
                a = int(240 * (1 - k / r) ** 0.7)
                pygame.draw.circle(img, (0, 0, 0, a), (r, r), k)
            self.cache[key] = img
        return self.cache[key]

    def draw(self, screen, center, radius, base=244):
        dark = pygame.Surface((WIDTH // 2, HEIGHT // 2), pygame.SRCALPHA)
        dark.fill((4, 5, 12, base))
        if radius > 0:
            h = self.hole(radius)
            dark.blit(h, (center[0] // 2 - h.get_width() // 2, center[1] // 2 - h.get_height() // 2),
                      special_flags=pygame.BLEND_RGBA_SUB)
        screen.blit(pygame.transform.scale(dark, (WIDTH, HEIGHT)), (0, 0))

    @staticmethod
    def flicker(t, battery_left):
        """Радиус слегка дрожит; когда батарея садится, свет мигает."""
        k = 1.0 + 0.02 * math.sin(t * 9)
        if battery_left < 0.2:
            k *= 0.6 + 0.4 * (math.sin(t * 25) > -0.3)
        return k
