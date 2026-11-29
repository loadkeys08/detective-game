# Карта: земля, декор, стены, двери, люди и предметы.
import pygame

from engine import assets, ui
from settings import TILE


class Level:
    def __init__(self, name, w, h, ground, tint=(0, 0, 0, 0), indoor=False):
        self.name, self.w, self.h = name, w, h              # размер в плитках
        self.ground = [[ground] * w for _ in range(h)]
        self.deco = []                # (лист, плитка, x, y), рисуются по порядку
        self.painters = []            # функции рисования на карте (скамейки, клумбы)
        self.fade_size = 150          # ширина затемнения по краю
        self.over = []                # то, что рисуется поверх людей: кроны деревьев
        self.paints = []              # разметка дороги: (цвет, прямоугольник в плитках)
        self.deco_late = []           # декор поверх разметки (например, предметы на дороге)
        self.over_surface = None
        self.solids = []              # непроходимые прямоугольники
        self.doors = []               # (прямоугольник, карта, плитка появления)
        self.entities = []            # люди и предметы
        self.indoor = indoor
        self.tint = tint
        self.start = (1, 1)
        self.surface = None
        self.overlay = None
        self.fade_edges = False       # затемнять края карты
        self.weather = None           # дождь и туман (engine.weather.Weather)
        self.dark = 0                 # радиус света фонаря в пикселях; 0 - светло
        r = TILE * 4                  # рамка за краем карты: выйти нельзя
        W, H = w * TILE, h * TILE
        self.solids += [pygame.Rect(-r, -r, W + 2 * r, r), pygame.Rect(-r, H, W + 2 * r, r),
                        pygame.Rect(-r, 0, r, H), pygame.Rect(W, 0, r, H)]

    def fill(self, x, y, w, h, tile):
        """Заливает землю плиткой или чередует плитки из списка."""
        for r in range(y, y + h):
            for c in range(x, x + w):
                self.ground[r][c] = tile[(r * 7 + c * 3) % len(tile)] if isinstance(tile, list) else tile

    def put(self, tile, x, y, sheet="c", solid=False):
        self.deco.append((sheet, tile, x, y))
        if solid:
            self.block(x, y, 1, 1)

    def put_over(self, tile, x, y, sheet="c"):
        self.over.append((sheet, tile, x, y))

    def row(self, tiles, x, y, sheet="c"):
        for i, t in enumerate(tiles):
            self.deco.append((sheet, t, x + i, y))

    def block(self, x, y, w, h):
        self.solids.append(pygame.Rect(x * TILE, y * TILE, w * TILE, h * TILE))

    def door(self, x, y, target, spawn):
        """Вход: игрок касается плитки и переходит на другую карту."""
        self.doors.append((pygame.Rect(x * TILE, y * TILE, TILE, TILE), target, spawn))

    def add(self, entity):
        self.entities.append(entity)

    def render(self):
        """Один раз рисует карту на большую поверхность."""
        self.surface = pygame.Surface((self.w * TILE, self.h * TILE))
        for r in range(self.h):
            for c in range(self.w):
                if not self.indoor:           # трава под прозрачными краями плиток
                    self.surface.blit(assets.CITY.tile(888), (c * TILE, r * TILE))
                self.surface.blit(assets.CITY.tile(self.ground[r][c]), (c * TILE, r * TILE))
        for sheet, tile, x, y in self.deco:
            src = assets.CITY if sheet == "c" else assets.INDOOR
            self.surface.blit(src.tile(tile), (x * TILE, y * TILE))
        for paint in self.painters:
            paint(self.surface)
        for color, (x, y, w, h) in self.paints:
            self.surface.fill(color, (x * TILE, y * TILE, w * TILE, h * TILE))
        for sheet, tile, x, y in self.deco_late:
            src = assets.CITY if sheet == "c" else assets.INDOOR
            self.surface.blit(src.tile(tile), (x * TILE, y * TILE))
        self.over_surface = None
        if self.over:
            self.over_surface = pygame.Surface(self.surface.get_size(), pygame.SRCALPHA)
            for sheet, tile, x, y in self.over:
                src = assets.CITY if sheet == "c" else assets.INDOOR
                self.over_surface.blit(src.tile(tile), (x * TILE, y * TILE))
        if self.fade_edges:
            self.darken_edges(self.fade_size)
        self.overlay = ui.make_overlay(self.tint)

    def darken_edges(self, size=110):
        """Плавное затемнение по краям: рисуем полоски с растущей прозрачностью."""
        W, H = self.surface.get_size()
        for i in range(size):
            a = int(255 * (1 - i / size) ** 1.5)
            for rect in ((0, i, W, 1), (0, H - 1 - i, W, 1), (i, 0, 1, H), (W - 1 - i, 0, 1, H)):
                shade = pygame.Surface(rect[2:], pygame.SRCALPHA)
                shade.fill((8, 10, 18, a))
                self.surface.blit(shade, rect[:2])
