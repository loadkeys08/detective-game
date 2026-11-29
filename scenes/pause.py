# Меню паузы: выход с карты в любой момент, блокнот, возврат в главное меню.
import pygame

from core import keys
from engine import audio, ui
from settings import DIM, GOLD, HEIGHT, WIDTH

ITEMS = [("Продолжить", "resume"), ("Совет напарника", "hint"), ("Справочник", "guide"), ("Настройки", "settings"),
         ("Уехать отсюда", "travel"), ("Блокнот и доска", "notebook"), ("Сохранить и выйти в меню", "menu")]


class PauseScene:
    def __init__(self, game, back):
        self.g, self.back, self.sel = game, back, 0
        self.rects = [pygame.Rect(WIDTH // 2 - 200, 240 + i * 58, 400, 48) for i in range(len(ITEMS))]

    def choose(self, i):
        action = ITEMS[i][1]
        audio.play("click")
        if action == "resume":
            self.g.scene = self.back
        elif action == "hint":
            from scenes.hint import HintScene
            self.g.scene = HintScene(self.g, self)
        elif action == "guide":
            from scenes.tip import GuideScene
            self.g.scene = GuideScene(self.g, self)
        elif action == "settings":
            from scenes.settings import SettingsScene
            self.g.scene = SettingsScene(self.g, self)
        elif action == "travel":
            self.g.open_travel()
        elif action == "notebook":
            self.g.open_notebook()
        else:
            self.g.state.save()
            self.g.to_menu()

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.scene = self.back
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = (self.sel + 1) % len(ITEMS)
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.sel = (self.sel - 1) % len(ITEMS)
            elif keys.confirm(event):
                self.choose(self.sel)
            elif pygame.K_1 <= event.key <= pygame.K_7:
                self.choose(event.key - pygame.K_1)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.choose(i)

    def update(self, dt):
        pass

    def draw(self, screen):
        self.back.draw(screen)                       # карта остаётся позади, приглушённая
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((8, 10, 16, 215))
        screen.blit(veil, (0, 0))
        ui.centered(screen, "Пауза", "h", GOLD, WIDTH // 2, 150)
        st = self.g.state
        ui.centered(screen, f"{st.date_text()}    осталось дней: {st.days_left()}    улик: {len(st.clues)}",
                    "m", DIM, WIDTH // 2, 212)
        for i, (label, _) in enumerate(ITEMS):
            ui.button(screen, self.rects[i], f"{i + 1}. {label}", True, self.sel == i)
        ui.centered(screen, "Esc: вернуться на карту", "s", DIM, WIDTH // 2, HEIGHT - 50)
