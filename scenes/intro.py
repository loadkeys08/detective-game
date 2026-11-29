# Главное меню: ночная улица под дождём, название, пункты меню, выбор сложности, учебное дело.
import math

import pygame

from core import keys
from engine import audio, ui
from settings import DIFFICULTY, DIM, GOLD, HEIGHT, INK, WIDTH
from systems.state import GameState

ACT_NAMES = {0: "Учебное дело", 1: "Акт I", 2: "Акт II", 3: "Акт III"}
DIFF_TEXT = {
    1: ["Срок акта I: 28 дней.", "Подсказки в допросе называют, чего не хватает.",
        "Золотые точки на карте поездок.", "Совет напарника: полдня."],
    2: ["Срок акта I: 18 дней.", "В допросе только язык тела.",
        "Без точек на карте и подсказок о парах улик.", "Совет напарника: день, не больше трёх за акт."],
}
CONTROLS = [("Стрелки или WASD", "ходить"), ("E", "говорить, осматривать, садиться в машину"),
            ("Shift", "осмотреться: подсветить всё вокруг"), ("Tab", "блокнот, ещё раз Tab: доска"),
            ("Z", "в блокноте: вкладка «Зацепки»"), ("E в блокноте", "сопоставить две записи"),
            ("1 2 3 4", "в допросе: подбодрить, надавить, дать время, показать улику"),
            ("Q W R T Y U", "в допросе: вопросы"), ("Esc", "пауза: совет, справочник, настройки, выезд"),
            ("M", "музыка"), ("F11", "полный экран или окно")]
_bg = {}


def background():
    """Ночная улица из акта I: рисуется один раз."""
    if "lv" not in _bg:
        from world.act1 import build_street
        _bg["lv"] = build_street(True)
    return _bg["lv"]


class IntroScene:
    def __init__(self, game):
        self.g = game
        self.saved = GameState.load()
        self.mode = "main"              # main, diff, tutorial, controls
        self.sel, self.diff = 0, 1
        self.rects = []
        self.t = 0.0
        self.items = ([("Продолжить", "continue")] if self.saved else []) + [
            ("Новая игра", "new"), ("Настройки", "settings"), ("Управление", "controls"), ("Выход", "quit")]

    # --- Действия ---
    def activate(self, action):
        audio.play("click")
        if action == "continue":
            self.g.continue_game()
        elif action == "new":
            self.mode, self.sel = "diff", 0
        elif action == "settings":
            from scenes.settings import SettingsScene
            self.g.scene = SettingsScene(self.g, self)
        elif action == "controls":
            self.mode = "controls"
        elif action == "quit":
            self.g.quit()

    def options(self):
        if self.mode == "main":
            return len(self.items)
        return 2 if self.mode in ("diff", "tutorial") else 0

    def choose(self, i):
        if self.mode == "main":
            self.activate(self.items[i][1])
        elif self.mode == "diff":
            self.diff, self.mode, self.sel = i + 1, "tutorial", 0
            audio.play("click")
        elif self.mode == "tutorial":
            audio.play("click")
            if i == 0:
                self.g.start_tutorial(self.diff)
            else:
                self.g.start(self.diff, intro=True)

    def back(self):
        audio.play("page")
        self.mode, self.sel = ("diff", self.diff - 1) if self.mode == "tutorial" else ("main", 0)

    def handle(self, event):
        n = self.options()
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                if self.mode == "main":
                    self.g.quit()
                else:
                    self.back()
            elif self.mode == "controls":
                if keys.confirm(event):
                    self.back()
            elif event.key in (pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT, pygame.K_d) and n:
                self.sel = (self.sel + 1) % n
                audio.play("tick")
            elif event.key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT, pygame.K_a) and n:
                self.sel = (self.sel - 1) % n
                audio.play("tick")
            elif keys.confirm(event) and n:
                self.choose(self.sel)
            elif self.mode == "diff" and event.key in (pygame.K_1, pygame.K_2):
                self.choose(event.key - pygame.K_1)
        elif event.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos) and self.sel != i:
                    self.sel = i
                    audio.play("tick")
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.mode == "controls":
                self.back()
                return
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.choose(i)
                    return
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3 and self.mode != "main":
            self.back()

    def update(self, dt):
        self.t += dt
        lv = background()
        if lv.weather:
            lv.weather.update(dt)

    # --- Рисование ---
    def draw_bg(self, screen):
        lv = background()
        span = lv.surface.get_width() - WIDTH
        x = int(span * (0.5 + 0.5 * math.sin(self.t * 0.035)))
        y = int((lv.surface.get_height() - HEIGHT) * 0.55)
        screen.blit(lv.surface, (-x, -y))
        screen.blit(lv.overlay, (0, 0))
        if lv.weather:
            lv.weather.draw(screen)
        shade = _bg.get("shade")
        if shade is None:                           # тёмный градиент слева: там меню
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            for i in range(WIDTH):
                a = int(235 * max(0.0, 1 - i / 820) ** 1.3 + 60)
                pygame.draw.line(shade, (6, 8, 14, min(255, a)), (i, 0), (i, HEIGHT))
            _bg["shade"] = shade
        screen.blit(shade, (0, 0))

    def draw_title(self, screen):
        title = ui.F["title"].render("ХОЛОДНЫЙ СЛЕД", True, GOLD)
        shadow = ui.F["title"].render("ХОЛОДНЫЙ СЛЕД", True, (0, 0, 0))
        screen.blit(shadow, (104, 94))
        screen.blit(title, (100, 90))
        ui.text(screen, "СЕВЕРО-ЗАПАД США · 1974–1977", "mono", DIM, 104, 90 + title.get_height() + 4)

    def draw(self, screen):
        self.draw_bg(screen)
        self.draw_title(screen)
        self.rects = []
        getattr(self, "draw_" + self.mode)(screen)

    def item(self, screen, i, x, y, label, sub=None):
        on = i == self.sel
        r = pygame.Rect(x - 16, y - 6, 420, 50 if not sub else 70)
        if on:
            glow = pygame.Surface(r.size, pygame.SRCALPHA)
            glow.fill((222, 184, 98, 26))
            screen.blit(glow, r.topleft)
            pygame.draw.rect(screen, GOLD, (r.x, r.y + 8, 4, r.h - 16))
        ui.text(screen, label, "b", GOLD if on else INK, x, y)
        if sub:
            ui.text(screen, sub, "s", DIM, x, y + 34)
        self.rects.append(r)

    def draw_main(self, screen):
        y = 300
        for i, (label, action) in enumerate(self.items):
            sub = None
            if action == "continue":
                s = self.saved
                chap = f", глава {s.chapter}" if s.act in (2, 3) else ""
                sub = f"{ACT_NAMES.get(s.act, '')}{chap} · {s.date_text()} · улик: {len(s.clues)}"
            self.item(screen, i, 120, y, label, sub)
            y += 74 if sub else 56
        ui.text(screen, "Стрелки или мышь, Enter: выбрать", "s", DIM, 120, y + 16)

    def draw_diff(self, screen):
        ui.text(screen, "Сложность", "b", INK, 120, 270)
        for i in (0, 1):
            name, days = DIFFICULTY[i + 1]
            r = pygame.Rect(120 + i * 400, 320, 370, 260)
            on = i == self.sel
            ui.panel(screen, r, (40, 36, 28, 240) if on else (18, 20, 28, 225), GOLD if on else (90, 84, 70), 10)
            ui.text(screen, f"{i + 1}. {name}", "b", GOLD if on else INK, r.x + 22, r.y + 18)
            y = r.y + 66
            for line in DIFF_TEXT[i + 1]:
                y = ui.text(screen, "· " + line, "s", INK if on else DIM, r.x + 22, y, r.w - 44, 3) + 6
            self.rects.append(r)
        ui.text(screen, "Выбор нельзя поменять до конца игры.  Esc: назад", "s", DIM, 120, 600)

    def draw_tutorial(self, screen):
        ui.text(screen, "Учебное дело", "b", INK, 120, 270)
        ui.text(screen, "Сентябрь 1973 года, первый день в участке. Угнана машина. Дело на 10-15 минут "
                        "объясняет все приёмы работы. Время в нём не идёт.", "m", INK, 120, 316, 720, 5)
        for i, label in enumerate(("Пройти учебное дело", "Сразу к делу")):
            self.item(screen, i, 120, 440 + i * 56, label)
        ui.text(screen, "Esc: назад", "s", DIM, 120, 570)

    def draw_controls(self, screen):
        ui.text(screen, "Управление", "b", INK, 120, 250)
        y = 296
        for k, v in CONTROLS:
            ui.text(screen, k, "m", GOLD, 120, y)
            ui.text(screen, v, "m", INK, 380, y)
            y += 32
        ui.text(screen, "Enter или Esc: назад", "s", DIM, 120, y + 14)
