# Камера следует за игроком и не выходит за край карты.
import pygame

from settings import HEIGHT, WIDTH


def follow(level, target, tile):
    cw, ch = level.w * tile, level.h * tile
    x, y = target.x - WIDTH / 2, target.y - HEIGHT / 2
    x = max(0, min(cw - WIDTH, x)) if cw > WIDTH else -(WIDTH - cw) / 2
    y = max(0, min(ch - HEIGHT, y)) if ch > HEIGHT else -(HEIGHT - ch) / 2
    return pygame.Vector2(round(x), round(y))
