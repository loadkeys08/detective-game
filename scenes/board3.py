# Доска дела акта III: десять доказательств и что нужно для каждого.
import pygame

import content
from core import keys
from engine import audio, ui
from settings import DIM, GOLD, GOOD, INK
from systems import case3 as case2


class BoardScene:
    def __init__(self, game):
        self.g = game

    def handle(self, event):
        if event.type == pygame.KEYDOWN and (keys.escape(event) or keys.tab(event)):
            audio.play("page")
            self.g.back_to_play()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.g.back_to_play()

    def update(self, dt):
        pass

    def need(self, p):
        C = content.act.CLUES
        if "sets" in p:
            return " или ".join(" + ".join(C[c]["name"] for c in g) for g in p["sets"][:2])
        n, ids = p["any_n"]
        return f"любые {n} из: " + ", ".join(C[c]["name"] for c in ids[:4]) + ("..." if len(ids) > 4 else "")

    def draw(self, screen):
        st = self.g.state
        screen.fill((16, 18, 26))
        got = case2.proofs(st)
        ui.text(screen, "Доска дела", "h", GOLD, 40, 14)
        ui.text(screen, f"Доказательств: {len(got)} из {len(content.act.PROOFS)}. Для обвинения нужно "
                f"{content.act.STRONG}. Esc или Tab: вернуться.", "s", DIM, 40, 74)
        y = 108
        for pid, p in content.act.PROOFS.items():
            ok = pid in got
            r = pygame.Rect(40, y, 1200, 52)
            ui.panel(screen, r, (30, 40, 34, 240) if ok else (30, 32, 42, 240), GOOD if ok else (90, 94, 110), 8)
            ui.text(screen, ("[x] " if ok else "[ ] ") + p["name"], "m", GOOD if ok else INK, r.x + 14, r.y + 4)
            ui.text(screen, self.need(p), "s", DIM, r.x + 14, r.y + 28, 1170)
            y += 58
