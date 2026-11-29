# Экран допроса: шкалы доверия и напряжения, тактики, вопросы, предъявление улик.
import pygame

import content
from core import keys
from engine import audio, people, ui
from settings import DIM, GOLD, GOOD, INK, WIDTH
from systems.interrogation import Interrogation

TACTICS = [("gentle", "Подбодрить"), ("pressure", "Надавить"), ("pause", "Дать время"),
           ("evidence", "Показать улику")]
TOPIC_KEYS = (pygame.KSCAN_Q, pygame.KSCAN_W, pygame.KSCAN_R, pygame.KSCAN_T, pygame.KSCAN_Y, pygame.KSCAN_U)
KEY_LABEL = "QWRTYU"
BAR_COLOR = {"trust": (100, 170, 120), "stress": (200, 90, 80)}
# Почему вопрос пока не сработает: явно на «Следователе», языком тела на «Детективе»
WHY = {1: {"show": "нужно что-то показать (4)", "trust": "мало доверия (1)",
           "high": "слишком взвинчен: дайте время (3)", "low": "слишком спокоен: надавите (2)"},
       2: {"show": "ждёт, что вы что-то покажете", "trust": "отводит взгляд",
           "high": "руки дрожат", "low": "держится уверенно"}}


class InterrogateScene:
    def __init__(self, game, npc):
        self.g = game
        self.person = content.act.NPCS[npc.id]
        self.duel = content.act.DUELS[npc.id]
        self.it = Interrogation(self.duel, game.state)
        from engine.typer import Typer
        from engine.voice import Speaker
        self.typer = Typer(Speaker(npc.id, self.person["look"]))
        self.typer.set(self.it.reply)
        self.buttons, self.pick_mode, self.pick_rects, self.scroll = [], False, [], 0
        from scenes.play import PlayScene
        self.backdrop = PlayScene(game)

    # --- Действия ---
    def leave(self):
        it = self.it
        unresolved = any(it.visible(i) and i not in it.asked for i in range(len(it.topics)))
        if it.over in ("walkout", "turns") and unresolved:
            self.g.state.cooldown[self.duel["id"]] = self.g.state.day + 1
        self.g.back_to_play()

    def do_tactic(self, name):
        it = self.it
        if it.over:
            return
        if name == "evidence":
            self.pick_mode = True
            audio.play("page")
            return
        before = len(self.g.state.clues)
        getattr(it, name)()
        audio.play("blip" if name != "pressure" else "alarm")
        self.after(before)

    def do_ask(self, i):
        it, before = self.it, len(self.g.state.clues)
        if it.over or not it.visible(i):
            return
        ok = it.ask(i)
        audio.play("pickup" if ok and len(self.g.state.clues) > before else "click")
        self.after(before)

    def do_show(self, cid):
        before = len(self.g.state.clues)
        self.pick_mode = False
        self.it.show(cid)
        audio.play("blip")
        self.after(before)

    def after(self, before):
        if self.it.over == "walkout":
            audio.play("lose")
        for cid in self.it.new_clues:
            self.g.toast(f"Новая запись: {content.act.CLUES[cid]['name']}")

    # --- События ---
    def handle(self, event):
        typing = not self.typer.done and not self.pick_mode
        if typing and (event.type == pygame.MOUSEBUTTONDOWN or
                       (event.type == pygame.KEYDOWN and not keys.escape(event))):
            self.typer.skip()                    # первое нажатие допечатывает реплику
            return
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                if self.pick_mode:
                    self.pick_mode = False
                else:
                    self.leave()
            elif not self.pick_mode and pygame.K_1 <= event.key <= pygame.K_4:
                self.do_tactic(TACTICS[event.key - pygame.K_1][0])
            elif not self.pick_mode:
                for i, k in enumerate(TOPIC_KEYS):
                    if event.scancode == k and i < len(self.it.topics):
                        self.do_ask(i)
        elif event.type == pygame.MOUSEWHEEL and self.pick_mode:
            self.scroll = max(0, self.scroll - event.y)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.pick_mode:
                for rect, cid in self.pick_rects:
                    if rect.collidepoint(event.pos):
                        self.do_show(cid)
                return
            for rect, kind, arg in self.buttons:
                if rect.collidepoint(event.pos):
                    if kind == "tactic":
                        self.do_tactic(arg)
                    elif kind == "ask":
                        self.do_ask(arg)
                    else:
                        self.leave()
                    return

    def update(self, dt):
        self.typer.set(self.it.reply, self.it.turns)
        self.typer.update(dt)

    # --- Рисование ---
    def bar(self, screen, x, y, label, value, kind):
        ui.text(screen, label, "s", DIM, x, y)
        r = pygame.Rect(x + 120, y + 4, 300, 14)
        pygame.draw.rect(screen, (40, 44, 58), r, border_radius=6)
        pygame.draw.rect(screen, BAR_COLOR[kind], (r.x, r.y, int(r.w * value / 100), r.h), border_radius=6)
        pygame.draw.rect(screen, (90, 94, 110), r, 1, border_radius=6)

    def draw(self, screen):
        self.backdrop.draw(screen, prompt=False)
        ui.dim(screen, 190)
        it, d = self.it, self.person
        r = pygame.Rect(28, 40, WIDTH - 56, 640)
        ui.panel(screen, r)
        pr = pygame.Rect(r.x + 20, r.y + 20, 170, 170)
        pygame.draw.rect(screen, (40, 44, 58), pr.inflate(10, 10), border_radius=8)
        screen.blit(pygame.transform.scale(people.person_image(d["look"]), (170, 170)), pr)
        tx = pr.right + 30
        ui.text(screen, d["name"], "b", GOLD, tx, r.y + 14)
        ui.text(screen, d["role"], "s", DIM, tx + ui.F["b"].size(d["name"])[0] + 14, r.y + 20)
        self.bar(screen, tx, r.y + 56, "Доверие", it.trust, "trust")
        self.bar(screen, tx, r.y + 84, "Напряжение", it.stress, "stress")
        ui.text(screen, f"Состояние: {it.mood()}", "s", INK, tx + 460, r.y + 56)
        ui.text(screen, "Ходов осталось: " + "● " * it.turns, "s", GOLD, tx + 460, r.y + 84)
        ui.text(screen, self.typer.visible(), "m", INK, tx, r.y + 124, r.right - tx - 24, 4)
        self.buttons = []
        y = r.y + 214
        for k, (name, label) in enumerate(TACTICS):
            rect = pygame.Rect(r.x + 20 + k * 292, y, 280, 38)
            on = not it.over
            ui.button(screen, rect, f"{k + 1}. {label}", on)
            self.buttons.append((rect, "tactic", name))
        ui.text(screen, "Вопросы (клавиши Q W R T Y U или мышь). Ответ зависит от того, как свидетель себя чувствует.",
                "s", DIM, r.x + 20, y + 52)
        y += 84
        for i, t in enumerate(it.topics):
            vis = it.visible(i)
            done = i in it.asked
            lab = f"{KEY_LABEL[i]}. {t['q']}" + ("  (получен ответ)" if done else "") if vis else f"{KEY_LABEL[i]}. ???"
            rect = pygame.Rect(r.x + 20, y, r.w - 40, 32)
            ui.button(screen, rect, lab, vis and not it.over and not done)
            self.why(screen, rect, i, vis, done)
            self.buttons.append((rect, "ask", i))
            y += 36
        rect = pygame.Rect(r.x + 20, r.bottom - 52, r.w - 40, 36)
        ui.button(screen, rect, "Закончить допрос (Esc)" if not it.over else "Уйти (Esc)")
        self.buttons.append((rect, "leave", None))
        if self.pick_mode:
            self.draw_pick(screen)

    def why(self, screen, rect, i, vis, done):
        """Пометка справа на кнопке вопроса: чего не хватает."""
        it, diff = self.it, self.g.state.diff
        if done or it.over:
            return
        if not vis:
            text, col = ("не хватает сведений" if diff == 1 else ""), DIM
        else:
            miss = it.missing(i)
            if not miss:
                text, col = ("готов ответить" if diff == 1 else ""), GOOD
            else:
                text, col = ", ".join(WHY[diff][m] for m in miss), (GOLD if diff == 1 else DIM)
        if text:
            img = ui.F["s"].render(text, True, col)
            screen.blit(img, (rect.right - img.get_width() - 14, ui.vy("s", rect)))

    def draw_pick(self, screen):
        ui.dim(screen, 170)
        r = pygame.Rect(240, 90, 800, 540)
        ui.panel(screen, r)
        ui.text(screen, "Какую улику показать? (колесо мыши: прокрутка, Esc: отмена)", "b", GOLD, r.x + 20, r.y + 14)
        self.pick_rects, y = [], r.y + 62
        for cid in self.g.state.clues[self.scroll:self.scroll + 11]:
            rect = pygame.Rect(r.x + 20, y, r.w - 40, 36)
            ui.button(screen, rect, content.act.CLUES[cid]["name"], True, False, "s")
            self.pick_rects.append((rect, cid))
            y += 42
