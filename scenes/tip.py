# Памятка на машинописном листе (печатается по буквам) и справочник со всеми встреченными памятками.
import random

import pygame

from content.tips import ORDER, TIPS
from core import keys
from engine import audio, ui
from settings import DIM, GOLD, HEIGHT, WIDTH

PAPER = (232, 223, 199)
INK_P = (44, 38, 32)
STAMP = (150, 52, 40)
_paper_cache = {}


def paper(size):
    """Лист бумаги с крапинками и тёмным краем (рисуется один раз на размер)."""
    if size not in _paper_cache:
        w, h = size
        s = pygame.Surface(size, pygame.SRCALPHA)
        s.fill(PAPER + (255,))
        rnd = random.Random(w * 7 + h)
        for _ in range(w * h // 90):                 # крапинки: старая бумага
            x, y = rnd.randrange(w), rnd.randrange(h)
            c = rnd.randint(-22, 10)
            s.set_at((x, y), tuple(max(0, min(255, v + c)) for v in PAPER) + (255,))
        for i in range(10):                           # потемнение к краям
            edge = pygame.Surface((w - i * 2, h - i * 2), pygame.SRCALPHA)
            pygame.draw.rect(edge, (120, 100, 70, 14), edge.get_rect(), 1)
            s.blit(edge, (i, i))
        _paper_cache[size] = s
    return _paper_cache[size]


def draw_sheet(screen, rect, title, lines, shown=None, stamp="ПАМЯТКА"):
    """Лист с заголовком и строками. shown - сколько букв уже напечатано (None - всё)."""
    shadow = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    shadow.fill((0, 0, 0, 110))
    screen.blit(shadow, (rect.x + 8, rect.y + 10))
    screen.blit(paper(rect.size), rect.topleft)
    # скрепка
    pygame.draw.rect(screen, (150, 152, 160), (rect.x + 34, rect.y - 14, 14, 44), 3, border_radius=7)
    # штамп
    st = ui.F["mono_b"].render(stamp, True, STAMP)
    st = pygame.transform.rotate(st, 6)
    box = st.get_rect(topright=(rect.right - 26, rect.y + 16))
    pygame.draw.rect(screen, STAMP, box.inflate(14, 6), 2, border_radius=4)
    screen.blit(st, box)
    y = ui.text(screen, title, "mono_b", INK_P, rect.x + 70, rect.y + 28) + 10
    pygame.draw.line(screen, (150, 130, 100), (rect.x + 70, y), (rect.right - 40, y), 1)
    y += 14
    left = shown
    for line in lines:
        text = line if left is None else line[:max(0, left)]
        if left is not None:
            left -= len(line)
        y = ui.text(screen, "— " + text if text else "", "mono", INK_P, rect.x + 70, y, rect.w - 120, 5) + 8
        if left is not None and left <= 0:
            break
    return y


def sheet_height(lines, width):
    n = sum(len(ui.wrap("— " + line, ui.F["mono"], width - 120)) for line in lines)
    return 130 + n * (ui.F["mono"].get_height() + 5) + len(lines) * 8 + 40


class TipScene:
    """Памятка поверх текущей сцены. Enter: допечатать сразу, потом закрыть."""
    SPEED = 160            # букв в секунду

    def __init__(self, game, tid, back):
        self.g, self.back = game, back
        self.title, self.lines = TIPS[tid]
        self.total = sum(len(line) for line in self.lines)
        self.t, self.typed, self.click = 0.0, 0.0, 0
        audio.play("page")

    def done_typing(self):
        return self.typed >= self.total

    def handle(self, event):
        if event.type == pygame.KEYDOWN and (keys.confirm(event) or keys.escape(event)):
            if not self.done_typing() and not keys.escape(event):
                self.typed = self.total
                audio.play("bell")
            else:
                audio.play("click")
                self.g.scene = self.back

    def update(self, dt):
        self.t += dt
        if not self.done_typing():
            self.typed = min(self.total, self.typed + self.SPEED * dt)
            n = int(self.typed) // 4
            if n != self.click:
                self.click = n
                audio.play("type")
            if self.done_typing():
                audio.play("bell")

    def draw(self, screen):
        self.back.draw(screen)
        ui.dim(screen, 150)
        w = 820
        h = sheet_height(self.lines, w)
        k = min(1.0, self.t / 0.25)                     # лист выезжает снизу
        rect = pygame.Rect(WIDTH // 2 - w // 2, int((HEIGHT - h) // 2 + (1 - k) ** 2 * 120), w, h)
        draw_sheet(screen, rect, self.title, self.lines, int(self.typed))
        if self.done_typing():
            ui.centered(screen, "Enter: понятно.  Все памятки потом лежат в справочнике (Esc, пауза)", "s",
                        GOLD if int(self.t * 2) % 2 == 0 else DIM, WIDTH // 2, rect.bottom + 18)


class GuideScene:
    """Справочник: все памятки, которые игрок уже встречал."""

    def __init__(self, game, back):
        self.g, self.back = game, back
        seen = set(getattr(game.state, "tips", []))
        self.items = [t for t in ORDER if t in seen]
        self.sel = 0
        self.rects = []

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.scene = self.back
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = min(len(self.items) - 1, self.sel + 1)
                audio.play("click")
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.sel = max(0, self.sel - 1)
                audio.play("click")
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.sel = i
                    audio.play("page")

    def update(self, dt):
        pass

    def draw(self, screen):
        screen.fill((16, 18, 26))
        ui.text(screen, "Справочник", "h", GOLD, 40, 14)
        ui.text(screen, "Все памятки, которые вы уже видели.  Стрелки или мышь: выбрать.  Esc: назад", "s", DIM, 40, 80)
        self.rects = []
        y = 116
        for i, tid in enumerate(self.items):
            r = pygame.Rect(40, y, 330, 34)
            ui.button(screen, r, TIPS[tid][0], True, i == self.sel, "s")
            self.rects.append(r)
            y += 38
        if not self.items:
            ui.text(screen, "Пока пусто.", "m", DIM, 40, y)
            return
        title, lines = TIPS[self.items[self.sel]]
        w = 820
        rect = pygame.Rect(410, 120, w, min(560, sheet_height(lines, w)))
        draw_sheet(screen, rect, title, lines, None, "СПРАВКА")
