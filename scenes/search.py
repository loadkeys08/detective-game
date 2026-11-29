# Осмотр машины на шоссе: семь предметов. Каждый записывается в блокнот.
import pygame

import content
from core import keys
from engine import audio, ui
from settings import DIM, GOLD, GOOD, INK

ITEMS = ["s_mask", "s_pantyhose", "s_crowbar", "s_cuffs", "s_icepick", "s_bags", "s_sheet"]


class SearchScene:
    def __init__(self, game):
        self.g, self.sel, self.buttons = game, None, []

    def found(self):
        return [c for c in ITEMS if c in self.g.state.clues]

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.back_to_play()
            elif pygame.K_1 <= event.key <= pygame.K_7:
                self.open(event.key - pygame.K_1)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, i in self.buttons:
                if rect.collidepoint(event.pos):
                    self.open(i)

    def open(self, i):
        cid = ITEMS[i]
        self.sel = cid
        if self.g.state.add_clue(cid):
            audio.play("pickup")
        else:
            audio.play("click")

    def update(self, dt):
        pass

    def draw(self, screen):
        C = content.act.CLUES
        screen.fill((16, 18, 26))
        ui.text(screen, "Осмотр «Жука»", "h", GOLD, 40, 14)
        n = len(self.found())
        ui.text(screen, f"Найдено: {n} из 7. Клик или 1-7: осмотреть. Esc: закончить. Три находки дают право на арест.",
                "s", DIM, 40, 74, 1200)
        self.buttons, y = [], 120
        for i, cid in enumerate(ITEMS):
            rect = pygame.Rect(40, y, 480, 56)
            got = cid in self.g.state.clues
            ui.button(screen, rect, f"{i + 1}. " + (C[cid]["name"] if got else "Не осмотрено"), True, self.sel == cid)
            self.buttons.append((rect, i))
            y += 66
        right = pygame.Rect(560, 120, 680, 440)
        ui.panel(screen, right)
        if self.sel:
            ui.text(screen, C[self.sel]["name"], "b", GOLD, right.x + 22, right.y + 18)
            ui.text(screen, C[self.sel]["text"], "m", INK, right.x + 22, right.y + 70, right.w - 44, 6)
        else:
            ui.text(screen, "Под сиденьем, в бардачке, в багажнике: Харпер светит фонарём, вы смотрите.", "m", DIM,
                    right.x + 22, right.y + 22, right.w - 44)
        if n >= 3:
            ui.text(screen, "Оснований достаточно. Заговорите с Харпером: пора арестовывать.", "m", GOOD, 560, 580, 680)
