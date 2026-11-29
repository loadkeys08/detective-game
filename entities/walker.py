# Идущие и стоящие фигуры для слежки и ночных событий.
import pygame

from engine import people
from entities.npc import Entity
from systems.tail import tile_pos


class Figure(Entity):
    """Человек, которым управляет сцена слежки. pos обновляется снаружи."""
    interactive = False
    label = "вмешаться"

    def __init__(self, look, tile, tint_dark=False):
        super().__init__(tile)
        self.look, self.moving = look, False
        self.pos = tile_pos(*tile)
        self.visible = True

    def draw(self, surf, cam):
        if self.visible:
            bob = -2 if self.moving and (pygame.time.get_ticks() // 180) % 2 else 0
            people.draw_person(surf, self.look, self.pos, cam, bob)


class Watcher(Entity):
    """Тёмный силуэт в конце проулка: исчезает, когда подойдёшь."""
    label = ""
    interactive = False
    SIL = dict(skin="light", torso=62, torso_color=(10, 10, 14), hair="dark", hair_color=(8, 8, 10),
               hat="fedora", hat_color=(8, 8, 10), pants_color=(10, 10, 14))

    def __init__(self, tile):
        super().__init__(tile)
        self.gone, self.on = False, False

    def draw(self, surf, cam):
        if self.on and not self.gone:
            people.draw_person(surf, self.SIL, self.pos, cam, 0)

    def think(self, game, dt):
        self.on = game.state.battery < 55          # появляется, когда батарея уже садится
        if self.gone or not self.on or not game.level.dark:
            return
        if game.player.pos.distance_to(self.pos) < 150:
            self.gone = True
            game.state.add_clue("watcher")
            game.state.flag("watcher")
            game.toast("В конце проулка кто-то стоял. Теперь там пусто.", 4)
            from engine import audio
            audio.play("heart")
            audio.play("whisper")
