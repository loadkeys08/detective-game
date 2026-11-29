# Логика слежки: маршрут цели, поле зрения, подозрение. Без рисования.
import random

import pygame

from settings import TILE

VIEW = 9 * TILE            # дальность взгляда
LOST = 15 * TILE           # дальше этого цель потеряна
CLOSE = 2 * TILE           # слишком близко: заметит, даже не оборачиваясь
EYE = pygame.Vector2(0, -18)


def tile_pos(x, y):
    return pygame.Vector2(x * TILE + TILE / 2, y * TILE + TILE - 2)


def line_clear(a, b, solids):
    """Нет ли стен между двумя точками (глаза на высоте груди)."""
    a, b = a + EYE, b + EYE
    return not any(r.clipline(a, b) for r in solids)


class Walker:
    """Идёт по маршруту [(x, y, пауза, событие)], в конце останавливается."""

    def __init__(self, nodes, speed=100):
        self.nodes, self.speed = nodes, speed
        self.i, self.pos = 0, tile_pos(*nodes[0][:2])
        self.facing = pygame.Vector2(1, 0)
        self.wait, self.done, self.moving = nodes[0][2], False, False
        self.glance, self.next_glance = 0.0, random.uniform(2.5, 4.0)

    def update(self, dt):
        """Возвращает событие узла, в который только что пришёл (или None)."""
        self.glance = max(0.0, self.glance - dt)
        self.moving = False
        if self.wait > 0:
            self.wait -= dt
            return None
        if self.i >= len(self.nodes) - 1:
            self.done = True
            return None
        goal = tile_pos(*self.nodes[self.i + 1][:2])
        d = goal - self.pos
        step = self.speed * dt
        self.moving = True
        self.next_glance -= dt
        if self.next_glance <= 0:                      # оглядывается назад
            self.glance, self.next_glance = 0.9, random.uniform(3.0, 5.0)
        if d.length() <= step:
            self.pos = goal
            self.i += 1
            self.wait = self.nodes[self.i][2]
            return self.nodes[self.i][3]
        self.facing = d.normalize()
        self.pos += self.facing * step
        return None

    def glancing(self):
        return self.glance > 0


def sees(w, target, solids):
    """Видит ли идущий игрока: в конусе взгляда (или оглянулся), дальше стен нет."""
    d = target - w.pos
    dist = d.length()
    if dist > VIEW:
        return False
    if dist > CLOSE and not w.glancing() and w.facing.dot(d / dist) < 0.5:
        return False
    return line_clear(w.pos, target, solids)


def suspicion_rate(w, target, solids):
    """Изменение подозрения в секунду (минус - успокаивается)."""
    if not sees(w, target, solids):
        return -14.0
    dist = (target - w.pos).length()
    if dist < CLOSE:
        return 55.0
    rate = 20 + 34 * (1 - dist / VIEW)
    return rate * (2 if w.glancing() else 1)


def can_observe(w, player_pos, solids):
    """Видит ли игрок идущего (для событий вроде «надел повязку»)."""
    return (player_pos - w.pos).length() < 11 * TILE and line_clear(player_pos, w.pos, solids)


ROUTES = {
    "franks": [(19, 24, 0.5, None), (27, 24, 1.0, None), (28, 20, 0, None), (28, 17, 0.5, None),
               (28, 16, 0, None), (46, 16, 4.0, "meet")],
    "mitchell": [(19, 26, 0.5, None), (27, 26, 1.0, None), (34, 25, 0.5, None), (39, 27, 3.8, "sling"),
                 (43, 27, 0.5, None), (45, 26, 0, "lure")],
}
STUDENT_ROUTE = [(53, 26, 0, None), (47, 26, 0, None)]
STUDENT_EXIT = [(47, 26, 0, None), (56, 28, 0, None)]
LURE_TIME = 14.0           # столько секунд есть, чтобы вмешаться
