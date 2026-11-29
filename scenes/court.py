# Заседание: защита бьёт по пункту обвинения, вы отвечаете двумя записями.
import pygame

import content
from content.act3 import court as C
from core import keys
from engine import audio, ui
from settings import BAD, DIM, GOLD, GOOD, INK
from systems import case3


def current(state):
    """Первое заседание, которое ещё не прошло."""
    for s in C.SESSIONS:
        if f"court_{s['id']}" not in state.flags:
            return s
    return None


class CourtScene:
    def __init__(self, game):
        self.g = game
        self.session = current(game.state)
        self.picked, self.msg, self.msg_good, self.done = [], "", False, False
        self.buttons = []
        self.submit = pygame.Rect(820, 620, 260, 48)
        self.cancel = pygame.Rect(1090, 620, 150, 48)

    def toggle(self, cid):
        if cid in self.picked:
            self.picked.remove(cid)
        elif len(self.picked) < C.PICK:
            self.picked.append(cid)
        audio.play("click")

    def do_submit(self):
        st, s = self.g.state, self.session
        if self.done or not s or len(self.picked) != C.PICK:
            return
        st.flag(f"court_{s['id']}")
        self.done = True
        if case3.session_result(st, s, self.picked):
            st.add_clue(s["gives"])
            self.msg, self.msg_good = s["won"], True
            audio.play("win")
        else:
            self.msg, self.msg_good = s["lost"], False
            audio.play("lose")
        st.advance(1)
        st.save()
        if st.days_left() == 0:
            self.g.timeout()

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.back_to_play()
            elif event.key == pygame.K_RETURN:
                self.do_submit() if not self.done else self.g.back_to_play()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.submit.collidepoint(event.pos):
                self.do_submit() if not self.done else self.g.back_to_play()
            elif self.cancel.collidepoint(event.pos):
                self.g.back_to_play()
            for rect, cid in self.buttons:
                if rect.collidepoint(event.pos):
                    self.toggle(cid)

    def update(self, dt):
        pass

    def draw(self, screen):
        st = self.g.state
        screen.fill((16, 18, 26))
        if not self.session:
            ui.text(screen, "Заседаний больше нет", "h", GOLD, 40, 14)
            ui.text(screen, "Все три пункта обвинения уже рассмотрены. Esc: выйти.", "m", DIM, 40, 90, 1200)
            return
        s = self.session
        ui.text(screen, s["title"], "h", GOLD, 40, 14)
        panel = pygame.Rect(40, 86, 1200, 130)
        ui.panel(screen, panel)
        ui.text(screen, "Защита:", "b", GOLD, panel.x + 18, panel.y + 10)
        ui.text(screen, s["defence"], "m", INK, panel.x + 18, panel.y + 48, panel.w - 36, 4)
        ui.text(screen, C.HINT, "s", DIM, 40, 228)
        self.buttons, y = [], 266
        for cid in s["options"]:
            have = cid in st.clues
            rect = pygame.Rect(40, y, 760, 50)
            ui.button(screen, rect, content.act.CLUES[cid]["name"], have, cid in self.picked, "s")
            if have:
                self.buttons.append((rect, cid))
            y += 58
        ui.text(screen, f"Выбрано: {len(self.picked)} из {C.PICK}", "m", INK, 40, y + 6)
        ui.button(screen, self.submit, "Дальше (Enter)" if self.done else "Предъявить (Enter)",
                  self.done or len(self.picked) == C.PICK)
        ui.button(screen, self.cancel, "Esc")
        if self.msg:
            box = pygame.Rect(830, 266, 410, 300)
            ui.panel(screen, box, (30, 40, 34, 240) if self.msg_good else (44, 28, 28, 240))
            ui.text(screen, "Пункт устоял" if self.msg_good else "Пункт снят", "b",
                    GOOD if self.msg_good else BAD, box.x + 18, box.y + 14)
            ui.text(screen, self.msg, "m", INK, box.x + 18, box.y + 60, box.w - 36, 5)
