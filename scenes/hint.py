# Совет напарника: направление бесплатно, «где искать» и «как сделать» стоят времени.
import pygame

import content
from core import keys
from engine import audio, people, ui
from settings import BAD, DIM, GOLD, GOOD, HEIGHT, INK, WIDTH
from systems import leads

LIMIT_HARD = 3          # на «Детективе» не больше трёх платных советов за акт


def price(st):
    """Сколько полдней стоит один уровень совета (0 - бесплатно)."""
    if getattr(content.act, "FREE_TIME", False):
        return 0
    return 1 if st.diff == 1 else 2


def left(st):
    """Сколько платных советов ещё можно взять (None - без ограничений)."""
    return None if st.diff == 1 else max(0, LIMIT_HARD - st.hints_used)


class HintScene:
    def __init__(self, game, back):
        self.g, self.back = game, back
        st = game.state
        self.items = leads.active(st)
        goal = leads.goal(st)
        self.sel = self.items.index(goal) if goal in self.items else 0
        self.rects, self.buy_rects = [], {}
        self.msg = ""
        adv = getattr(content.act, "ADVISOR", None)
        self.adv = content.act.NPCS.get(adv) if adv else None

    def buy(self, tier):
        st = self.g.state
        if not self.items:
            return
        lead = self.items[self.sel]
        have = st.hints.get(lead["id"], 0)
        if have >= tier:
            return
        if tier > have + 1:
            self.msg = "Сначала спросите, где искать."
            audio.play("click")
            return
        cost = price(st)
        if cost and left(st) == 0:
            self.msg = "Напарник занят: советов на этот акт больше не будет."
            audio.play("click")
            return
        st.hints[lead["id"]] = tier
        if cost:
            st.hints_used += 1
        audio.play("page")
        self.msg = ""
        if cost and self.g.spend_half(cost):
            self.g.timeout()                          # совет съел последний день
            return
        st.save()

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.scene = self.back
            elif event.key in (pygame.K_DOWN, pygame.K_s) and self.items:
                self.sel = (self.sel + 1) % len(self.items)
                self.msg = ""
            elif event.key in (pygame.K_UP, pygame.K_w) and self.items:
                self.sel = (self.sel - 1) % len(self.items)
                self.msg = ""
            elif event.key == pygame.K_2:
                self.buy(1)
            elif event.key == pygame.K_3:
                self.buy(2)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.sel, self.msg = i, ""
                    audio.play("click")
            for tier, r in self.buy_rects.items():
                if r.collidepoint(event.pos):
                    self.buy(tier)

    def update(self, dt):
        pass

    def cost_text(self, st):
        c = price(st)
        if not c:
            return "бесплатно"
        return "полдня" if c == 1 else "день"

    def draw(self, screen):
        st = self.g.state
        self.back.draw(screen)
        ui.dim(screen, 200)
        r = pygame.Rect(60, 40, WIDTH - 120, HEIGHT - 80)
        ui.panel(screen, r)
        name = self.adv["name"] if self.adv else "Напарник"
        ui.text(screen, "Совет напарника", "b", GOLD, r.x + 24, r.y + 16)
        lim = left(st)
        info = f"Срок: {st.days_left()} дн." + ("  (+ полдня уже потрачено)" if st.half else "")
        if lim is not None and price(st):
            info += f"   Советов осталось: {lim}"
        ui.text(screen, info, "s", DIM, r.x + 24, r.y + 52)
        # слева - открытые нити
        self.rects = []
        y = r.y + 90
        ui.text(screen, "Открытые нити (стрелки)", "s", DIM, r.x + 24, y)
        y += 28
        for i, l in enumerate(self.items[:12]):
            rect = pygame.Rect(r.x + 24, y, 400, 34)
            short = l["text"]
            while ui.F["s"].size(short)[0] > 360 and " " in short:
                short = short.rsplit(" ", 1)[0].rstrip(",.:;") + "…"
            ui.button(screen, rect, short, True, i == self.sel, "s")
            if l["main"]:
                pygame.draw.rect(screen, GOLD, (rect.x - 10, rect.centery - 3, 5, 5))
            self.rects.append(rect)
            y += 38
        if not self.items:
            ui.text(screen, "Открытых нитей нет. " + (leads.goal_text(st) or ""), "m", DIM, r.x + 24, y, 400)
        # справа - сам совет
        x = r.x + 460
        if self.adv:
            pr = pygame.Rect(x, r.y + 90, 120, 120)
            pygame.draw.rect(screen, (40, 44, 58), pr.inflate(8, 8), border_radius=8)
            screen.blit(pygame.transform.scale(people.person_image(self.adv["look"]), pr.size), pr)
        tx = x + (140 if self.adv else 0)
        ui.text(screen, name, "b", GOLD, tx, r.y + 92)
        self.buy_rects = {}
        if not self.items:
            return
        lead = self.items[self.sel]
        tier = st.hints.get(lead["id"], 0)
        y = ui.text(screen, "«" + lead["text"] + "»", "m", INK, tx, r.y + 130, r.right - tx - 30, 4) + 26
        y = max(y, r.y + 230)
        cost = self.cost_text(st)
        for t, label, body in ((1, "Где искать", lead["where"]), (2, "Как сделать", lead["how"])):
            rect = pygame.Rect(x, y, r.right - x - 30, 40)
            if tier >= t:
                ui.text(screen, label, "s", GOLD, x, y)
                y = ui.text(screen, body, "m", INK, x, y + 24, r.right - x - 30, 4) + 18
            else:
                can = tier == t - 1
                ui.button(screen, rect, f"{t + 1}. {label}  ({cost})", can)
                self.buy_rects[t] = rect
                y += 56
        if self.msg:
            ui.text(screen, self.msg, "m", BAD, x, y + 6, r.right - x - 30)
        elif tier >= 2:
            ui.text(screen, "Совет записан в блокноте, во вкладке «Зацепки».", "s", GOOD, x, y + 6)
        ui.text(screen, "2, 3 или мышь: спросить.  Esc: назад", "s", DIM, r.x + 24, r.bottom - 30)
