# Люди и предметы, с которыми можно взаимодействовать (клавиша E).
import pygame

import content
from engine import people
from settings import TILE


class Entity:
    label = ""
    solid = False

    def __init__(self, tile):
        # pos - точка между ног (низ плитки)
        self.pos = pygame.Vector2(tile[0] * TILE + TILE / 2, tile[1] * TILE + TILE - 2)

    def blocker(self):
        return people.feet_rect(self.pos) if self.solid else None

    def draw(self, surf, cam):
        pass

    def interact(self, game):
        pass


class Npc(Entity):
    label = "поговорить"
    solid = True

    def __init__(self, npc_id, tile, look):
        super().__init__(tile)
        self.id, self.look = npc_id, look

    def draw(self, surf, cam):
        people.draw_person(surf, self.look, self.pos, cam)

    def interact(self, game):
        if self.id in content.act.DUELS:
            game.open_interrogation(self)
        else:
            game.open_dialog(self)


class Pickup(Entity):
    """Предмет на карте: осмотр даёт улику, если выполнено условие."""
    label = "осмотреть"
    opened_ids = ()

    def __init__(self, obj_id, tile, icon=351, glint=False, prop=None):
        super().__init__(tile)
        self.id, self.icon, self.glint, self.prop = obj_id, icon, glint, prop

    def draw_prop(self, surf, cam):
        """Небольшая вещь на столе или полке: бумаги, карта, брошюра, ключ."""
        x, y = int(self.pos.x - cam.x), int(self.pos.y - cam.y - 14)
        paper, ink = (226, 218, 196), (120, 110, 96)
        if self.prop == "papers":
            for i, dx in enumerate((-7, -3, 1)):
                pygame.draw.rect(surf, paper, (x + dx - 4, y - 4 + i, 12, 9))
                pygame.draw.rect(surf, ink, (x + dx - 4, y - 4 + i, 12, 9), 1)
        elif self.prop == "map":
            pygame.draw.rect(surf, (222, 214, 170), (x - 9, y - 6, 18, 12))
            pygame.draw.line(surf, (190, 70, 60), (x - 7, y + 2), (x + 6, y - 3), 2)
            pygame.draw.line(surf, (90, 130, 170), (x - 5, y - 5), (x - 2, y + 5), 1)
            pygame.draw.rect(surf, ink, (x - 9, y - 6, 18, 12), 1)
        elif self.prop == "booklet":
            pygame.draw.rect(surf, (70, 110, 150), (x - 6, y - 7, 12, 14))
            pygame.draw.rect(surf, paper, (x - 4, y - 4, 8, 3))
            pygame.draw.rect(surf, (40, 60, 90), (x - 6, y - 7, 12, 14), 1)
        elif self.prop == "key":
            pygame.draw.circle(surf, (200, 180, 90), (x - 4, y), 3, 2)
            pygame.draw.line(surf, (200, 180, 90), (x - 1, y), (x + 6, y), 2)
            pygame.draw.line(surf, (200, 180, 90), (x + 5, y), (x + 5, y + 3), 2)
            pygame.draw.line(surf, (60, 150, 80), (x - 7, y - 2), (x - 10, y + 4), 1)   # зелёная нитка

    def draw(self, surf, cam):
        """Ночью предмет чуть поблёскивает: его видно только в свете фонаря."""
        if self.prop and self.id not in self.opened_ids:
            self.draw_prop(surf, cam)
        if self.glint and self.id not in self.opened_ids:
            import math
            t = pygame.time.get_ticks() / 1000
            k = 0.55 + 0.45 * math.sin(t * 4 + self.pos.x)          # блик мерцает
            p = (int(self.pos.x - cam.x), int(self.pos.y - cam.y - 8))
            pygame.draw.circle(surf, (int(255 * k), int(240 * k), int(170 * k)), p, 3)
            pygame.draw.circle(surf, (255, 255, 255), p, 1)

    def interact(self, game):
        o = content.act.OBJECTS[self.id]
        if self.id in game.state.opened:
            game.toast(o["done"])
        elif not game.state.has(o["requires"]):
            game.toast(o["denied"])
        else:
            game.state.opened.append(self.id)
            self.opened_ids = game.state.opened
            game.state.add_clue(o["gives"])
            game.found_clue(o["gives"])


class Spot(Entity):
    """Невидимая точка действия: машина, картотека. action: travel или records."""

    def __init__(self, label, action, tile):
        super().__init__(tile)
        self.label, self.action = label, action

    def interact(self, game):
        actions = {"travel": game.open_travel, "records": game.open_records}
        actions.get(self.action, getattr(game, "act_" + self.action, None))()
