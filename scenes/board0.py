# Доска учебного дела: кто угнал машину. Карточка показывает только найденные факты.
import pygame

import content
from core import keys
from engine import audio, ui
from settings import BAD, DIM, GOLD, GOOD, INK, WIDTH


class BoardScene:
    def __init__(self, game):
        self.g = game
        self.pick, self.confirm = None, False
        self.cards = []
        self.submit = pygame.Rect(WIDTH // 2 - 200, 630, 400, 50)

    def visible(self):
        st = self.g.state
        return [s for s in content.act.SUSPECTS if s["appear"] in st.clues]

    def close(self):
        audio.play("page")
        self.g.back_to_play()

    def choose(self, sid):
        self.pick, self.confirm = sid, False
        audio.play("blip")

    def send(self):
        if not self.pick:
            return
        if not self.confirm:
            self.confirm = True
            audio.play("click")
            return
        self.g.finish_tutorial(self.pick)

    def handle(self, event):
        vis = self.visible()
        if event.type == pygame.KEYDOWN:
            if keys.escape(event) or keys.tab(event):
                self.close()
            elif pygame.K_1 <= event.key <= pygame.K_3 and event.key - pygame.K_1 < len(vis):
                self.choose(vis[event.key - pygame.K_1]["id"])
            elif event.key == pygame.K_RETURN:
                self.send()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, sid in self.cards:
                if rect.collidepoint(event.pos):
                    self.choose(sid)
            if self.submit.collidepoint(event.pos):
                self.send()

    def update(self, dt):
        pass

    def draw(self, screen):
        st = self.g.state
        screen.fill((16, 18, 26))
        ui.text(screen, "Доска: кто взял машину?", "h", GOLD, 40, 14)
        ui.text(screen, "Выберите подозреваемого (1-3 или мышь) и закройте дело (Enter).  Esc: назад", "s", DIM, 40, 82)
        self.cards = []
        vis = self.visible()
        w = 380
        for i, s in enumerate(vis):
            r = pygame.Rect(40 + i * (w + 20), 120, w, 480)
            on = self.pick == s["id"]
            ui.panel(screen, r, (58, 52, 40, 245) if on else (24, 26, 36, 240), GOLD if on else (110, 100, 82), 10)
            ui.text(screen, f"{i + 1}. {s['name']}", "b", GOLD, r.x + 18, r.y + 14)
            y = r.y + 64
            for cid, text in s["pro"]:
                if cid in st.clues:
                    pygame.draw.lines(screen, GOOD, False, [(r.x + 20, y + 10), (r.x + 25, y + 15), (r.x + 34,
                                                                                                     y + 4)], 3)
                    y = ui.text(screen, text, "s", INK, r.x + 44, y, w - 64) + 6
            for cid, text in s["con"]:
                if cid in st.clues:
                    pygame.draw.line(screen, BAD, (r.x + 21, y + 4), (r.x + 33, y + 16), 3)
                    pygame.draw.line(screen, BAD, (r.x + 33, y + 4), (r.x + 21, y + 16), 3)
                    y = ui.text(screen, text, "s", INK, r.x + 44, y, w - 64) + 6
            self.cards.append((r, s["id"]))
        label = "Точно закрыть дело? Enter" if self.confirm else "Закрыть дело"
        ui.button(screen, self.submit, label, bool(self.pick))
