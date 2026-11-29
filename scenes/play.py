# Основная сцена: ходьба по карте.
import pygame

from core import keys
from engine import audio, ui
from engine.weather import Darkness
from settings import BORDER as BORDER_C
from settings import DIM, GOLD, HEIGHT, INK, INTERACT_DIST, WIDTH
from systems import camera

HINT = "Стрелки: ходьба     E: действие     Shift: осмотреться     Tab: блокнот     Esc: пауза     M: музыка"


class PlayScene:
    highlight = True                     # подсветка объектов (в слежке выключена)

    def __init__(self, game):
        self.g = game
        self.darkness = Darkness()
        if not hasattr(game, "hl"):
            from engine.highlight import Highlighter
            game.hl, game.last_near = Highlighter(), None

    def nearest(self):
        best, best_d = None, INTERACT_DIST
        for e in self.g.level.entities:
            if not getattr(e, "interactive", True):
                continue
            d = self.g.player.pos.distance_to(e.pos)
            if d < best_d:
                best, best_d = e, d
        return best

    def handle(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if keys.confirm(event):
            e = self.nearest()
            if e:
                e.interact(self.g)
        elif keys.tab(event):
            self.g.open_notebook()
        elif keys.escape(event):
            self.g.open_pause(self)
        elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT) and self.highlight:
            if self.g.hl.look_around(self.g.player.pos):
                audio.play("sonar")

    def light_radius(self):
        """Радиус света фонаря (0 в светлых местах, малый круг при севшей батарее)."""
        lv, st = self.g.level, self.g.state
        if not lv.dark:
            return 0
        if st.battery <= 0:
            return 46
        return lv.dark * Darkness.flicker(self.g.time, st.battery / 75)

    def update(self, dt):
        g = self.g
        if g.level.weather:
            g.level.weather.update(dt)
        if g.level.dark and g.state.battery > 0:
            was = g.state.battery
            g.state.battery = max(0.0, g.state.battery - dt)
            if was > 20 >= g.state.battery:
                g.toast("Фонарь мигает: осталось меньше двадцати секунд.")
            if g.state.battery == 0:
                g.toast("Батарея села. Фонарь почти не светит: пора к машине.", 4)
                audio.play("click_flash")
        for e in g.level.entities:               # предметы и люди с собственной логикой (силуэт и т.п.)
            if hasattr(e, "think"):
                e.think(g, dt)
            if hasattr(e, "opened_ids"):
                e.opened_ids = g.state.opened
        g.player.update(dt, g.solids())
        g.hl.update(dt)
        g.goal_flash = max(0.0, getattr(g, "goal_flash", 0.0) - dt)
        near = self.nearest()
        if near is not g.last_near:              # тихий щелчок: можно действовать
            if near is not None and self.highlight:
                audio.play("tick")
            g.last_near = near
        if g.player.step_event:
            audio.play("step_wood" if g.level.indoor else "step_street")
        for rect, key, spawn in g.level.doors:
            if g.player.rect.colliderect(rect):
                g.go_to(key, spawn)
                break

    def to_screen(self, pos):
        """Точка мира -> точка экрана (с учётом камеры и увеличения комнат)."""
        return ((pos.x - self.cam.x) * self.zoom + self.off[0], (pos.y - self.cam.y) * self.zoom + self.off[1])

    def draw_world(self, target, cam, prompt=True):
        g, lv = self.g, self.g.level
        target.blit(lv.surface, (-cam.x, -cam.y))
        if self.highlight:
            g.hl.draw_doors(target, cam, g, g.time)          # свет из дверей - часть мира
        drawables = [(g.player.pos.y, g.player)] + [(e.pos.y, e) for e in lv.entities]
        for _, obj in sorted(drawables, key=lambda t: t[0]):     # дальние рисуются первыми
            obj.draw(target, cam)
        if lv.over_surface:                                       # кроны деревьев поверх людей
            target.blit(lv.over_surface, (-cam.x, -cam.y))

    def draw_highlight(self, screen, prompt):
        """Контуры, уголки и значки: поверх тонировки, чтобы читались чётко."""
        g = self.g
        plan = g.hl.plan(g, self.nearest() if prompt else None, bool(g.level.dark))
        if not plan and g.hl.wave_t is None:
            return
        if self.zoom == 1.0:
            layer, cam = screen, self.cam
        else:
            layer, cam = pygame.Surface(g.level.surface.get_size(), pygame.SRCALPHA), pygame.Vector2(0, 0)
        for e, kind, st, a_line, _ in plan:
            if kind == "talk" and a_line > 0.02:
                g.hl.draw_outline(layer, cam, e, st, a_line, g.time)
        g.hl.draw_marks(layer, cam, g, plan, g.time)
        g.hl.draw_wave(layer, cam)
        if layer is not screen:
            size = (int(layer.get_width() * self.zoom), int(layer.get_height() * self.zoom))
            screen.blit(pygame.transform.scale(layer, size), self.off)

    def draw(self, screen, prompt=True):
        g, lv = self.g, self.g.level
        lw, lh = lv.surface.get_size()
        self.zoom, self.off = 1.0, (0, 0)
        if lw < WIDTH or lh < HEIGHT - 60:             # маленькая комната: увеличиваем, чтобы не было чёрных полей
            self.zoom = min(WIDTH / lw, (HEIGHT - 100) / lh, 2.4)
            self.cam = pygame.Vector2(0, 0)
            world = pygame.Surface((lw, lh))
            self.draw_world(world, self.cam)
            size = (int(lw * self.zoom), int(lh * self.zoom))
            self.off = ((WIDTH - size[0]) // 2, (HEIGHT - size[1]) // 2 + 4)
            screen.fill((16, 12, 14))
            screen.blit(pygame.transform.scale(world, size), self.off)
        else:
            self.cam = camera.follow(lv, g.player.pos, 32)
            self.draw_world(screen, self.cam)
        screen.blit(lv.overlay, (0, 0))
        if lv.dark:
            px, py = self.to_screen(g.player.pos)
            self.darkness.draw(screen, (int(px), int(py - 20)), self.light_radius())
        if lv.weather:
            lv.weather.draw(screen)
        if self.highlight:
            self.draw_highlight(screen, prompt)
        self.hud(screen, self.cam, prompt)

    def goal_line(self, screen, y):
        """Строка цели под датой. Новая цель на пару секунд вспыхивает."""
        from systems import leads
        g = self.g
        text = leads.goal_text(g.state)
        if not text:
            return
        if text != getattr(g, "last_goal", None):
            if getattr(g, "last_goal", None) is not None:
                g.goal_flash = 2.4
                audio.play("page")
            g.last_goal = text
        flash = getattr(g, "goal_flash", 0.0)
        font = ui.F["s"]
        while font.size(text)[0] > 860 and " " in text:
            text = text.rsplit(" ", 1)[0].rstrip(",.:;") + "…"
        img = font.render(text, True, INK)
        tag = font.render("НОВАЯ ЦЕЛЬ" if flash > 0 else "ЦЕЛЬ", True, GOLD)
        w = img.get_width() + tag.get_width() + 50
        r = pygame.Rect(WIDTH // 2 - w // 2, y, w, 32)
        glow = min(1.0, flash / 0.6) if flash > 0 else 0.0
        border = tuple(int(BORDER_C[i] + (GOLD[i] - BORDER_C[i]) * glow) for i in range(3))
        ui.panel(screen, r, (16, 18, 26, 215), border, 6)
        pygame.draw.rect(screen, GOLD, (r.x + 10, r.centery - 5, 4, 10))
        screen.blit(tag, (r.x + 22, ui.vy("s", r)))
        screen.blit(img, (r.x + 34 + tag.get_width(), ui.vy("s", r)))

    def hud(self, screen, cam, prompt):
        g = self.g
        name = ui.F["m"].render(g.level.name, True, INK)
        r = pygame.Rect(14, 12, name.get_width() + 28, 36)
        ui.panel(screen, r)
        screen.blit(name, (r.x + 14, ui.vy("m", r)))
        n = ui.F["m"].render(f"Улики: {len(g.state.clues)}", True, GOLD)
        r = pygame.Rect(WIDTH - n.get_width() - 42, 12, n.get_width() + 28, 36)
        ui.panel(screen, r)
        screen.blit(n, (r.x + 14, ui.vy("m", r)))
        extra = f"    батарея: {int(g.state.battery)} с" if g.level.dark else ""
        d = ui.F["m"].render(f"{g.state.date_text()}    осталось дней: {g.state.days_left()}{extra}", True, INK)
        r = pygame.Rect(WIDTH // 2 - d.get_width() // 2 - 14, 12, d.get_width() + 28, 36)
        ui.panel(screen, r)
        screen.blit(d, (r.x + 14, ui.vy("m", r)))
        if self.highlight:
            self.goal_line(screen, r.bottom + 8)
        if g.toast_time > 0:
            t = ui.F["m"].render(g.toast_text, True, INK)
            r = pygame.Rect(0, 0, t.get_width() + 36, 40)
            r.center = (WIDTH // 2, HEIGHT - 80)
            ui.panel(screen, r, (20, 22, 30, 240), GOLD, 8)
            screen.blit(t, (r.x + 18, ui.vy("m", r)))
        ui.panel(screen, pygame.Rect(0, HEIGHT - 32, WIDTH, 32), (14, 16, 22, 215), (14, 16, 22), 0)
        ui.centered(screen, HINT, "s", DIM, WIDTH // 2, HEIGHT - 27)
        e = self.nearest() if prompt else None
        if e:
            img = ui.F["s"].render(f"E: {e.label}", True, INK)
            r = pygame.Rect(0, 0, img.get_width() + 24, 28)
            sx, sy = self.to_screen(e.pos)
            r.center = (sx, sy - 46 * self.zoom)
            if getattr(e, "action", None) == "travel":       # над машиной подсказка закрыла бы кузов
                r.center = (sx, sy + 26 * self.zoom)
            r.clamp_ip(screen.get_rect())
            ui.panel(screen, r, (20, 22, 30, 235), GOLD, 6)
            screen.blit(img, (r.x + 12, ui.vy("s", r)))
