# Поездка на машине: выбор места. Каждая поездка стоит дней.
import pygame

import content
from core import keys
from engine import audio, ui
from settings import DIM, GOLD, TRIP_DAYS


def order(state):
    """Места, о которых игрок знает в текущей главе, в порядке списка."""
    P = content.act.PLACES
    return [k for k in content.act.ORDER if state.chapter in P[k].get("chapters", (state.chapter,))]


class TravelScene:
    def __init__(self, game):
        self.g = game
        self.buttons = []
        self.order = order(game.state)
        from scenes.play import PlayScene
        self.backdrop = PlayScene(game)

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.back_to_play()
            elif pygame.K_1 <= event.key <= pygame.K_9:
                self.pick(event.key - pygame.K_1)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, i in self.buttons:
                if rect.collidepoint(event.pos):
                    self.pick(i)

    def pick(self, i):
        if i >= len(self.order):
            return
        key = self.order[i]
        if not self.available(key):
            audio.play("click")
            return
        self.g.travel(key)

    def available(self, key):
        p, st = content.act.PLACES[key], self.g.state
        return key != st.place and st.has(p["requires"]) and p.get("hide_flag") not in st.flags

    def update(self, dt):
        pass

    def draw(self, screen):
        self.backdrop.draw(screen, prompt=False)
        ui.dim(screen, 170)
        r = pygame.Rect(260, 30, 760, 660)
        ui.panel(screen, r)
        ui.text(screen, "Куда поехать?", "b", GOLD, r.x + 24, r.y + 18)
        free = getattr(content.act, "FREE_TIME", False)
        line = ("В учебном деле поездки бесплатны. На настоящем деле каждая стоит день." if free
                else f"Поездка занимает {TRIP_DAYS} дн. Срок: {self.g.state.days_left()} дн.")
        ui.text(screen, line, "s", DIM, r.x + 24, r.y + 56)
        from systems import leads
        marks = leads.places(self.g.state) if self.g.state.diff == 1 else set()   # на «Детективе» без точек
        self.buttons, y = [], r.y + 90
        for i, key in enumerate(self.order):
            p, here = content.act.PLACES[key], key == self.g.state.place
            open_ = self.g.state.has(p["requires"]) and p.get("hide_flag") not in self.g.state.flags
            label = f"{i + 1}. {p['name']}" + ("  (вы здесь)" if here else "") if open_ else f"{i + 1}. ???"
            rect = pygame.Rect(r.x + 24, y, r.w - 48, 40)
            ui.button(screen, rect, label, open_ and not here)
            if open_ and not here and key in marks:
                pygame.draw.circle(screen, GOLD, (rect.right - 22, rect.centery), 6)
                pygame.draw.circle(screen, (60, 46, 20), (rect.right - 22, rect.centery), 6, 1)
            if open_:
                ui.text(screen, p["blurb"], "s", DIM, rect.x + 14, rect.bottom + 2)
            self.buttons.append((rect, i))
            y += 66 if len(self.order) <= 8 else 56
        ui.text(screen, "Esc: остаться", "s", DIM, r.x + 24, r.bottom - 30)
