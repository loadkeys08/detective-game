# Слежка: идёшь за целью, не попадаясь ей на глаза. События происходят на маршруте.
import pygame

import content
from core import keys
from engine import audio, ui
from entities.walker import Figure
from scenes.play import PlayScene
from settings import BAD, DIM, GOLD, GOOD, HEIGHT, INK, TILE, WIDTH
from systems import tail as T


class TailScene(PlayScene):
    highlight = False

    def __init__(self, game, case):
        super().__init__(game)
        self.case, self.ready, self.result = case, False, None
        self.cfg = content.act.TAILS[case]
        self.suspicion, self.heart, self.t = 0.0, 0.0, 0.0
        self.observed, self.lure_timer, self.intervened = set(), None, False
        self.student, self.exit_phase = None, False

    def setup(self):
        g, cfg = self.g, self.cfg
        self.walker = T.Walker(cfg["route"], cfg.get("speed", 105))
        self.fig = Figure(cfg["look"], (0, 0))
        g.level.entities.append(self.fig)
        self.extra = [Figure(look, tile) for look, tile in cfg.get("extra", [])]
        g.level.entities += self.extra
        self.ready = True
        g.toast(cfg["intro"], 5)

    def cleanup(self):
        lv = self.g.level
        for f in [self.fig, self.student] + getattr(self, "extra", []):
            if f in lv.entities:
                lv.entities.remove(f)

    # --- Ход сцены ---
    def update(self, dt):
        g = self.g
        if g.level_key != self.cfg["level"]:      # ещё идёт плавный переход
            return
        if not self.ready:
            self.setup()
        if self.result:
            return
        super().update(dt)
        self.t += dt
        walls = g.level.solids
        w, p = self.walker, g.player.pos
        ev = w.update(dt)
        if w.glancing():
            d = p - w.pos
            if d.length() > 0:
                w.facing = d.normalize()
        self.fig.pos, self.fig.moving = w.pos.copy(), w.moving
        self.events(ev, walls)
        if self.student:
            self.update_student(dt)
        # подозрение: растёт, когда цель видит игрока
        self.suspicion = max(0.0, self.suspicion + T.suspicion_rate(w, p, walls) * dt)
        self.beat(dt)
        if self.suspicion >= 100:
            self.end("detected")
        elif (p - w.pos).length() > T.LOST and not self.lure_timer:
            self.end("lost")
        elif w.done and self.cfg.get("end_on_done"):
            ev, yes, no = self.cfg["end_on_done"]
            self.end(yes if ev in self.observed else no)
        elif self.lure_timer is not None:
            self.lure_timer -= dt
            if self.lure_timer <= 0:
                self.end("missed")

    def events(self, ev, walls):
        w = self.walker
        if ev:
            self.event_name = ev
        # событие длится, пока цель на узле (пауза): наблюдать можно всё это время
        node = w.nodes[w.i]
        if w.wait > 0 and node[3] in self.cfg["watch"]:
            if T.can_observe(w, self.g.player.pos, walls):
                if node[3] not in self.observed:
                    self.observed.add(node[3])
                    self.g.toast(self.cfg["watch"][node[3]], 3)
                    audio.play("click_flash")
        if ev == "lure":
            lure = self.cfg["lure"]
            self.lure_timer = T.LURE_TIME
            self.student = Figure(*lure["student"])
            self.g.level.entities.append(self.student)
            self.s_walker = T.Walker(lure["route"], 85)
            self.g.toast(lure["text"], 4)
            audio.play("whisper")

    def update_student(self, dt):
        s = self.s_walker
        s.update(dt)
        self.student.pos, self.student.moving = s.pos.copy(), s.moving
        if self.lure_timer is not None and self.lure_timer < 7 and not self.exit_phase:
            self.exit_phase = True                  # они уходят вместе за край площади
            lure = self.cfg["lure"]
            self.s_walker = T.Walker(lure["exit_route"], 70)
            self.walker = T.Walker(lure["walker_exit"], 70)

    def beat(self, dt):
        """Сердце бьётся чаще, когда подозрение растёт."""
        if self.suspicion > 25:
            self.heart -= dt
            if self.heart <= 0:
                audio.play("heart")
                self.heart = max(0.45, 1.3 - self.suspicion / 90)

    def handle(self, event):
        if event.type == pygame.KEYDOWN and keys.confirm(event) and self.lure_timer is not None:
            if self.g.player.pos.distance_to(self.fig.pos) < 3.6 * TILE:
                self.intervened = True
                self.end("intervene")
            else:
                self.g.toast("Слишком далеко. Подойдите ближе.", 2)
            return
        if event.type == pygame.KEYDOWN and keys.escape(event) and not self.result:
            self.end("abort")
            return
        if not self.result:
            super().handle(event)

    def end(self, result):
        self.result = result
        self.cleanup()
        self.g.finish_tail(self.case, result, self.observed)

    # --- Рисование ---
    def hud(self, screen, cam, prompt):
        super().hud(screen, cam, False)
        if not self.ready:
            return
        r = pygame.Rect(WIDTH // 2 - 160, 58, 320, 22)
        ui.panel(screen, r, (20, 22, 30, 230), (90, 94, 110), 6)
        col = GOOD if self.suspicion < 40 else (GOLD if self.suspicion < 75 else BAD)
        pygame.draw.rect(screen, col, (r.x + 3, r.y + 3, int((r.w - 6) * min(100, self.suspicion) / 100), r.h - 6),
                         border_radius=4)
        ui.centered(screen, "ПОДОЗРЕНИЕ", "s", INK, WIDTH // 2, r.y + 1)
        dist = (self.g.player.pos - self.walker.pos).length() / TILE
        far = dist > 11
        ui.centered(screen, "Он уходит из виду, ближе!" if far else "Держитесь на расстоянии. Прячьтесь за деревьями.",
                    "s", BAD if far else DIM, WIDTH // 2, r.bottom + 4)
        if self.lure_timer is not None:
            ui.centered(screen, f"Вмешайтесь! Осталось {int(self.lure_timer) + 1} с", "b", BAD, WIDTH // 2,
                        HEIGHT - 120)
