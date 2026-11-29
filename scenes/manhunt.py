# Штаб поиска: девять секторов, сводки за вчера, один выезд в день.
import pygame

from content.act3 import manhunt as M
from core import keys
from engine import audio, ui
from settings import BAD, DIM, GOLD, GOOD, INK


def reports_for(state):
    """Сводки на утро: одна правдива, другая нет. Сводка говорит о вчерашнем дне."""
    day = min(state.day, max(M.REPORTS))
    return list(M.REPORTS.get(day, []))


def move_hint(state):
    """Предупредившему суд пост на дороге сообщает, куда он ушёл за ночь."""
    if "u3_warned" not in state.clues:
        return None
    return M.MOVE_HINT.get(min(state.day, max(M.MOVE_HINT)))


def extra_hints(state):
    return [t for c, t in M.EXTRA.items() if c in state.clues]


class ManhuntScene:
    def __init__(self, game):
        self.g = game
        self.sel = None
        self.msg, self.msg_good, self.done = "", False, False
        self.rects = [pygame.Rect(50 + (i % 3) * 196, 150 + (i // 3) * 126, 184, 114) for i in range(9)]
        self.go = pygame.Rect(50, 548, 320, 50)
        self.cancel = pygame.Rect(390, 548, 150, 50)

    def search(self):
        st = self.g.state
        if self.done or self.sel is None:
            return
        day = st.day
        here = M.PATH[day] if day < len(M.PATH) else None
        if here == self.sel:
            st.add_clue("u3_caught")
            st.flag(f"caught_day{day + 1}")
            self.done, self.msg, self.msg_good = True, (
                f"{M.SECTORS[self.sel]['name']}. Он вышел из кустов сам, когда понял, что цепь "
                "сомкнулась. Голодный, в чужой куртке, со сбитыми ногами. Попросил воды."), True
            audio.play("win")
            st.save()
            return
        st.advance(1)
        st.add_clue("u3_dog")
        audio.play("alarm")
        self.sel = None
        self.msg, self.msg_good = "Сектор прочесали до темноты. Пусто. Ушёл день.", False
        if st.days_left() == 0:
            self.g.timeout()

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.back_to_play()
            elif event.key == pygame.K_RETURN:
                self.g.end_chapter() if self.done else self.search()
            elif pygame.K_1 <= event.key <= pygame.K_9:
                self.sel = event.key - pygame.K_1
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.go.collidepoint(event.pos):
                self.g.end_chapter() if self.done else self.search()
            elif self.cancel.collidepoint(event.pos):
                self.g.back_to_play()
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.sel = i
                    audio.play("click")

    def update(self, dt):
        pass

    def draw(self, screen):
        st = self.g.state
        screen.fill((16, 18, 26))
        ui.text(screen, "Штаб поиска", "h", GOLD, 40, 14)
        ui.text(screen, f"День поиска {st.day + 1} из {st.limit}. Сводка говорит о вчерашнем дне. "
                "Клик или 1-9: выбрать сектор. Enter: выехать. Esc: выйти.", "s", DIM, 40, 74, 1200)
        for i, s in enumerate(M.SECTORS):
            r = self.rects[i]
            on = self.sel == i
            ui.panel(screen, r, (58, 52, 40, 245) if on else (30, 32, 42, 240),
                     GOLD if on else (90, 94, 110), 8)
            ui.text(screen, f"{i + 1}. {s['name']}", "m", GOLD if on else INK, r.x + 10, r.y + 12, r.w - 20)
            ui.text(screen, s["hint"], "s", DIM, r.x + 10, r.y + 82, r.w - 20)
        box = pygame.Rect(650, 150, 590, 450)
        ui.panel(screen, box)
        ui.text(screen, "Сводки за ночь", "b", GOLD, box.x + 18, box.y + 12)
        y = box.y + 56
        for sector, text, _ in reports_for(st):
            y = ui.text(screen, f"[{M.SECTORS[sector]['name']}] {text}", "s", INK,
                        box.x + 18, y, box.w - 36, 3) + 12
        hint = move_hint(st)
        if hint:
            y = ui.text(screen, hint, "s", GOLD, box.x + 18, y, box.w - 36, 3) + 10
        for extra in extra_hints(st):
            y = ui.text(screen, extra, "s", GOOD, box.x + 18, y, box.w - 36, 3) + 10
        ui.button(screen, self.go, "Дальше (Enter)" if self.done else "Выехать в сектор (Enter)",
                  self.done or self.sel is not None)
        ui.button(screen, self.cancel, "Esc")
        if self.msg:
            ui.text(screen, self.msg, "m", GOOD if self.msg_good else BAD, 50, 614, 1190, 3)
