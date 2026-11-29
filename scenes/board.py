# Доска расследования: приметы, подозреваемые, список для передачи дела.
import pygame

from content.act1.suspects import FEATURE_ORDER, FEATURES, SUSPECTS
from core import keys
from engine import audio, ui
from settings import BAD, DIM, GOLD, GOOD, INK
from systems import deduction as D

CHIPS = [("ted", "Тед"), ("vw", "Жук"), ("injury", "Травма"), ("young", "Возраст"), ("free", "Алиби")]
LEVEL_TEXT = {0: "нет данных", 1: "один источник (слух)", 2: "подтверждено"}
LEVEL_COLOR = {0: (110, 110, 116), 1: GOLD, 2: GOOD}


def mark(screen, kind, x, y):
    """Рисует значок: v (подходит), x (не подходит), ! (мнимая травма), ? (неизвестно)."""
    if kind is True:
        pygame.draw.lines(screen, GOOD, False, [(x, y + 8), (x + 6, y + 14), (x + 16, y)], 3)
    elif kind is False:
        pygame.draw.line(screen, BAD, (x, y), (x + 14, y + 14), 3)
        pygame.draw.line(screen, BAD, (x + 14, y), (x, y + 14), 3)
    elif kind == "fake":
        ui.centered(screen, "!", "b", GOLD, x + 8, y - 6)
    else:
        ui.centered(screen, "?", "m", (110, 110, 116), x + 8, y - 4)


class BoardScene:
    def __init__(self, game):
        self.g = game
        self.cards, self.confirm = [], False
        self.submit = pygame.Rect(0, 0, 0, 0)

    def close(self):
        audio.play("page")
        self.g.back_to_play()

    def toggle(self, sid):
        sl = self.g.state.shortlist
        if sid in sl:
            sl.remove(sid)
        elif len(sl) < 3:
            sl.append(sid)
        else:
            audio.play("click")
            return
        self.confirm = False
        audio.play("blip")

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.escape(event) or keys.tab(event):
                self.close()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.submit.collidepoint(event.pos) and self.g.state.shortlist:
                if self.confirm:
                    self.g.finish()
                else:
                    self.confirm = True
                    audio.play("click")
                return
            for rect, sid in self.cards:
                if rect.collidepoint(event.pos):
                    self.toggle(sid)

    def update(self, dt):
        pass

    def draw(self, screen):
        st = self.g.state
        screen.fill((16, 18, 26))
        ui.text(screen, "Доска расследования", "h", GOLD, 40, 14)
        ui.text(screen, "Tab / Esc: назад", "s", DIM, 1080, 40)
        left = pygame.Rect(40, 100, 360, 580)
        ui.panel(screen, left)
        ui.text(screen, "Приметы преступника", "b", GOLD, left.x + 18, left.y + 14)
        y = left.y + 56
        for f in FEATURE_ORDER:
            lv = D.feature_level(st, f)
            ui.text(screen, FEATURES[f], "m", INK, left.x + 18, y, left.w - 36)
            ui.text(screen, LEVEL_TEXT[lv], "s", LEVEL_COLOR[lv], left.x + 18, y + 28)
            y += 66
        ui.text(screen, f"Твой список ({len(st.shortlist)}/3)", "b", GOLD, left.x + 18, y + 8)
        y += 48
        for sid in st.shortlist:
            ui.text(screen, SUSPECTS[sid]["name"], "m", INK, left.x + 18, y)
            y += 28
        self.submit = pygame.Rect(left.x + 18, left.bottom - 66, left.w - 36, 46)
        on = bool(st.shortlist)
        ui.button(screen, self.submit, "Точно передать дело?" if self.confirm else "Передать дело", on,
                  self.confirm)
        ui.text(screen, "Клик по карточке: добавить или убрать из списка.", "s", DIM, left.x + 18,
                left.bottom - 112, left.w - 36, 0)
        self.cards = []
        vis = D.visible_suspects(st)
        if not vis:
            ui.text(screen, "Подозреваемых пока нет. Показания свидетелей и запросы в картотеку "
                    "на участке помогут найти имена.", "m", DIM, 430, 120, 780)
        for i, sid in enumerate(vis):
            rect = pygame.Rect(430 + (i % 2) * 420, 100 + (i // 2) * 196, 400, 186)
            self.cards.append((rect, sid))
            self.card(screen, rect, sid, sid in st.shortlist)

    def card(self, screen, rect, sid, chosen):
        st, s = self.g.state, SUSPECTS[sid]
        ui.panel(screen, rect, (40, 36, 28, 245) if chosen else (30, 32, 42, 240),
                 GOLD if chosen else (80, 84, 100))
        ui.text(screen, s["name"], "b", INK, rect.x + 16, rect.y + 10)
        ui.text(screen, f"{s['age']} лет. {s['bio']}", "s", DIM, rect.x + 16, rect.y + 44, rect.w - 32, 0)
        ok = D.cleared(st, sid)
        for k, (attr, label) in enumerate(CHIPS):
            x, y = rect.x + 16 + k * 76, rect.y + 126
            if attr == "young":
                v = D.young(sid)
            elif attr == "free":
                v = D.cell(st, sid, "free")
                v = False if ok else v
            else:
                v = D.cell(st, sid, attr)
            ui.text(screen, label, "s", DIM, x, y - 24)
            mark(screen, v, x + 18, y + 8)
        if ok:
            ui.text(screen, "Есть алиби", "s", BAD, rect.x + 16, rect.bottom - 28)
        ok_n, bad_n = D.matches(st, sid)
        ui.text(screen, f"Совпадений: {ok_n}", "s", GOOD if ok_n > bad_n else DIM, rect.right - 140, rect.bottom - 28)
