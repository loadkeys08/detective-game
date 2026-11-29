# Картотека: запросы в архив. Ответ приходит через несколько дней (после поездок).
import pygame

import content
from core import keys
from engine import audio, ui
from settings import DIM, GOLD, GOOD, INK


class RecordsScene:
    def __init__(self, game):
        self.g = game
        self.buttons = []
        from scenes.play import PlayScene
        self.backdrop = PlayScene(game)

    def handle(self, event):
        if event.type == pygame.KEYDOWN and keys.escape(event):
            self.g.back_to_play()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, rid in self.buttons:
                if rect.collidepoint(event.pos):
                    self.send(rid)

    def send(self, rid):
        st = self.g.state
        if rid in st.requests:
            audio.play("click")
            return
        st.requests[rid] = st.day + content.act.REQUESTS[rid]["days"]
        audio.play("page")
        st.save()

    def update(self, dt):
        pass

    def draw(self, screen):
        self.backdrop.draw(screen, prompt=False)
        ui.dim(screen, 170)
        st = self.g.state
        r = pygame.Rect(180, 90, 920, 540)
        ui.panel(screen, r)
        ui.text(screen, "Картотека: запросы в архив", "b", GOLD, r.x + 24, r.y + 18)
        ui.text(screen, "Ответ приходит через несколько дней. Дни идут, когда ты ездишь на машине.",
                "s", DIM, r.x + 24, r.y + 58)
        self.buttons, y = [], r.y + 96
        shown = [(rid, q) for rid, q in content.act.REQUESTS.items()
                 if st.has(q["requires"]) and st.chapter in q.get("chapters", (st.chapter,))]
        if not shown:
            ui.text(screen, "Пока не о чем запрашивать. Нужны показания свидетелей.", "m", DIM,
                    r.x + 24, y, r.w - 48)
        for rid, q in shown:
            if rid in st.delivered:
                label, col = "Получено", GOOD
            elif rid in st.requests:
                label, col = f"Ответ через {max(0, st.requests[rid] - st.day)} дн.", GOLD
            else:
                label, col = f"Отправить ({q['days']} дн.)", INK
            rect = pygame.Rect(r.x + 24, y, r.w - 48, 44)
            ui.button(screen, rect, q["title"], rid not in st.requests)
            tag = ui.F["m"].render(label, True, col)
            screen.blit(tag, (rect.right - tag.get_width() - 16, ui.vy("m", rect)))
            ui.text(screen, q["text"], "s", DIM, rect.x + 14, rect.bottom + 2)
            self.buttons.append((rect, rid))
            y += 84
        ui.text(screen, "Esc: закрыть", "s", DIM, r.x + 24, r.bottom - 30)
