# Ходатайство об ордере: выберите до четырёх улик, судья Тейлор решает, достаточно ли их.
import pygame

import content
from core import keys
from engine import audio, ui
from settings import BAD, DIM, GOLD, INK
from systems import case2

KIND = {"phys": ("вещь", (150, 190, 150)), "rec": ("документ", (150, 170, 220)),
        "wit": ("показание", (220, 190, 120)), "hear": ("слух", (200, 120, 110))}
ROWS, MAX = 11, 4


class WarrantScene:
    def __init__(self, game):
        self.g = game
        self.picked, self.scroll, self.notes, self.buttons = [], 0, [], []
        self.submit = pygame.Rect(790, 596, 220, 48)
        self.cancel = pygame.Rect(1020, 596, 200, 48)

    def toggle(self, cid):
        if cid in self.picked:
            self.picked.remove(cid)
        elif len(self.picked) < MAX:
            self.picked.append(cid)
        audio.play("click")

    def do_submit(self):
        st = self.g.state
        if not self.picked:
            return
        ok, self.notes = case2.warrant_check(st, self.picked)
        if ok:
            st.add_clue("u_warrant")
            st.add_clue("u_entry")
            audio.play("win")
            self.g.toast("Судья подписал ордер. Комната Митчелла открыта.", 4)
            self.g.back_to_play()
            return
        audio.play("alarm")
        st.advance(1)                       # отказ стоит дня: пока вы переписывали бумаги
        self.notes = ["Судья Тейлор отказал. Пока вы переписывали бумаги, ушёл день."] + self.notes
        if st.days_left() == 0:
            self.g.timeout()

    def handle(self, event):
        n = len(self.g.state.clues)
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.back_to_play()
            elif event.key == pygame.K_RETURN:
                self.do_submit()
            elif event.key == pygame.K_DOWN:
                self.scroll = min(max(0, n - ROWS), self.scroll + 1)
            elif event.key == pygame.K_UP:
                self.scroll = max(0, self.scroll - 1)
        elif event.type == pygame.MOUSEWHEEL:
            self.scroll = max(0, min(max(0, n - ROWS), self.scroll - event.y))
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
        st, C = self.g.state, content.act.CLUES
        screen.fill((16, 18, 26))
        ui.text(screen, "Ходатайство об ордере на обыск", "h", GOLD, 40, 14)
        ui.text(screen, "Выберите до четырёх улик. Судье нужны вещь или лаборатория, два независимых свидетеля "
                "и бумага, которая называет имя. Слухи судья выбрасывает. Esc: отмена.", "s", DIM, 40, 74, 1200)
        left = pygame.Rect(40, 120, 640, 560)
        ui.panel(screen, left)
        self.buttons, y = [], left.y + 12
        for cid in st.clues[self.scroll:self.scroll + ROWS]:
            rect = pygame.Rect(left.x + 12, y, left.w - 24, 44)
            ui.button(screen, rect, C[cid]["name"], True, cid in self.picked, "s")
            tag, col = KIND[C[cid]["kind"]]
            img = ui.F["s"].render(tag + (" · имя" if C[cid]["names"] else ""), True, col)
            screen.blit(img, (rect.right - img.get_width() - 12, ui.vy("s", rect)))
            self.buttons.append((rect, cid))
            y += 49
        right = pygame.Rect(700, 120, 540, 460)
        ui.panel(screen, right)
        ui.text(screen, f"В папке ({len(self.picked)}/{MAX})", "b", GOLD, right.x + 18, right.y + 12)
        y = right.y + 56
        for cid in self.picked:
            tag, col = KIND[C[cid]["kind"]]
            y = ui.text(screen, f"{C[cid]['name']}  [{tag}]", "s", col, right.x + 18, y, right.w - 36)
        y += 10
        for line in self.notes:
            y = ui.text(screen, line, "s", BAD if line.startswith("Судья") else INK, right.x + 18, y, right.w - 36)
        ui.button(screen, self.submit, "Подать (Enter)", bool(self.picked))
        ui.button(screen, self.cancel, "Отмена (Esc)", True)
