# Карточка на весь экран: заставка главы, итог главы, подтверждение.
import pygame

from core import keys
from engine import audio, ui
from settings import BAD, DIM, GOLD, GOOD, HEIGHT, INK, WIDTH

TONES = {"win": GOOD, "mid": GOLD, "lose": BAD, None: GOLD}


class CardScene:
    def __init__(self, game, title, lines, hint, on_done, on_cancel=None, tone=None, sub=""):
        self.g, self.title, self.lines, self.hint = game, title, lines, hint
        self.on_done, self.on_cancel, self.tone, self.sub = on_done, on_cancel, tone, sub
        self.t = 0.0

    def total(self):
        return 0.5 + 0.45 * len(self.lines) + 0.4

    def handle(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if keys.confirm(event):
            if self.t < self.total():                # первое нажатие показывает весь текст
                self.t = self.total()
                return
            audio.play("click")
            self.on_done()
        elif keys.escape(event) and self.on_cancel:
            self.on_cancel()

    def update(self, dt):
        self.t += dt

    def draw(self, screen):
        ui.cinema_bg(screen, self.t)
        sub = self.sub.split(". ", 1)[1] if self.sub.startswith(self.title + ". ") else self.sub
        font = "title" if ui.F["title"].size(self.title)[0] < 1000 and len(self.title) < 14 else "title_m"
        # высота блока, чтобы поставить его по центру
        body = []
        for line in self.lines:
            dim = line.startswith("  ")
            body.append((ui.wrap(line.strip(), ui.F["m"], 860), dim))
        h_text = sum(len(w) * (ui.F["m"].get_height() + 6) + (4 if d else 16) for w, d in body)
        h = ui.F[font].get_height() + (40 if sub else 14) + 36 + h_text
        y = max(40, (HEIGHT - 60 - h) // 2)
        k = min(1.0, self.t / 0.5)
        title = ui.F[font].render(self.title, True, TONES[self.tone])
        title.set_alpha(int(255 * k))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, y))
        y += title.get_height() + 4
        if sub:
            ui.centered(screen, sub, "mono", DIM, WIDTH // 2, y + 4)
            y += 36
        w = int(220 * k)
        pygame.draw.line(screen, TONES[self.tone], (WIDTH // 2 - w, y + 14), (WIDTH // 2 + w, y + 14), 1)
        y += 40
        for i, (wrapped, dim) in enumerate(body):
            a = max(0.0, min(1.0, (self.t - 0.5 - 0.45 * i) / 0.5))
            if a <= 0:
                break
            for ln in wrapped:
                img = ui.F["m"].render(ln, True, DIM if dim else INK)
                img.set_alpha(int(255 * a))
                screen.blit(img, (WIDTH // 2 - 430, y))
                y += ui.F["m"].get_height() + 6
            y += 4 if dim else 16
        if self.t >= self.total():
            ui.centered(screen, self.hint, "m", GOLD if int(self.t * 2) % 2 == 0 else DIM, WIDTH // 2, HEIGHT - 60)
