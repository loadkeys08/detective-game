# Объекты карты: деревья-спрайты и нарисованные кодом мелочи (скамейки, клумбы, кусты).
import random

import pygame

from engine import assets
from settings import TILE


class Tree:
    """Дерево большого размера. Рисуется вместе с людьми по высоте: за ним можно спрятаться."""
    interactive = False
    solid = False
    label = ""

    def __init__(self, tile, tile_id=438):
        self.pos = pygame.Vector2(tile[0] * TILE + TILE / 2, tile[1] * TILE + TILE)
        self.img = pygame.transform.scale(assets.CITY.raw(tile_id), (TILE * 2, TILE * 2))

    def blocker(self):
        return None

    def interact(self, game):
        pass

    def draw(self, surf, cam):
        surf.blit(self.img, (self.pos.x - cam.x - TILE, self.pos.y - cam.y - TILE * 2 + 4))


def tree(lv, x, y, tile_id=438):
    """Ставит дерево: ствол - стена, крона рисуется поверх людей, стоящих выше."""
    lv.add(Tree((x, y), tile_id))
    lv.solids.append(pygame.Rect(x * TILE + 8, y * TILE + 8, 16, 22))


def forest(lv, x, y, w, h, density=0.4, seed=1, tiles=(438, 439), skip=None):
    """Роща со случайным разбросом: деревья не стоят решёткой и не лезут вплотную."""
    import random
    rnd = random.Random(seed)
    taken = set()
    for _ in range(int(w * h * density)):
        tx, ty = rnd.randrange(x, x + w), rnd.randrange(y, y + h)
        if skip and skip[0] <= tx < skip[0] + skip[2] and skip[1] <= ty < skip[1] + skip[3]:
            continue
        if any((tx + dx, ty + dy) in taken for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            continue
        taken.add((tx, ty))
        tree(lv, tx, ty, tiles[rnd.randrange(len(tiles))])


def edge(lv, margin=80):
    """Края карты без видимой границы: тень по краю и невидимая стена."""
    W, H = lv.w * TILE, lv.h * TILE
    lv.fade_edges = True
    lv.solids += [pygame.Rect(0, 0, W, margin), pygame.Rect(0, H - margin, W, margin),
                  pygame.Rect(0, 0, margin, H), pygame.Rect(W - margin, 0, margin, H)]


WOOD, WOOD_L, WOOD_D = (156, 108, 64), (188, 140, 86), (104, 70, 42)
IRON = (58, 60, 70)


def bench(lv, x, y, w=2):
    """Скамейка w плиток шириной."""
    px, py, pw = x * TILE, y * TILE, w * TILE

    def paint(surf):
        for lx in (px + 4, px + pw - 8):                       # ножки
            surf.fill(IRON, (lx, py + 16, 4, 12))
        surf.fill(WOOD_D, (px + 2, py + 6, pw - 4, 4))         # спинка
        surf.fill(WOOD, (px + 2, py + 10, pw - 4, 4))
        surf.fill(WOOD_L, (px + 2, py + 16, pw - 4, 4))        # сиденье
        surf.fill(WOOD, (px + 2, py + 20, pw - 4, 4))
        surf.fill(WOOD_D, (px + 2, py + 24, pw - 4, 2))
    lv.painters.append(paint)
    lv.solids.append(pygame.Rect(px + 2, py + 12, pw - 4, 16))


def flowerbed(lv, x, y, w, h, seed=0):
    """Клумба с цветами и каменным бортиком."""
    rect = pygame.Rect(x * TILE + 2, y * TILE + 2, w * TILE - 4, h * TILE - 4)
    rnd = random.Random(seed + x * 31 + y * 17)

    def paint(surf):
        pygame.draw.rect(surf, (150, 150, 156), rect, border_radius=6)
        inner = rect.inflate(-6, -6)
        pygame.draw.rect(surf, (92, 64, 44), inner, border_radius=4)
        for _ in range(w * h * 5):
            fx = rnd.randint(inner.left + 2, inner.right - 4)
            fy = rnd.randint(inner.top + 2, inner.bottom - 4)
            col = rnd.choice(((214, 72, 84), (236, 200, 70), (240, 240, 232), (196, 110, 200), (232, 140, 60)))
            surf.fill((60, 130, 60), (fx, fy + 2, 2, 2))
            surf.fill(col, (fx - 1, fy - 1, 4, 3))
            surf.fill((250, 240, 150), (fx, fy, 2, 1))
    lv.painters.append(paint)
    lv.solids.append(rect.inflate(-4, -4))


def hedge(lv, x, y, w=1, h=1):
    """Подстриженная живая изгородь."""
    rect = pygame.Rect(x * TILE + 2, y * TILE + 4, w * TILE - 4, h * TILE - 6)
    rnd = random.Random(x * 13 + y)

    def paint(surf):
        pygame.draw.rect(surf, (30, 78, 46), rect.move(0, 3), border_radius=8)
        pygame.draw.rect(surf, (52, 118, 62), rect, border_radius=8)
        for _ in range(w * h * 10):
            hx = rnd.randint(rect.left + 3, rect.right - 5)
            hy = rnd.randint(rect.top + 3, rect.bottom - 5)
            surf.fill((84, 152, 80), (hx, hy, 3, 2))
    lv.painters.append(paint)
    lv.solids.append(rect.inflate(-2, 0))


def lamp(lv, x, y):
    """Фонарный столб (плитка столба)."""
    lv.put(519, x, y, solid=True)


def stripes(lv, x, y, w, h, step=3, color=(210, 210, 200)):
    """Разметка парковки: тонкие вертикальные линии через каждые step плиток."""
    def paint(surf):
        for c in range(0, w + 1, step):
            surf.fill(color, ((x + c) * TILE - 1, y * TILE, 2, h * TILE))
    lv.painters.append(paint)


def cone(lv, x, y):
    """Оранжевый дорожный конус (плитка 680)."""
    lv.put(680, x, y, solid=True)


def tape(lv, x, y, w, h, color=(240, 210, 60)):
    """Лента ограждения: тонкая рамка поверх земли."""
    def paint(surf):
        pygame.draw.rect(surf, color, (x * TILE, y * TILE, w * TILE, h * TILE), 2)
    lv.painters.append(paint)
