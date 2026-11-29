# Выписка по карточке: отметить платежи, которые ставят его в Колорадо.
import pygame

from content.act3 import ledger as L
from core import keys
from engine import audio, ui
from settings import BAD, DIM, GOLD, GOOD, INK


class LedgerScene:
    def __init__(self, game):
        self.g = game
        self.picked, self.msg, self.done, self.buttons = [], "", False, []
        self.submit = pygame.Rect(790, 620, 290, 48)
        self.cancel = pygame.Rect(1090, 620, 150, 48)

    def toggle(self, cid):
        if cid in self.picked:
            self.picked.remove(cid)
        elif len(self.picked) < L.PICK:
            self.picked.append(cid)
        audio.play("click")

    def do_submit(self):
        st = self.g.state
        if self.done or len(self.picked) != L.PICK:
            return
        right = [c for c in L.CHARGES if c.get("right")]
        if all(c["id"] in self.picked for c in right):
            for c in right:
                st.add_clue(c["gives"])
            st.flag("ledger_done")
            self.done, self.msg = True, "Три платежа выписаны отдельной справкой. Это и есть дело."
            audio.play("win")
            self.g.toast("Новые записи: гостиница, заправка у перевала, ужин в Денвере", 4)
        else:
            audio.play("alarm")
            st.advance(1)
            self.msg = L.FAIL
            self.picked = []
            if st.days_left() == 0:
                self.g.timeout()

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.back_to_play()
            elif event.key == pygame.K_RETURN:
                self.do_submit()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.submit.collidepoint(event.pos):
                self.do_submit()
            elif self.cancel.collidepoint(event.pos):
                self.g.back_to_play()
            for rect, cid in self.buttons:
                if rect.collidepoint(event.pos):
                    self.toggle(cid)

    def update(self, dt):
        pass

    def draw(self, screen):
        screen.fill((16, 18, 26))
        ui.text(screen, "Выписка по кредитной карточке", "h", GOLD, 40, 14)
        ui.text(screen, L.HINT, "s", DIM, 40, 74, 1200)
        self.buttons = []
        for i, c in enumerate(L.CHARGES):
            col, row = i // 8, i % 8
            rect = pygame.Rect(40 + col * 600, 130 + row * 58, 560, 50)
            on = c["id"] in self.picked
            ui.button(screen, rect, f"{c['date']}  -  {c['place']}   ${c['sum']}", True, on, "s")
            self.buttons.append((rect, c["id"]))
        ui.text(screen, f"Отмечено: {len(self.picked)} из {L.PICK}", "m", INK, 40, 630)
        ui.button(screen, self.submit, "Подать справку (Enter)", len(self.picked) == L.PICK)
        ui.button(screen, self.cancel, "Esc: выйти")
        if self.msg:
            ui.text(screen, self.msg, "m", GOOD if self.done else BAD, 320, 636, 480, 2)
