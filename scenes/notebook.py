# Блокнот: список улик, описания и сопоставление двух записей.
import pygame

import content
from core import keys
from engine import audio, ui
from settings import BAD, DIM, GOLD, GOOD, INK
from systems import links

ROWS = 11          # сколько улик видно сразу


class NotebookScene:
    def __init__(self, game):
        self.g = game
        self.selected = None
        self.pair = None               # первая улика выбранной пары
        self.msg, self.msg_good = "", False
        self.scroll = 0
        self.buttons = []
        self.board_btn = pygame.Rect(960, 24, 280, 44)
        self.link_btn = pygame.Rect(540, 626, 320, 46)
        self.tab = "clues"             # "clues" - записи, "leads" - зацепки
        self.tab_btns = {"clues": pygame.Rect(540, 24, 190, 44), "leads": pygame.Rect(740, 24, 210, 44)}

    def close(self):
        audio.play("page")
        self.g.back_to_play()

    def link_click(self):
        """Первое нажатие выбирает запись, второе - сводит пару."""
        if not self.selected:
            return
        if self.pair is None:
            self.pair, self.msg, self.msg_good = self.selected, "Выберите вторую запись.", False
            audio.play("click")
            return
        got, say = links.try_link(self.g.state, self.pair, self.selected)
        self.pair, self.msg, self.msg_good = None, say, bool(got)
        if got:
            self.g.found_clue(got)
            audio.play("win")
        else:
            audio.play("click")

    def handle(self, event):
        n = len(self.g.state.clues)
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.close()
            elif keys.tab(event):
                self.g.open_board()
            elif keys.is_key(event, pygame.KSCAN_Z, pygame.K_z):
                self.tab = "leads" if self.tab == "clues" else "clues"
                audio.play("page")
            elif keys.confirm(event) and self.tab == "clues":
                self.link_click()
            elif event.key == pygame.K_DOWN:
                self.scroll = min(max(0, n - ROWS), self.scroll + 1)
            elif event.key == pygame.K_UP:
                self.scroll = max(0, self.scroll - 1)
        elif event.type == pygame.MOUSEWHEEL:
            self.scroll = max(0, min(max(0, n - ROWS), self.scroll - event.y))
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, r in self.tab_btns.items():
                if r.collidepoint(event.pos) and self.tab != name:
                    self.tab = name
                    audio.play("page")
                    return
            if self.board_btn.collidepoint(event.pos):
                self.g.open_board()
            elif self.tab != "clues":
                return
            elif self.link_btn.collidepoint(event.pos):
                self.link_click()
            for rect, cid in self.buttons:
                if rect.collidepoint(event.pos):
                    self.selected = cid
                    audio.play("click")

    def update(self, dt):
        pass

    def draw(self, screen):
        st = self.g.state
        screen.fill((16, 18, 26))
        ui.text(screen, "Блокнот", "h", GOLD, 40, 14)
        ui.button(screen, self.board_btn, "Доска (Tab)")
        from systems import leads
        n_leads = len(leads.active(st))
        ui.button(screen, self.tab_btns["clues"], "Записи", True, self.tab == "clues")
        ui.button(screen, self.tab_btns["leads"], f"Зацепки ({n_leads})  Z", True, self.tab == "leads")
        if self.tab == "leads":
            self.draw_leads(screen, st)
            return
        done, total = links.known(st)
        line = f"Esc: вернуться.  E: сопоставить две записи.  Связей найдено: {done} из {total}"
        ui.text(screen, line, "s", DIM, 40, 80)
        wait = len(links.pending(st))
        if wait and st.diff == 1:                      # на «Детективе» подсказки о парах нет
            ui.text(screen, f"Есть непроверенная связь: {wait}", "s", GOLD, 48 + ui.F["s"].size(line)[0], 80)
        left = pygame.Rect(40, 110, 480, 570)
        ui.panel(screen, left)
        ui.text(screen, f"Улики ({len(st.clues)})", "b", GOLD, left.x + 18, left.y + 12)
        self.buttons, y = [], left.y + 54
        for cid in st.clues[self.scroll:self.scroll + ROWS]:
            if cid not in content.act.CLUES:   # неизвестную запись пропускаем, а не падаем
                continue
            rect = pygame.Rect(left.x + 14, y, left.w - 28, 40)
            mark = "* " if cid == self.pair else ""
            ui.button(screen, rect, mark + content.act.CLUES[cid]["name"], True, self.selected == cid, "s")
            self.buttons.append((rect, cid))
            y += 45
        right = pygame.Rect(540, 110, 700, 500)
        ui.panel(screen, right)
        if self.selected:
            c = content.act.CLUES[self.selected]
            ui.text(screen, c["name"], "b", GOLD, right.x + 22, right.y + 18)
            y = ui.text(screen, c["text"], "m", INK, right.x + 22, right.y + 66, right.w - 44, 6)
            if c.get("warn"):
                ui.text(screen, c["warn"], "m", BAD, right.x + 22, y + 16, right.w - 44, 4)
        else:
            ui.text(screen, "Выберите улику слева, чтобы перечитать её.", "m", DIM,
                    right.x + 22, right.y + 22, right.w - 44)
        label = "Сопоставить (E)" if self.pair is None else "Свести с выбранной (E)"
        ui.button(screen, self.link_btn, label, bool(self.selected))
        if self.msg:
            ui.text(screen, self.msg, "m", GOOD if self.msg_good else DIM, 880, 636, 360, 2)

    def draw_leads(self, screen, st):
        """Открытые нити следствия: главные золотым, побочные тусклым. Купленный совет виден здесь же."""
        from systems import leads
        ui.text(screen, "Что проверить дальше. Золотая нить главная, она же «Цель» на экране. "
                        "Нить закрывается сама, когда вы её отработали.  Z: к записям", "s", DIM, 40, 80)
        box = pygame.Rect(40, 110, 1200, 590)
        ui.panel(screen, box)
        act = leads.active(st)
        goal = leads.goal(st)
        y = box.y + 18
        if not act:
            ui.text(screen, leads.goal_text(st) or "Открытых нитей нет.", "m", DIM, box.x + 24, y, box.w - 48)
        for lead in act:
            if y > box.bottom - 60:
                ui.text(screen, "…", "m", DIM, box.x + 24, y)
                break
            main = lead["main"]
            col = GOLD if lead is goal else (INK if main else DIM)
            pygame.draw.rect(screen, col, (box.x + 22, y + 8, 6, 6) if main else (box.x + 23, y + 9, 4, 4))
            y = ui.text(screen, lead["text"], "m" if main else "s", col, box.x + 40, y, box.w - 70, 3)
            tier = st.hints.get(lead["id"], 0)
            if tier >= 1:
                y = ui.text(screen, "Где: " + lead["where"], "s", DIM, box.x + 40, y, box.w - 70, 2)
            if tier >= 2:
                y = ui.text(screen, "Как: " + lead["how"], "s", DIM, box.x + 40, y, box.w - 70, 2)
            y += 10
        closed = len([lead for lead in leads.table() if lead["ch"] in (None, st.chapter) and leads.closed(st, lead)])
        ui.text(screen, f"Закрыто нитей: {closed}", "s", DIM, box.x + 24, box.bottom - 30)
