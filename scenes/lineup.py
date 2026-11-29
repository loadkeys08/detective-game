# Опознание: шесть человек в ряду. Кэти по вашим записям описывает приметы, вы указываете на одного.
import pygame

from core import keys
from engine import audio, people, ui
from settings import BAD, DIM, GOLD, GOOD, INK, WIDTH
from systems import case2

LOOKS = [
    dict(skin="light", torso=62, torso_color=(200, 120, 50), hair="dark", hair_color=(60, 44, 34)),
    dict(skin="light", torso=62, torso_color=(200, 120, 50), hair="short2", hair_color=(120, 100, 60)),
    dict(skin="light", torso=62, torso_color=(200, 120, 50), hair="dark", hair_color=(40, 34, 30)),
    dict(skin="light", torso=62, torso_color=(200, 120, 50), hair="blond", hair_color=(150, 120, 70)),
    dict(skin="tan", torso=62, torso_color=(200, 120, 50), hair="short", hair_color=(30, 24, 20)),
    dict(skin="light", torso=62, torso_color=(200, 120, 50), hair="beard", hair_color=(110, 80, 50)),
]
PART = {"center": "по центру", "side": "сбоку"}
VOICE = {"soft": "мягкий", "sharp": "резкий"}
HEIGHT = {"tall": "высокий", "medium": "средний", "short": "невысокий"}
BUILD = {"athletic": "спортивный", "heavy": "плотный", "thin": "худой"}


class LineupScene:
    def __init__(self, game):
        self.g, self.sel, self.msg, self.done = game, None, "", False
        self.imgs = [pygame.transform.scale(people.person_image(look), (150, 150)) for look in LOOKS]
        self.rects = [pygame.Rect(60 + i * 195, 190, 170, 330) for i in range(6)]

    def pick(self):
        st = self.g.state
        if self.sel is None or self.done:
            return
        if self.sel == case2.TRUE_ONE:
            st.add_clue("u_lineup")
            self.g.found_clue("u_lineup")
            self.msg, self.done = "Кэти не колеблется: «Номер один. Это он». Протокол подписан.", True
            audio.play("win")
        else:
            audio.play("alarm")
            st.advance(1)
            self.msg = ("Кэти качает головой: «Нет... не он. Я не уверена». Опознание сорвано, ушёл день. "
                        "Сверьте приметы с её записями и попробуйте снова.")
            if st.days_left() == 0:
                self.g.timeout()

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if keys.escape(event):
                self.g.back_to_play()
            elif pygame.K_1 <= event.key <= pygame.K_6:
                self.sel = event.key - pygame.K_1
            elif event.key == pygame.K_RETURN:
                self.pick()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.sel = i
                    audio.play("click")

    def update(self, dt):
        pass

    def draw(self, screen):
        st = self.g.state
        screen.fill((16, 18, 26))
        ui.text(screen, "Опознание", "h", GOLD, 40, 14)
        known = [case2.FEAT_NAME[f] for f in case2.known_feats(st)]
        ui.text(screen, "Что вы знаете со слов Кэти: " + ("; ".join(known) if known else "почти ничего"), "s", INK,
                40, 74, 1200)
        ui.text(screen, "Клик или 1-6: выбрать. Enter: указать. Esc: выйти.", "s", DIM, 40, 124)
        for i, r in enumerate(self.rects):
            c = case2.LINEUP[i]
            ui.panel(screen, r, (58, 52, 40, 245) if self.sel == i else (30, 32, 42, 240),
                     GOLD if self.sel == i else (90, 94, 110), 8)
            screen.blit(self.imgs[i], (r.x + 10, r.y + 8))
            ui.centered(screen, str(i + 1), "b", GOLD, r.centerx, r.y + 162)
            lines = [f"Пробор: {PART[c['part']]}", f"Голос: {VOICE[c['voice']]}", f"Рост: {HEIGHT[c['height']]}",
                     f"Тело: {BUILD[c['build']]}", "Полоса: " + ("есть" if c["strip"] else "нет")]
            y = r.y + 196
            for line in lines:
                ui.text(screen, line, "s", INK, r.x + 8, y)
                y += 24
        if self.msg:
            ui.text(screen, self.msg, "m", GOOD if self.done else BAD, 60, 560, WIDTH - 120)
