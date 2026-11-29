# Разговор с человеком: портрет, ответ, вопросы по порядку.
import pygame

import content
from core import keys
from engine import audio, people, ui
from settings import DIM, GOLD, GOOD, INK, WIDTH
from systems.dialogue import Conversation, display


class DialogScene:
    def __init__(self, game, npc):
        self.g = game
        self.data = content.act.NPCS[npc.id]
        self.conv = Conversation(self.data, game.state)
        from engine.typer import Typer
        from engine.voice import Speaker
        self.typer = Typer(Speaker(npc.id, self.data["look"]))
        self.typer.set(self.conv.answer)
        self.buttons = []
        from scenes.play import PlayScene
        self.backdrop = PlayScene(game)

    def pick(self, i):
        before = len(self.g.state.clues)
        if self.conv.ask(i):
            audio.play("blip")
            if len(self.g.state.clues) > before:
                audio.play("pickup")
        else:
            audio.play("click")

    def handle(self, event):
        typing = not self.typer.done
        if typing and (event.type == pygame.MOUSEBUTTONDOWN or
                       (event.type == pygame.KEYDOWN and not keys.escape(event))):
            self.typer.skip()                    # первое нажатие допечатывает реплику
            return
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.back_to_play()
            elif pygame.K_1 <= event.key <= pygame.K_9:
                self.pick(event.key - pygame.K_1)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, i in self.buttons:
                if rect.collidepoint(event.pos):
                    self.g.back_to_play() if i < 0 else self.pick(i)
                    return

    def update(self, dt):
        self.typer.set(self.conv.answer)
        self.typer.update(dt)

    def draw(self, screen):
        self.backdrop.draw(screen, prompt=False)
        ui.dim(screen)
        d, c = self.data, self.conv
        r = pygame.Rect(28, 240, WIDTH - 56, 460)
        ui.panel(screen, r)
        pr = pygame.Rect(r.x + 18, r.y + 18, 160, 160)
        pygame.draw.rect(screen, (40, 44, 58), pr.inflate(10, 10), border_radius=8)
        screen.blit(pygame.transform.scale(people.person_image(d["look"]), (160, 160)), pr)
        tx = pr.right + 28
        name, role = display(d, self.g.state)
        ui.text(screen, name, "b", GOLD, tx, r.y + 14)
        ui.text(screen, role, "s", DIM, tx + ui.F["b"].size(name)[0] + 14, r.y + 20)
        ui.text(screen, self.typer.visible(), "m", INK, tx, r.y + 54, r.right - tx - 24, 4)
        if c.new_clue and self.typer.done:
            ui.text(screen, f"Новая запись в блокноте: {content.act.CLUES[c.new_clue]['name']}", "s", GOOD, tx,
                    r.y + 158)
        self.buttons = []
        y = r.y + 192
        hidden = 0
        for i, t in enumerate(c.topics):
            st = c.status(i)
            if st == "locked":                   # следующие вопросы не показываем: только счётчик
                hidden += 1
                continue
            label = {"asked": f"{i + 1}. {t['q']}  (задан)", "open": f"{i + 1}. {t['q']}",
                     "need": f"{i + 1}. {t['q']}  [нужна зацепка]", "locked": f"{i + 1}. ???"}[st]
            rect = pygame.Rect(tx - 4, y, r.right - tx - 20, 30)
            ui.button(screen, rect, label, st in ("open", "asked"))
            self.buttons.append((rect, i))
            y += 34
        if hidden:
            ui.text(screen, f"Ещё вопросов: {hidden}. Они откроются по ходу разговора.", "s", DIM, tx, y + 4)
            y += 30
        rect = pygame.Rect(tx - 4, y, r.right - tx - 20, 30)
        ui.button(screen, rect, "Закончить разговор (Esc)")
        self.buttons.append((rect, -1))
