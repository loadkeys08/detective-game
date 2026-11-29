# Подсветка того, с чем можно взаимодействовать: контур, уголки, значки, свет у дверей.
# Подсветка тихая: появляется вблизи и разгорается при подходе. Shift - волна «Осмотреться».
import math

import pygame

from settings import GOLD, INTERACT_DIST, TILE
from systems import hints

NEAR = 170            # с этого расстояния начинает проступать контур
ICON_FAR = 230        # значок виден чуть дальше контура
WAVE_SPEED = 900      # скорость волны «Осмотреться», пикселей в секунду
WAVE_HOLD = 2.4       # сколько секунд держится подсветка после волны
COOLDOWN = 3.5        # пауза между волнами

COLORS = {"new": GOLD, "idle": (214, 208, 192), "done": (120, 122, 128)}
_icons, _outlines = {}, {}

# Значки 8x8 (рисуются по точкам и увеличиваются вдвое, как пиксель-арт)
ICON_PIX = {
    "talk": [".######.", "#......#", "#.#.#.##", "#......#", ".######.", "..##....", ".#......", "........"],
    "look": ["..###...", ".#...#..", "#.....#.", "#.....#.", ".#...#..", "..####..", "......##", ".......#"],
    "car": ["..###...", ".#...#..", ".#...#..", "..###...", "...#....", "...##...", "...#....", "...##..."],
    "file": ["#####...", "#...##..", "#.....#.", "#.###.#.", "#.....#.", "#.###.#.", "#.....#.", "#######."],
}


def icon(kind, color):
    key = (kind, color)
    if key not in _icons:
        s = pygame.Surface((8, 8), pygame.SRCALPHA)
        for y, row in enumerate(ICON_PIX[kind]):
            for x, ch in enumerate(row):
                if ch == "#":
                    s.set_at((x, y), color)
        big = pygame.transform.scale(s, (16, 16))
        back = pygame.Surface((22, 22), pygame.SRCALPHA)        # тёмная подложка, чтобы читалось на любом фоне
        pygame.draw.rect(back, (14, 16, 22, 200), back.get_rect(), border_radius=6)
        back.blit(big, (3, 3))
        _icons[key] = back
    return _icons[key]


def outline(img, color):
    """Контур спрайта толщиной в один «пиксель» игры (2 пикселя экрана)."""
    key = (id(img), color)
    if key not in _outlines:
        w, h = img.get_size()
        mask = pygame.mask.from_surface(img)
        solid = mask.to_surface(setcolor=color + (255,), unsetcolor=(0, 0, 0, 0))
        out = pygame.Surface((w + 4, h + 4), pygame.SRCALPHA)
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            out.blit(solid, (2 + dx, 2 + dy))
        hole = mask.to_surface(setcolor=(0, 0, 0, 0), unsetcolor=(255, 255, 255, 255))
        out.blit(hole, (2, 2), special_flags=pygame.BLEND_RGBA_MULT)
        _outlines[key] = out
    return _outlines[key]


def car_rect(lv, e):
    """Если точка «машина» стоит под машиной - рамка вокруг кузова, иначе вокруг плитки."""
    from world.builders import CARS
    tiles = set()
    for base in CARS.values():
        for b in (base, base + 3):
            tiles.update((b, b + 1, b + 2, b + 37, b + 38, b + 39))
    tx, ty = int(e.pos.x // TILE), int(e.pos.y // TILE)
    for _, t, x, y in lv.deco:
        if t in tiles and y == ty - 1 and x in (tx - 1, tx):
            left = tx - 1 if any(tt in tiles and yy == ty - 1 and xx == tx - 1 for _, tt, xx, yy in lv.deco) else tx
            return pygame.Rect(left * TILE, (ty - 2) * TILE, 3 * TILE, 2 * TILE)
    return None


def brackets(surf, rect, color, alpha, grow=0):
    """Четыре уголка вокруг прямоугольника, как в видоискателе."""
    r = rect.inflate(6 + grow * 2, 6 + grow * 2)
    s = pygame.Surface((r.w + 4, r.h + 4), pygame.SRCALPHA)
    c = color + (int(255 * alpha),)
    L = max(6, min(12, r.w // 4))
    w, h = r.w + 2, r.h + 2
    for (x, y), (dx, dy) in (((1, 1), (1, 1)), ((w, 1), (-1, 1)), ((1, h), (1, -1)), ((w, h), (-1, -1))):
        pygame.draw.line(s, c, (x, y), (x + dx * L, y), 2)
        pygame.draw.line(s, c, (x, y), (x, y + dy * L), 2)
    surf.blit(s, (r.x - 1, r.y - 1))


class Highlighter:
    def __init__(self):
        self.wave_t = None            # время с начала волны
        self.wave_from = None
        self.cool = 0.0

    def look_around(self, pos):
        """Shift: волна от игрока. Возвращает True, если волна запущена."""
        if self.cool > 0:
            return False
        self.wave_t, self.wave_from, self.cool = 0.0, pygame.Vector2(pos), COOLDOWN
        return True

    def update(self, dt):
        self.cool = max(0.0, self.cool - dt)
        if self.wave_t is not None:
            self.wave_t += dt
            if self.wave_t > WAVE_HOLD + 0.8:
                self.wave_t = None

    def wave_alpha(self, pos):
        """Насколько объект подсвечен волной (0..1)."""
        if self.wave_t is None:
            return 0.0
        reach = self.wave_t * WAVE_SPEED
        d = self.wave_from.distance_to(pos)
        if d > reach:
            return 0.0
        left = WAVE_HOLD - self.wave_t
        return max(0.0, min(1.0, left / 0.6 + 0.0)) if left < 0.6 else 1.0

    # --- Подготовка: что и как ярко рисовать ---
    def plan(self, game, nearest, night):
        """Список (объект, значок, состояние, яркость контура, яркость значка)."""
        st, p = game.state, game.player.pos
        out = []
        for e in game.level.entities:
            info = hints.entity_info(st, e)
            if not info:
                continue
            kind, state = info
            if night and kind in ("look", "talk"):
                continue                       # ночью видно только то, что выхватил фонарь
            d = p.distance_to(e.pos)
            near = max(0.0, min(1.0, (NEAR - d) / (NEAR - INTERACT_DIST)))
            far = max(0.0, min(1.0, (ICON_FAR - d) / 60))
            wave = self.wave_alpha(e.pos)
            if state == "done":
                near, far = near * 0.45, 0.0
            a_line = max(near, wave * (0.55 if state == "done" else 1.0))
            a_icon = max(far, wave)
            if e is nearest:
                a_line, a_icon = 1.0, 0.0          # над ближним уже висит подсказка «E: ...»
            if a_line > 0.02 or a_icon > 0.02:
                out.append((e, kind, state, a_line, a_icon))
        return out

    # --- Рисование (в координатах мира) ---
    def draw_doors(self, surf, cam, game, t):
        lv, p = game.level, game.player.pos
        for rect, target, _ in lv.doors:
            c = pygame.Vector2(rect.center)
            d = p.distance_to(c)
            a = 0.28 + 0.72 * max(0.0, min(1.0, (260 - d) / 180))
            a = max(a, self.wave_alpha(c))
            out = rect.bottom >= lv.h * TILE - 2          # дверь внизу комнаты ведёт наружу
            glow = pygame.Surface((TILE * 2, TILE + 8), pygame.SRCALPHA)
            for i in range(6):
                k = 1 - i / 6
                pygame.draw.ellipse(glow, (255, 214, 140, int(46 * k * a)),
                                    glow.get_rect().inflate(-i * 8, -i * 3))
            gx = rect.centerx - TILE - cam.x
            gy = (rect.y - TILE + 4 if out else rect.bottom - 6) - cam.y
            surf.blit(glow, (gx, gy))
            # стрелка-шеврон: показывает, куда ведёт дверь
            bob = math.sin(t * 3) * 2
            cx = rect.centerx - cam.x
            cy = (rect.y - 10 + bob if out else rect.bottom + 12 - bob) - cam.y
            sgn = 1 if out else -1
            col = GOLD + (int(220 * a),)
            s = pygame.Surface((20, 14), pygame.SRCALPHA)
            pts = [(3, 7 - sgn * 4), (10, 7 + sgn * 3), (17, 7 - sgn * 4)]
            pygame.draw.lines(s, col, False, pts, 3)
            surf.blit(s, (cx - 10, cy - 7))

    def draw_outline(self, surf, cam, e, state, alpha, t):
        """Контур человека: рисуется до самого спрайта."""
        from engine import people
        img = people.person_image(e.look)
        o = outline(img, COLORS[state])
        pulse = 0.85 + 0.15 * math.sin(t * 4) if state == "new" else 1.0
        o.set_alpha(int(255 * alpha * pulse))
        x, y = e.pos.x - cam.x, e.pos.y - cam.y
        surf.blit(o, (x - TILE // 2 - 2, y - TILE + 2 - 2))

    def draw_marks(self, surf, cam, game, plan, t):
        """Уголки у предметов и машин, значки над всем."""
        lv = game.level
        for e, kind, state, a_line, a_icon in plan:
            col = COLORS[state]
            if kind != "talk" and a_line > 0.02:
                rect = car_rect(lv, e) if kind == "car" else None
                if rect is None:
                    rect = pygame.Rect(e.pos.x - TILE // 2, e.pos.y - TILE + 2, TILE, TILE)
                grow = 1 + math.sin(t * 3.2) if state == "new" else 0
                brackets(surf, rect.move(-cam.x, -cam.y), col, a_line, grow)
                if kind == "car":
                    self.glint(surf, rect.move(-cam.x, -cam.y), t, a_line)
            if a_icon > 0.02 and state != "done" or (state == "done" and a_icon > 0.02 and self.wave_t):
                top = e.pos.y - (TILE + 26 if kind == "talk" else TILE + 18)
                if kind == "car":
                    rect = car_rect(lv, e)
                    top = (rect.y if rect else e.pos.y - TILE) - 20
                bob = math.sin(t * 2.6 + e.pos.x * 0.05) * 2 if state == "new" else 0
                img = icon(kind, col)
                img.set_alpha(int(255 * a_icon * (0.75 if state == "idle" else 1.0)))
                surf.blit(img, (e.pos.x - cam.x - 11, top - cam.y + bob - 11))

    def glint(self, surf, rect, t, a):
        """Блик на фаре машины раз в несколько секунд."""
        ph = (t % 3.2) / 3.2
        if ph > 0.18:
            return
        k = math.sin(ph / 0.18 * math.pi)
        x, y = rect.x + 6, rect.bottom - 14
        c = (255, 250, 220, int(220 * k * a))
        s = pygame.Surface((22, 22), pygame.SRCALPHA)
        pygame.draw.line(s, c, (11, 3), (11, 19), 1)
        pygame.draw.line(s, c, (3, 11), (19, 11), 1)
        pygame.draw.circle(s, c, (11, 11), 2)
        surf.blit(s, (x - 11, y - 11))

    def draw_wave(self, surf, cam):
        """Само кольцо волны."""
        if self.wave_t is None or self.wave_t > 0.9:
            return
        r = int(self.wave_t * WAVE_SPEED)
        a = int(170 * (1 - self.wave_t / 0.9))
        c = (int(self.wave_from.x - cam.x), int(self.wave_from.y - cam.y - 14))
        s = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        pygame.draw.circle(s, GOLD + (a,), c, max(3, r), 2)
        if r > 40:
            pygame.draw.circle(s, GOLD + (a // 3,), c, r - 26, 1)
        surf.blit(s, (0, 0))
