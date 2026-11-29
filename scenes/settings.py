# Настройки: экран, музыка, голоса, скорость текста. Открываются из главного меню и из паузы.
import pygame

from core import keys
from engine import audio, prefs, ui
from settings import DIM, GOLD, HEIGHT, INK, WIDTH


class SettingsScene:
    ROWS = ("screen", "music", "voices", "speed", "back")

    def __init__(self, game, back):
        self.g, self.back, self.sel = game, back, 0
        self.rects = []
        self.t = 0.0

    def value(self, row):
        if row == "screen":
            return "Полный экран" if prefs.get("fullscreen") else "В окне"
        if row == "music":
            return "Вкл" if audio.is_on() or not audio._enabled and prefs.get("music") else "Выкл"
        if row == "voices":
            return "Вкл" if prefs.get("voices") else "Выкл"
        if row == "speed":
            return prefs.SPEEDS[prefs.get("text_speed")][0]
        return ""

    def label(self, row):
        return {"screen": "Экран", "music": "Музыка", "voices": "Голоса персонажей",
                "speed": "Скорость текста", "back": "Назад"}[row]

    def change(self, row, step=1):
        if row == "screen":
            self.g.toggle_fullscreen()
        elif row == "music":
            audio.toggle_music()
            prefs.set("music", audio.is_on())
        elif row == "voices":
            prefs.set("voices", not prefs.get("voices"))
            if prefs.get("voices"):                 # пример голоса, чтобы было слышно, что включилось
                from engine.voice import Speaker
                Speaker("sample", {}).on_chars("ааааааааа", True)
        elif row == "speed":
            prefs.set("text_speed", (prefs.get("text_speed") + step) % len(prefs.SPEEDS))
        else:
            self.g.scene = self.back
            return
        audio.play("click")

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.scene = self.back
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = (self.sel + 1) % len(self.ROWS)
                audio.play("tick")
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.sel = (self.sel - 1) % len(self.ROWS)
                audio.play("tick")
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.change(self.ROWS[self.sel], -1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d) or keys.confirm(event):
                self.change(self.ROWS[self.sel], 1)
        elif event.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.sel = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.sel = i
                    self.change(self.ROWS[i], 1)

    def update(self, dt):
        self.t += dt
        if hasattr(self.back, "update") and type(self.back).__name__ == "IntroScene":
            self.back.update(dt)                    # фон меню продолжает жить

    def draw(self, screen):
        self.back.draw(screen)
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((8, 10, 16, 228))
        screen.blit(veil, (0, 0))
        ui.centered(screen, "Настройки", "h", GOLD, WIDTH // 2, 120)
        self.rects = []
        for i, row in enumerate(self.ROWS):
            r = pygame.Rect(WIDTH // 2 - 300, 220 + i * 66, 600, 52)
            on = i == self.sel
            ui.panel(screen, r, (58, 52, 40, 245) if on else (24, 26, 36, 235), GOLD if on else (90, 84, 70), 8)
            ui.text(screen, self.label(row), "m", INK, r.x + 22, ui.vy("m", r))
            v = self.value(row)
            if v:
                img = ui.F["m"].render(f"‹  {v}  ›" if on else v, True, GOLD if on else DIM)
                screen.blit(img, (r.right - img.get_width() - 22, ui.vy("m", r)))
            self.rects.append(r)
        ui.centered(screen, "Стрелки: выбрать и менять.  Enter: переключить.  F11: экран.  Esc: назад", "s", DIM,
                    WIDTH // 2, HEIGHT - 60)
