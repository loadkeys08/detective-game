# Название: Холодный след
# Жанр: детективный top-down квест
# Идея: детектив ходит по городу 1970-х, ищет улики, допрашивает свидетелей
#       и выбирает убийцу среди нескольких подозреваемых
# Размер окна: 960 x 640
# Цветовая гамма: тёмная, приглушённая, с тёплым светом ламп

# --- Импорт ---
import math
import random
import sys

import pygame

import case_data as case   # сюжет лежит в отдельном файле
import sounds              # звуки и музыка

# --- Константы ---
TILE = 32                  # размер одной плитки карты
WIDTH = 960
HEIGHT = 640
FPS = 60
BG_COLOR = (24, 26, 33)

PLAYER_SIZE = 24           # коробка столкновений игрока
PLAYER_SPEED = 190         # пикселей в секунду
ANIM_FPS = 8               # кадров анимации ходьбы в секунду
INTERACT_DIST = 52         # на каком расстоянии работает кнопка E
FACINGS = ("down", "up", "left", "right")
WALK_STEPS = [0, 1, 0, 2]  # порядок шагов: стоя, левая, стоя, правая

SOLID = set("#BCTSLbw ")   # плитки, сквозь которые нельзя пройти

# Цвета интерфейса
INK = (232, 226, 210)
DIM = (150, 146, 136)
GOLD = (222, 184, 98)
GOOD = (120, 190, 130)
BAD = (214, 110, 100)
PANEL = (20, 22, 30, 238)
BORDER = (110, 100, 82)

# --- Инициализация ---
pygame.mixer.pre_init(22050, -16, 1, 512)   # настройки звука: до pygame.init()
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(case.TITLE)
clock = pygame.time.Clock()
sounds.init()                  # создаём звуки (около секунды)


def load_font(size, bold=False):
    # ищем шрифт с кириллицей; если не нашли, pygame возьмёт свой
    return pygame.font.SysFont("dejavusans,arial,liberationsans,freesans", size, bold=bold)


FONT_S = load_font(17)
FONT = load_font(20)
FONT_B = load_font(24, True)
FONT_H = load_font(44, True)


# --- Помощники для текста и панелей ---
def wrap(text, font, width):
    """Разбивает текст на строки, чтобы он влезал в заданную ширину."""
    lines = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            test = f"{line} {word}".strip()
            if font.size(test)[0] <= width:
                line = test
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def draw_text(surf, text, font, color, x, y, width=None, gap=4):
    """Рисует текст (с переносами, если задана ширина). Возвращает y под текстом."""
    lines = wrap(text, font, width) if width else [text]
    for line in lines:
        surf.blit(font.render(line, True, color), (x, y))
        y += font.get_height() + gap
    return y


def draw_centered(surf, text, font, color, cx, y):
    img = font.render(text, True, color)
    surf.blit(img, (cx - img.get_width() // 2, y))


def panel(surf, rect, fill=PANEL, border=BORDER, radius=10):
    """Полупрозрачная панель с рамкой."""
    s = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(s, fill, s.get_rect(), border_radius=radius)
    pygame.draw.rect(s, border, s.get_rect(), 2, border_radius=radius)
    surf.blit(s, rect.topleft)


def button(surf, rect, text, font=FONT, enabled=True, selected=False, center=False):
    """Кнопка, подсвечивается при наведении мыши."""
    hover = enabled and rect.collidepoint(pygame.mouse.get_pos())
    fill = (58, 52, 40, 245) if (hover or selected) else (30, 32, 42, 240)
    border = GOLD if (hover or selected) else BORDER
    if not enabled:
        border = (70, 70, 74)
    panel(surf, rect, fill, border, 8)
    color = INK if enabled else (100, 100, 104)
    img = font.render(text, True, color)
    x = rect.centerx - img.get_width() // 2 if center else rect.x + 12
    surf.blit(img, (x, rect.centery - img.get_height() // 2))


# --- Спрайты людей ---
PALETTES = {
    "detective": dict(hat=(70, 55, 45), brim=True, skin=(230, 190, 150), coat=(125, 105, 85),
                      sleeve=(95, 80, 65), pants=(95, 105, 140), eye=(30, 30, 35)),
    "officer": dict(hat=(34, 48, 92), brim=True, skin=(228, 188, 152), coat=(56, 78, 132),
                    sleeve=(44, 62, 108), pants=(36, 46, 84), eye=(30, 30, 35)),
    "ed": dict(hat=(120, 120, 126), brim=True, skin=(225, 185, 150), coat=(112, 100, 80),
               sleeve=(92, 84, 66), pants=(72, 72, 80), eye=(30, 30, 35)),
    "sally": dict(hat=(206, 174, 92), brim=False, skin=(232, 192, 156), coat=(190, 72, 72),
                  sleeve=(150, 56, 56), pants=(70, 70, 84), eye=(30, 30, 35)),
    "sam": dict(hat=(52, 42, 36), brim=False, skin=(226, 186, 150), coat=(62, 112, 92),
                sleeve=(48, 90, 74), pants=(58, 64, 84), eye=(30, 30, 35)),
}


def make_frame(pal, facing, step):
    """Рисует один кадр человека 12x12 и увеличивает до 24x24."""
    img = pygame.Surface((12, 12), pygame.SRCALPHA)
    if pal["brim"]:
        pygame.draw.rect(img, pal["hat"], (3, 0, 6, 2))       # шляпа
        pygame.draw.rect(img, pal["hat"], (2, 2, 8, 1))       # поля
    else:
        pygame.draw.rect(img, pal["hat"], (3, 0, 6, 3))       # волосы
    face = pal["hat"] if facing == "up" else pal["skin"]      # со спины лица нет
    pygame.draw.rect(img, face, (4, 3, 4, 3))
    if facing == "down":
        img.set_at((5, 4), pal["eye"])
        img.set_at((7, 4), pal["eye"])
    elif facing == "left":
        img.set_at((4, 4), pal["eye"])
    elif facing == "right":
        img.set_at((7, 4), pal["eye"])
    pygame.draw.rect(img, pal["coat"], (3, 6, 6, 3))          # одежда
    pygame.draw.rect(img, pal["sleeve"], (2, 6, 1, 3))        # руки
    pygame.draw.rect(img, pal["sleeve"], (9, 6, 1, 3))
    left_leg = 2 if step == 1 else 3                          # на шаге нога короче
    right_leg = 2 if step == 2 else 3
    pygame.draw.rect(img, pal["pants"], (4, 9, 2, left_leg))
    pygame.draw.rect(img, pal["pants"], (6, 9, 2, right_leg))
    return pygame.transform.scale(img, (24, 24))


SPRITES = {
    name: {f: [make_frame(pal, f, s) for s in WALK_STEPS] for f in FACINGS}
    for name, pal in PALETTES.items()
}
SHADOW = pygame.Surface((22, 8), pygame.SRCALPHA)
pygame.draw.ellipse(SHADOW, (0, 0, 0, 90), SHADOW.get_rect())


def facing_to(vec):
    """В какую сторону смотреть, если цель в направлении vec."""
    if abs(vec.x) > abs(vec.y):
        return "right" if vec.x > 0 else "left"
    return "down" if vec.y > 0 else "up"


# --- Плитки карты ---
def floor_tile(kind):
    s = pygame.Surface((TILE, TILE))
    if kind == "wood":
        s.fill((98, 72, 52))
        for i, y in enumerate((0, 8, 16, 24)):
            pygame.draw.line(s, (72, 52, 38), (0, y), (TILE, y))
            x = (6, 20, 12, 26)[i]
            pygame.draw.line(s, (72, 52, 38), (x, y), (x, y + 8))
    elif kind == "checker":
        s.fill((120, 116, 110))
        pygame.draw.rect(s, (74, 76, 86), (0, 0, 16, 16))
        pygame.draw.rect(s, (74, 76, 86), (16, 16, 16, 16))
    else:  # street
        s.fill((52, 55, 62))
        rnd = random.Random(7)
        for _ in range(16):
            c = rnd.choice(((64, 67, 74), (44, 47, 54)))
            s.set_at((rnd.randrange(TILE), rnd.randrange(TILE)), c)
    return s


def wall_tile(kind):
    s = pygame.Surface((TILE, TILE))
    if kind == "brick":
        s.fill((108, 66, 58))
        for i, y in enumerate((0, 8, 16, 24)):
            pygame.draw.line(s, (78, 48, 44), (0, y), (TILE, y))
            for x in range(8 if i % 2 else 0, TILE, 16):
                pygame.draw.line(s, (78, 48, 44), (x, y), (x, y + 8))
    elif kind == "teal":
        s.fill((58, 92, 96))
        for x in range(0, TILE, 8):
            pygame.draw.rect(s, (48, 78, 82), (x, 0, 4, TILE))
    else:  # panel
        s.fill((70, 54, 46))
        for x in range(0, TILE, 8):
            pygame.draw.line(s, (56, 42, 36), (x, 0), (x, TILE))
        pygame.draw.line(s, (92, 72, 60), (0, 0), (TILE, 0))
    return s


_tile_cache = {}


def tile_image(ch, floor, wall):
    key = (ch, floor, wall)
    if key in _tile_cache:
        return _tile_cache[key]
    if ch == " ":
        s = pygame.Surface((TILE, TILE))
        s.fill(BG_COLOR)
    elif ch == "#":
        s = wall_tile(wall)
    elif ch == "w":                                   # окно в стене
        s = wall_tile(wall)
        pygame.draw.rect(s, (60, 45, 36), (5, 5, 22, 18))
        pygame.draw.rect(s, (214, 182, 108), (7, 7, 18, 14))
        pygame.draw.line(s, (60, 45, 36), (16, 7), (16, 21), 2)
        pygame.draw.line(s, (60, 45, 36), (7, 14), (25, 14), 2)
    elif ch in "PD":                                  # дверь здания
        s = wall_tile(wall)
        pygame.draw.rect(s, (52, 36, 28), (5, 2, 22, 30))
        pygame.draw.rect(s, (92, 62, 44), (7, 4, 18, 28))
        pygame.draw.circle(s, GOLD, (22, 19), 2)
    elif ch == ",":                                   # тротуар
        s = pygame.Surface((TILE, TILE))
        s.fill((98, 100, 106))
        pygame.draw.rect(s, (82, 84, 90), (0, 0, TILE, TILE), 1)
    else:
        s = floor_tile(floor)
        if ch == "E":                                 # выход: коврик у двери
            pygame.draw.rect(s, (58, 46, 40), (4, 6, 24, 20))
            pygame.draw.rect(s, (130, 104, 64), (4, 6, 24, 20), 2)
        elif ch == "B":                               # стеллаж
            s.fill((96, 68, 46))
            pygame.draw.line(s, (60, 42, 30), (0, 10), (TILE, 10), 2)
            pygame.draw.line(s, (60, 42, 30), (0, 21), (TILE, 21), 2)
            colors = ((180, 60, 60), (60, 120, 170), (200, 170, 70), (90, 160, 100))
            for i in range(4):
                pygame.draw.rect(s, colors[(i + _tile_cache.get("n", 0)) % 4],
                                 (3 + i * 7, 4, 5, 6))
                pygame.draw.rect(s, colors[(i + 2) % 4], (3 + i * 7, 14, 5, 7))
            _tile_cache["n"] = _tile_cache.get("n", 0) + 1
        elif ch == "C":                               # прилавок
            s.fill((126, 90, 60))
            pygame.draw.rect(s, (170, 126, 86), (0, 0, TILE, 7))
            pygame.draw.rect(s, (84, 58, 40), (0, 27, TILE, 5))
        elif ch == "T":                               # стол
            pygame.draw.rect(s, (150, 108, 74), (3, 3, 26, 26), border_radius=8)
            pygame.draw.rect(s, (90, 62, 42), (3, 3, 26, 26), 2, border_radius=8)
        elif ch == "S":                               # сейф
            pygame.draw.rect(s, (84, 92, 106), (3, 3, 26, 27), border_radius=3)
            pygame.draw.rect(s, (50, 56, 66), (3, 3, 26, 27), 2, border_radius=3)
            pygame.draw.circle(s, (60, 66, 78), (16, 17), 7)
            pygame.draw.circle(s, (190, 190, 198), (16, 17), 7, 2)
            pygame.draw.line(s, (190, 190, 198), (16, 17), (20, 13), 2)
        elif ch == "L":                               # фонарь
            pygame.draw.circle(s, (36, 36, 42), (16, 16), 8)
            pygame.draw.circle(s, (255, 226, 150), (16, 16), 5)
        elif ch == "b":                               # скамейка
            pygame.draw.rect(s, (112, 78, 52), (1, 8, 30, 16), border_radius=3)
            for y in (13, 18):
                pygame.draw.line(s, (80, 56, 38), (2, y), (30, y))
    _tile_cache[key] = s
    return s


# --- Предметы-улики (иконки 20x20) ---
def make_icon(kind):
    s = pygame.Surface((20, 20), pygame.SRCALPHA)
    if kind == "paper":
        pygame.draw.rect(s, (236, 232, 214), (4, 2, 13, 17))
        for y in (6, 9, 12, 15):
            pygame.draw.line(s, (140, 136, 120), (6, y), (15, y))
    elif kind == "watch":
        pygame.draw.circle(s, (200, 170, 90), (10, 10), 8)
        pygame.draw.circle(s, (236, 232, 214), (10, 10), 6)
        pygame.draw.line(s, (60, 50, 40), (10, 10), (10, 6), 1)
        pygame.draw.line(s, (60, 50, 40), (10, 10), (13, 11), 1)
        pygame.draw.line(s, (170, 70, 60), (6, 5), (14, 15), 1)      # трещина
    elif kind == "book":
        pygame.draw.rect(s, (92, 60, 50), (2, 3, 16, 15))
        pygame.draw.rect(s, (60, 40, 34), (2, 3, 3, 15))
        pygame.draw.rect(s, (236, 232, 214), (6, 5, 10, 11))
        for y in (8, 11, 14):
            pygame.draw.line(s, (140, 136, 120), (7, y), (14, y))
    return s


ICONS = {k: make_icon(k) for k in ("paper", "watch", "book")}


# --- Освещение и атмосфера ---
def make_overlay(tint, lights):
    """Тёмная плёнка с «дырами» света от ламп и виньеткой по краям."""
    ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    ov.fill(tint)
    for col, row, radius in lights:
        glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        steps = 24
        for i in range(steps):
            r = int(radius * (1 - i / steps))
            a = int(tint[3] * (i + 1) / steps)
            pygame.draw.circle(glow, (0, 0, 0, a), (radius, radius), r)
        ov.blit(glow, (col * TILE + TILE // 2 - radius, row * TILE + TILE // 2 - radius),
                special_flags=pygame.BLEND_RGBA_SUB)
    vig = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for i in range(0, 120, 4):
        a = int(120 * (1 - i / 120) ** 2)
        pygame.draw.rect(vig, (0, 0, 0, a), (i, i, WIDTH - 2 * i, HEIGHT - 2 * i), 4)
    ov.blit(vig, (0, 0))
    return ov


# --- Локации ---
def grid(w, h, ch):
    return [[ch] * w for _ in range(h)]


def fill(g, x, y, w, h, ch):
    for r in range(y, y + h):
        for c in range(x, x + w):
            g[r][c] = ch


class Location:
    def __init__(self, name, g, floor, wall, tint, lights, doors, objects, signs=(), outline=None,
                 rug=None):
        self.name = name
        self.floor = floor              # тип пола: влияет на звук шагов
        self.grid = g
        self.doors = doors                  # символ двери -> (локация, колонка, строка)
        self.objects = objects              # улики и люди
        self.walls = []                     # прямоугольники стен
        self.door_rects = []                # (прямоугольник, куда ведёт)
        self.surface = pygame.Surface((WIDTH, HEIGHT))
        for r, row in enumerate(g):
            for c, ch in enumerate(row):
                rect = pygame.Rect(c * TILE, r * TILE, TILE, TILE)
                self.surface.blit(tile_image(ch, floor, wall), rect)
                if ch in SOLID:
                    self.walls.append(rect)
                if ch in doors:
                    self.door_rects.append((rect, doors[ch]))
        for text, col, row, w in signs:     # вывески над дверями
            rect = pygame.Rect(col * TILE, row * TILE + 4, w * TILE, TILE - 8)
            pygame.draw.rect(self.surface, (30, 34, 52), rect, border_radius=4)
            pygame.draw.rect(self.surface, GOLD, rect, 2, border_radius=4)
            draw_centered(self.surface, text, FONT_S, GOLD, rect.centerx, rect.y + 3)
        if rug:                             # ковёр на полу
            pygame.draw.rect(self.surface, (92, 40, 44), rug, border_radius=6)
            pygame.draw.rect(self.surface, (150, 112, 70), rug, 3, border_radius=6)
            pygame.draw.rect(self.surface, (70, 30, 34), rug.inflate(-24, -24), 2, border_radius=4)
        if outline:                         # меловой контур на полу
            self.draw_outline(*outline)
        for obj in objects:
            col, row = obj["tile"]
            obj["pos"] = pygame.Vector2(col * TILE + TILE / 2, row * TILE + TILE / 2)
        self.overlay = make_overlay(tint, lights)

    def draw_outline(self, cx, cy):
        chalk = (205, 205, 196)
        pygame.draw.circle(self.surface, chalk, (cx, cy - 44), 8, 2)
        pygame.draw.polygon(self.surface, chalk,
                            [(cx - 9, cy - 34), (cx + 9, cy - 34), (cx + 7, cy), (cx - 7, cy)], 2)
        for a, b in (((cx - 9, cy - 32), (cx - 26, cy - 12)), ((cx + 9, cy - 32), (cx + 26, cy - 14)),
                     ((cx - 7, cy), (cx - 12, cy + 32)), ((cx + 7, cy), (cx + 10, cy + 32))):
            pygame.draw.line(self.surface, chalk, a, b, 2)


def build_pawn():
    g = grid(30, 20, " ")
    fill(g, 5, 4, 20, 12, "#")
    fill(g, 6, 5, 18, 10, ".")
    fill(g, 6, 5, 4, 1, "B")
    fill(g, 11, 5, 8, 1, "B")
    fill(g, 20, 5, 4, 1, "B")
    fill(g, 12, 7, 8, 1, "C")
    fill(g, 8, 9, 2, 1, "T")
    g[9][22] = "S"
    fill(g, 6, 7, 1, 6, "B")             # боковой стеллаж слева
    fill(g, 23, 11, 1, 3, "B")           # и справа
    fill(g, 14, 15, 2, 1, "E")
    objects = [
        {"type": "clue", "id": "watch", "tile": (14, 10)},
        {"type": "clue", "id": "debt_note", "tile": (18, 7)},
        {"type": "clue", "id": "coroner", "tile": (9, 9)},
        {"type": "npc", "id": "officer", "tile": (9, 12), "pal": "officer"},
    ]
    return Location("Ломбард «Золотой Ключ»", g, "wood", "panel", (26, 14, 8, 110),
                    [(15, 10, 300)], {"E": ("street", 7, 5)}, objects, outline=(384, 372),
                    rug=pygame.Rect(9 * TILE, 9 * TILE + 8, 7 * TILE, 5 * TILE - 8))


def draw_road_marks(loc):
    """Пунктирная разметка посреди дороги."""
    for x in range(40, WIDTH - 40, 72):
        pygame.draw.rect(loc.surface, (150, 140, 92), (x, 15 * TILE + 14, 40, 4))


def build_street():
    g = grid(30, 20, ".")
    fill(g, 0, 0, 30, 1, "#")
    fill(g, 0, 19, 30, 1, "#")
    fill(g, 0, 0, 1, 20, "#")
    fill(g, 29, 0, 1, 20, "#")
    fill(g, 3, 1, 10, 4, "#")             # здание ломбарда
    fill(g, 17, 1, 10, 4, "#")            # здание закусочной
    fill(g, 1, 5, 28, 2, ",")             # тротуар
    for c in (4, 5, 9, 10, 18, 19, 24, 25):
        g[2][c] = "w"
    g[4][7] = "P"
    g[4][21] = "D"
    for c in (5, 15, 25):
        g[7][c] = "L"
    fill(g, 12, 11, 3, 1, "b")
    objects = [{"type": "npc", "id": "ed", "tile": (13, 12), "pal": "ed"}]
    lights = [(5, 7, 150), (15, 7, 150), (25, 7, 150), (7, 5, 110), (21, 5, 110)]
    loc = Location("Центральная улица", g, "street", "brick", (8, 10, 30, 105), lights,
                   {"P": ("pawn", 14, 14), "D": ("diner", 14, 14)}, objects,
                   signs=[("ЛОМБАРД", 6, 3, 3), ("У САЛЛИ", 20, 3, 3)])
    draw_road_marks(loc)
    return loc


def build_diner():
    g = grid(30, 20, " ")
    fill(g, 4, 4, 22, 12, "#")
    fill(g, 5, 5, 20, 10, ".")
    fill(g, 8, 5, 12, 1, "B")
    fill(g, 8, 6, 12, 1, "C")
    fill(g, 7, 10, 2, 1, "T")
    fill(g, 19, 10, 2, 1, "T")
    fill(g, 7, 13, 2, 1, "T")
    fill(g, 19, 13, 2, 1, "T")
    fill(g, 14, 15, 2, 1, "E")
    objects = [
        {"type": "clue", "id": "timesheet", "tile": (12, 6)},
        {"type": "npc", "id": "sally", "tile": (21, 6), "pal": "sally"},
        {"type": "npc", "id": "sam", "tile": (10, 10), "pal": "sam"},
    ]
    return Location("Закусочная «У Салли»", g, "checker", "teal", (22, 12, 6, 95),
                    [(15, 9, 320)], {"E": ("street", 21, 5)}, objects)


# --- Игрок ---
class Player:
    def __init__(self, col, row):
        self.pos = pygame.Vector2()
        self.rect = pygame.Rect(0, 0, PLAYER_SIZE, PLAYER_SIZE)
        self.facing = "down"
        self.anim_time = 0
        self.frame = 0
        self.step_event = False       # True в кадре, когда нога коснулась земли
        self.place(col, row)

    def place(self, col, row):
        """Ставит игрока в центр плитки."""
        self.pos.update(col * TILE + TILE / 2, row * TILE + TILE / 2)
        self.rect.center = self.pos

    def read_input(self):
        keys = pygame.key.get_pressed()
        d = pygame.Vector2(0, 0)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            d.x -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            d.x += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            d.y -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            d.y += 1
        if d.length() > 0:
            d = d.normalize()
        return d

    def move(self, d, dt, walls):
        """Двигает игрока и не пускает в стены (сначала X, потом Y)."""
        self.pos.x += d.x * PLAYER_SPEED * dt
        self.rect.centerx = round(self.pos.x)
        for i in self.rect.collidelistall(walls):
            wall = walls[i]
            if self.rect.colliderect(wall):
                if d.x > 0:
                    self.rect.right = wall.left
                elif d.x < 0:
                    self.rect.left = wall.right
                self.pos.x = self.rect.centerx
        self.pos.y += d.y * PLAYER_SPEED * dt
        self.rect.centery = round(self.pos.y)
        for i in self.rect.collidelistall(walls):
            wall = walls[i]
            if self.rect.colliderect(wall):
                if d.y > 0:
                    self.rect.bottom = wall.top
                elif d.y < 0:
                    self.rect.top = wall.bottom
                self.pos.y = self.rect.centery

    def animate(self, d, dt):
        old_frame = self.frame
        if d.length() > 0:
            self.facing = facing_to(d)
            self.anim_time += dt
        else:
            self.anim_time = 0                # стоим: первый кадр
        self.frame = int(self.anim_time * ANIM_FPS) % len(WALK_STEPS)
        # шаг звучит, когда кадр сменился на 1 или 3 (нога опустилась)
        self.step_event = d.length() > 0 and self.frame != old_frame and self.frame in (1, 3)

    def update(self, dt, walls):
        d = self.read_input()
        self.move(d, dt, walls)
        self.animate(d, dt)

    def draw(self, surf):
        surf.blit(SHADOW, (self.rect.centerx - 11, self.rect.bottom - 6))
        surf.blit(SPRITES["detective"][self.facing][self.frame], self.rect)


# --- Игра: состояния и экраны ---
def is_key(event, kscan, key):
    # сверяем и по физической клавише, чтобы работало на любой раскладке
    return event.scancode == kscan or event.key == key


class Game:
    def __init__(self):
        self.locations = {}
        self.reset(first=True)

    def reset(self, first=False):
        self.locations = {"pawn": build_pawn(), "street": build_street(), "diner": build_diner()}
        self.loc_key = "street"
        self.loc = self.locations["street"]
        self.player = Player(14, 16)
        self.collected = []           # id найденных улик по порядку
        self.state = "intro" if first else "play"
        self.message = None           # окно с описанием улики
        self.dialog = None            # текущий разговор
        self.selected_clue = None     # улика, выбранная в блокноте
        self.accused = None           # кого выбрали для ареста
        self.buttons = []             # кнопки на экране (заполняются при рисовании)
        self.time = 0

    # --- Логика ---
    def go_to(self, key, col, row):
        self.loc_key = key
        self.loc = self.locations[key]
        self.player.place(col, row)
        sounds.play("door")

    def collect(self, clue_id):
        if clue_id not in self.collected:
            self.collected.append(clue_id)
            sounds.play("pickup")

    def nearest_object(self):
        best, best_d = None, INTERACT_DIST
        pc = pygame.Vector2(self.player.rect.center)
        for obj in self.loc.objects:
            if obj["type"] == "clue" and obj["id"] in self.collected:
                continue
            d = pc.distance_to(obj["pos"])
            if d < best_d:
                best, best_d = obj, d
        return best

    def interact(self):
        obj = self.nearest_object()
        if obj is None:
            return
        if obj["type"] == "clue":
            clue = case.CLUES[obj["id"]]
            self.collect(obj["id"])
            self.message = {"title": clue["name"], "text": clue["text"]}
            self.state = "message"
        else:
            w = case.WITNESSES[obj["id"]]
            self.dialog = {"id": obj["id"], "answer": w["greeting"], "new": None, "asked": set()}
            self.state = "dialog"

    def ask(self, i):
        w = case.WITNESSES[self.dialog["id"]]
        topics = w["topics"]
        if i >= len(topics):
            return
        topic = topics[i]
        sounds.play("blip")
        self.dialog["answer"] = topic["a"]
        self.dialog["asked"].add(i)
        self.dialog["new"] = None
        clue_id = topic.get("clue")
        if clue_id and clue_id not in self.collected:
            self.collect(clue_id)
            self.dialog["new"] = case.CLUES[clue_id]["name"]

    def suspect_info(self, sid):
        alibi = [case.CLUES[c]["name"] for c in self.collected if sid in case.CLUES[c]["excludes"]]
        against = [case.CLUES[c]["name"] for c in self.collected if sid in case.CLUES[c]["implicates"]]
        return alibi, against

    def verdict(self):
        guess = self.accused
        against = [c for c in self.collected if guess in case.CLUES[c]["implicates"]]
        alibi = [c for c in self.collected if guess in case.CLUES[c]["excludes"]]
        if guess == case.KILLER:
            key = "win" if len(against) >= case.STRONG_CASE_MIN else "weak"
        else:
            key = "wrong_alibi" if alibi else "wrong"
        e = case.ENDINGS[key]
        name = case.SUSPECTS[guess]["name"]
        return key, e["title"], e["text"].format(name=name)

    # --- События ---
    def handle(self, event):
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action in self.buttons:
                if rect.collidepoint(event.pos):
                    self.on_click(action)
                    return
            if self.state == "intro":
                self.start_game()
            elif self.state == "message":
                self.state = "play"
        if event.type != pygame.KEYDOWN:
            return
        esc = is_key(event, pygame.KSCAN_ESCAPE, pygame.K_ESCAPE)
        confirm = (is_key(event, pygame.KSCAN_E, pygame.K_e) or event.key in (pygame.K_RETURN, pygame.K_SPACE))
        tab = is_key(event, pygame.KSCAN_TAB, pygame.K_TAB)
        if is_key(event, pygame.KSCAN_M, pygame.K_m):      # M: музыка вкл/выкл
            sounds.toggle_music()
            return
        if self.state == "intro":
            if esc:
                pygame.quit()
                sys.exit()
            self.start_game()
        elif self.state == "play":
            if confirm:
                self.interact()
            elif tab:
                sounds.play("page")
                self.state = "evidence"
        elif self.state == "message":
            if confirm or esc:
                self.state = "play"
        elif self.state == "dialog":
            if esc:
                self.state = "play"
            elif pygame.K_1 <= event.key <= pygame.K_9:
                self.ask(event.key - pygame.K_1)
        elif self.state == "evidence":
            if tab or esc:
                sounds.play("page")
                self.state = "play"
        elif self.state == "accuse":
            if esc:
                self.state = "evidence"
        elif self.state == "ending":
            if is_key(event, pygame.KSCAN_R, pygame.K_r):
                self.reset()
            elif esc:
                pygame.quit()
                sys.exit()

    def start_game(self):
        self.state = "play"
        sounds.play("click")
        sounds.start_music()

    def on_click(self, action):
        kind = action[0]
        if kind != "arrest":
            sounds.play("click")
        if kind == "ask":
            self.ask(action[1])
        elif kind == "end_dialog":
            self.state = "play"
        elif kind == "select_clue":
            self.selected_clue = action[1]
        elif kind == "to_accuse":
            self.state = "accuse"
        elif kind == "back":
            self.state = "evidence"
        elif kind == "pick":
            self.accused = action[1]
        elif kind == "arrest" and self.accused:
            self.state = "ending"
            sounds.play("win" if self.verdict()[0] == "win" else "lose")

    # --- Обновление ---
    def update(self, dt):
        self.time += dt
        if self.state != "play":
            return
        self.player.update(dt, self.loc.walls)
        if self.player.step_event:
            sounds.play("step_street" if self.loc.floor == "street" else "step_wood")
        for rect, (key, col, row) in self.loc.door_rects:
            if self.player.rect.colliderect(rect):
                self.go_to(key, col, row)
                break

    # --- Рисование ---
    def draw(self):
        self.buttons = []
        if self.state in ("play", "message", "dialog"):
            self.draw_world()
            if self.state == "message":
                self.draw_message()
            elif self.state == "dialog":
                self.draw_dialog()
        elif self.state == "intro":
            self.draw_intro()
        elif self.state == "evidence":
            self.draw_evidence()
        elif self.state == "accuse":
            self.draw_accuse()
        elif self.state == "ending":
            self.draw_ending()

    def draw_world(self):
        screen.blit(self.loc.surface, (0, 0))
        entities = []
        for obj in self.loc.objects:
            if obj["type"] == "clue":
                if obj["id"] not in self.collected:
                    self.draw_clue(obj)
            else:
                entities.append((obj["pos"].y, obj))
        entities.append((self.player.rect.centery, None))
        for _, obj in sorted(entities, key=lambda e: e[0]):
            if obj is None:
                self.player.draw(screen)
            else:
                self.draw_npc(obj)
        screen.blit(self.loc.overlay, (0, 0))
        self.draw_hud()

    def draw_clue(self, obj):
        clue = case.CLUES[obj["id"]]
        x, y = obj["pos"]
        pulse = 13 + 2 * math.sin(self.time * 4)
        pygame.draw.circle(screen, (255, 236, 150), (int(x), int(y)), int(pulse), 1)
        icon = ICONS.get(clue["icon"] or "paper")
        screen.blit(icon, (x - 10, y - 10))

    def draw_npc(self, obj):
        pos = obj["pos"]
        facing = facing_to(pygame.Vector2(self.player.rect.center) - pos)
        rect = pygame.Rect(0, 0, PLAYER_SIZE, PLAYER_SIZE)
        rect.center = pos
        screen.blit(SHADOW, (rect.centerx - 11, rect.bottom - 6))
        screen.blit(SPRITES[obj["pal"]][facing][0], rect)

    def draw_hud(self):
        name = FONT.render(self.loc.name, True, INK)
        r = pygame.Rect(12, 10, name.get_width() + 24, 34)
        panel(screen, r)
        screen.blit(name, (r.x + 12, r.y + 6))
        txt = f"Улики: {len(self.collected)}/{len(case.CLUES)}"
        img = FONT.render(txt, True, GOLD)
        r = pygame.Rect(WIDTH - img.get_width() - 36, 10, img.get_width() + 24, 34)
        panel(screen, r)
        screen.blit(img, (r.x + 12, r.y + 6))
        bar = pygame.Rect(0, HEIGHT - 30, WIDTH, 30)
        panel(screen, bar, (14, 16, 22, 215), (14, 16, 22), 0)
        draw_centered(screen, "Стрелки / WASD — ходьба     E — осмотреть, говорить     Tab — блокнот     M — музыка",
                      FONT_S, DIM, WIDTH // 2, HEIGHT - 26)
        if self.state == "play":
            obj = self.nearest_object()
            if obj:
                label = "E — осмотреть" if obj["type"] == "clue" else "E — поговорить"
                img = FONT_S.render(label, True, INK)
                r = pygame.Rect(0, 0, img.get_width() + 20, 26)
                r.center = (obj["pos"].x, obj["pos"].y - 30)
                r.clamp_ip(screen.get_rect())
                panel(screen, r, (20, 22, 30, 235), GOLD, 6)
                screen.blit(img, (r.x + 10, r.y + 4))

    def dim(self, alpha=150):
        s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, alpha))
        screen.blit(s, (0, 0))

    def draw_message(self):
        self.dim()
        r = pygame.Rect(150, 180, 660, 280)
        panel(screen, r)
        draw_text(screen, "Найдена улика", FONT_S, DIM, r.x + 24, r.y + 18)
        draw_text(screen, self.message["title"], FONT_B, GOLD, r.x + 24, r.y + 42)
        draw_text(screen, self.message["text"], FONT, INK, r.x + 24, r.y + 92, r.w - 48, 6)
        draw_text(screen, "Улика записана в блокнот (Tab).   E — продолжить", FONT_S, DIM,
                  r.x + 24, r.bottom - 34)

    def draw_dialog(self):
        self.dim(110)
        w = case.WITNESSES[self.dialog["id"]]
        r = pygame.Rect(24, 246, 912, 354)
        panel(screen, r)
        draw_text(screen, w["name"], FONT_B, GOLD, r.x + 20, r.y + 12)
        draw_text(screen, w["role"], FONT_S, DIM, r.x + 20 + FONT_B.size(w["name"])[0] + 14, r.y + 18)
        draw_text(screen, self.dialog["answer"], FONT, INK, r.x + 20, r.y + 52, r.w - 40, 4)
        if self.dialog["new"]:
            draw_text(screen, f"Новая улика в блокноте: {self.dialog['new']}", FONT_S, GOOD,
                      r.x + 20, r.y + 172)
        y = r.y + 204
        for i, topic in enumerate(w["topics"]):
            rect = pygame.Rect(r.x + 16, y, r.w - 32, 30)
            mark = "  (задан)" if i in self.dialog["asked"] else ""
            button(screen, rect, f"{i + 1}. {topic['q']}{mark}", FONT)
            self.buttons.append((rect, ("ask", i)))
            y += 34
        rect = pygame.Rect(r.x + 16, y, r.w - 32, 30)
        button(screen, rect, "Закончить разговор (Esc)", FONT)
        self.buttons.append((rect, ("end_dialog",)))

    def draw_intro(self):
        screen.fill(BG_COLOR)
        big = pygame.transform.scale(SPRITES["detective"]["down"][0], (168, 168))
        screen.blit(big, (90, 230))
        draw_centered(screen, case.TITLE, FONT_H, GOLD, WIDTH // 2, 50)
        draw_centered(screen, case.SUBTITLE, FONT, DIM, WIDTH // 2, 108)
        y = 170
        for para in case.INTRO:
            y = draw_text(screen, para, FONT, INK, 330, y, 580, 4) + 12
        y += 10
        draw_text(screen, "Управление", FONT_B, GOLD, 330, y)
        y += 36
        for line in ("Стрелки или WASD — ходить",
                     "E — осмотреть предмет или заговорить",
                     "Tab — блокнот с уликами и подозреваемыми",
                     "Мышь — выбирать вопросы и подозреваемых"):
            y = draw_text(screen, line, FONT, INK, 330, y)
        if int(self.time * 2) % 2 == 0:
            draw_centered(screen, "Нажми любую клавишу, чтобы начать", FONT, GOLD, WIDTH // 2, 580)

    def draw_evidence(self):
        screen.fill((16, 18, 26))
        draw_text(screen, "Блокнот детектива", FONT_H, GOLD, 24, 10)
        left = pygame.Rect(24, 70, 420, 488)
        panel(screen, left)
        draw_text(screen, f"Улики ({len(self.collected)}/{len(case.CLUES)})", FONT_B, GOLD,
                  left.x + 16, left.y + 12)
        y = left.y + 50
        for i in range(len(case.CLUES)):
            rect = pygame.Rect(left.x + 12, y, left.w - 24, 30)
            if i < len(self.collected):
                cid = self.collected[i]
                button(screen, rect, case.CLUES[cid]["name"], FONT, True, self.selected_clue == cid)
                self.buttons.append((rect, ("select_clue", cid)))
            else:
                button(screen, rect, "???", FONT, False)
            y += 34
        y += 10
        if self.selected_clue:
            draw_text(screen, case.CLUES[self.selected_clue]["text"], FONT_S, INK,
                      left.x + 16, y, left.w - 32, 4)
        else:
            draw_text(screen, "Выбери улику, чтобы перечитать её описание.", FONT_S, DIM,
                      left.x + 16, y, left.w - 32)
        right = pygame.Rect(460, 70, 476, 488)
        panel(screen, right)
        draw_text(screen, "Подозреваемые", FONT_B, GOLD, right.x + 16, right.y + 12)
        y = right.y + 50
        for sid, s in case.SUSPECTS.items():
            card = pygame.Rect(right.x + 12, y, right.w - 24, 138)
            panel(screen, card, (30, 32, 42, 240), (80, 76, 66), 8)
            draw_text(screen, s["name"], FONT_B, INK, card.x + 12, card.y + 8)
            yy = draw_text(screen, s["bio"], FONT_S, DIM, card.x + 12, card.y + 38, card.w - 24, 2)
            alibi, against = self.suspect_info(sid)
            if alibi:
                yy = draw_text(screen, "Алиби подтверждено: " + ", ".join(alibi), FONT_S, GOOD,
                               card.x + 12, yy + 2, card.w - 24, 2)
            if against:
                draw_text(screen, "Улики против: " + ", ".join(against), FONT_S, BAD,
                          card.x + 12, yy + 2, card.w - 24, 2)
            if not alibi and not against:
                draw_text(screen, "Пока ничего не известно.", FONT_S, DIM, card.x + 12, yy + 2)
            y += 146
        rect = pygame.Rect(24, 568, 912, 54)
        button(screen, rect, "Выдвинуть обвинение →", FONT_B, center=True)
        self.buttons.append((rect, ("to_accuse",)))
        draw_text(screen, "Tab / Esc — вернуться в игру", FONT_S, DIM, 640, 20)

    def draw_accuse(self):
        screen.fill((16, 18, 26))
        draw_centered(screen, "Кого арестовать?", FONT_H, GOLD, WIDTH // 2, 30)
        draw_centered(screen, "Решение окончательное. Подумай, на что указывают улики.", FONT, DIM,
                      WIDTH // 2, 92)
        x = 30
        for sid, s in case.SUSPECTS.items():
            card = pygame.Rect(x, 150, 280, 290)
            chosen = self.accused == sid
            hover = card.collidepoint(pygame.mouse.get_pos())
            panel(screen, card, (54, 48, 36, 245) if (chosen or hover) else (30, 32, 42, 240),
                  GOLD if chosen else BORDER, 10)
            draw_text(screen, s["name"], FONT_B, INK, card.x + 16, card.y + 16, card.w - 32)
            yy = draw_text(screen, s["bio"], FONT_S, DIM, card.x + 16, card.y + 56, card.w - 32, 4)
            alibi, against = self.suspect_info(sid)
            if alibi:
                yy = draw_text(screen, "Алиби: " + ", ".join(alibi), FONT_S, GOOD,
                               card.x + 16, yy + 8, card.w - 32, 4)
            if against:
                draw_text(screen, "Против: " + ", ".join(against), FONT_S, BAD,
                          card.x + 16, yy + 8, card.w - 32, 4)
            self.buttons.append((card, ("pick", sid)))
            x += 310
        rect = pygame.Rect(330, 480, 300, 60)
        button(screen, rect, "Арестовать", FONT_B, self.accused is not None, center=True)
        if self.accused:
            self.buttons.append((rect, ("arrest",)))
        rect = pygame.Rect(30, 574, 260, 44)
        button(screen, rect, "← Назад (Esc)", FONT)
        self.buttons.append((rect, ("back",)))

    def draw_ending(self):
        screen.fill((14, 16, 22))
        key, title, text = self.verdict()
        color = GOOD if key == "win" else (GOLD if key == "weak" else BAD)
        draw_centered(screen, title, FONT_H, color, WIDTH // 2, 120)
        draw_text(screen, text, FONT, INK, 130, 220, 700, 8)
        draw_centered(screen, f"Найдено улик: {len(self.collected)} из {len(case.CLUES)}", FONT, DIM,
                      WIDTH // 2, 460)
        draw_centered(screen, "R — сыграть снова      Esc — выход", FONT, GOLD, WIDTH // 2, 540)


# --- Главный цикл ---
def main():
    game = Game()
    while True:
        dt = min(clock.tick(FPS) / 1000, 0.05)    # ограничиваем скачки при лагах
        for event in pygame.event.get():
            game.handle(event)
        game.update(dt)
        game.draw()
        pygame.display.update()


if __name__ == "__main__":
    main()
