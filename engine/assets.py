# Загрузка листов с картинками (наборы Kenney из папки assets).
import os
import sys

import pygame

from settings import TILE

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
CITY = CHARS = INDOOR = None


class Sheet:
    """Лист с плитками: режет по номеру (слева направо, сверху вниз)."""

    def __init__(self, rel_path, cols, step=17, size=16):
        path = os.path.join(ROOT, *rel_path.split("/"))
        if not os.path.exists(path):
            sys.exit(f"Не найден файл:\n  {path}\nПроверь, что папка assets лежит рядом с main.py.")
        self.img = pygame.image.load(path).convert_alpha()
        self.cols, self.step, self.size = cols, step, size
        self.cache = {}

    def raw(self, i):
        """Плитка 16x16 в оригинальном размере."""
        x, y = (i % self.cols) * self.step, (i // self.cols) * self.step
        return self.img.subsurface((x, y, self.size, self.size)).copy()

    def tile(self, i):
        """Плитка, увеличенная до размера TILE."""
        if i not in self.cache:
            self.cache[i] = pygame.transform.scale(self.raw(i), (TILE, TILE))
        return self.cache[i]


def init():
    """Загружает листы. Вызывать после создания окна."""
    global CITY, CHARS, INDOOR
    CITY = Sheet("kenney_roguelike-modern-city/Tilemap/tilemap.png", 37)
    CHARS = Sheet("kenney_roguelike-characters/Spritesheet/roguelikeChar_transparent.png", 54)
    INDOOR = Sheet("kenney_roguelike-indoors/Tilesheets/roguelikeIndoor_transparent.png", 27)
