# Концовка акта I: итог и результат расследования.
import pygame

import content
from core import keys
from engine import audio, ui
from settings import BAD, DIM, GOLD, GOOD, INK, WIDTH

TONE = {"win": GOOD, "mid": GOLD, "lose": BAD}


class EndingScene:
    def __init__(self, game):
        self.g = game
        self.key = content.act.evaluate(game.state)
        self.data = content.act.ENDINGS[self.key]
        audio.play("win" if self.data["tone"] == "win" else "lose")

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.confirm(event):
                nxt = {1: self.g.begin_act2, 2: self.g.begin_act3}.get(content.act.N)
                nxt() if nxt else self.g.restart()
            elif keys.escape(event):
                self.g.quit()

    def update(self, dt):
        pass

    def draw(self, screen):
        ui.cinema_bg(screen, pygame.time.get_ticks() / 1000)
        title = ui.F["title_m"].render(self.data["title"], True, TONE[self.data["tone"]])
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 50))
        pygame.draw.line(screen, TONE[self.data["tone"]], (WIDTH // 2 - 220, 118), (WIDTH // 2 + 220, 118), 1)
        y = ui.text(screen, self.data["text"], "m", INK, 200, 150, 880, 6) + 24
        for line in content.act.report(self.g.state):
            y = ui.text(screen, line, "m", DIM, 200, y, 880)
        hint = {1: "Enter: Акт II     Esc: выйти", 2: "Enter: Акт III     Esc: выйти"}.get(
            content.act.N, "Enter: начать заново     Esc: выйти")
        ui.centered(screen, hint, "m", GOLD, WIDTH // 2, 650)
