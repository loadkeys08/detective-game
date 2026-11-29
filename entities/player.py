# Игрок: ввод, движение со столкновениями, анимация шагов.
import pygame

from engine import people
from settings import ANIM_FPS, PLAYER_SPEED, TILE

LOOK = dict(skin="light", torso=62, torso_color=(176, 150, 108), hair="short2",
            hair_color=(70, 50, 38), hat="fedora", hat_color=(84, 66, 52))


class Player:
    def __init__(self):
        self.pos = pygame.Vector2()
        self.rect = people.feet_rect(self.pos)
        self.anim_time, self.frame, self.step_event = 0, 0, False

    def place(self, tile):
        self.pos.update(tile[0] * TILE + TILE / 2, tile[1] * TILE + TILE - 2)
        self.rect = people.feet_rect(self.pos)

    def read_input(self):
        k = pygame.key.get_pressed()
        d = pygame.Vector2(0, 0)
        d.x = (k[pygame.K_RIGHT] or k[pygame.K_d]) - (k[pygame.K_LEFT] or k[pygame.K_a])
        d.y = (k[pygame.K_DOWN] or k[pygame.K_s]) - (k[pygame.K_UP] or k[pygame.K_w])
        return d.normalize() if d.length() > 0 else d

    def move(self, d, dt, solids):
        """Сначала двигаем по X и проверяем стены, потом по Y."""
        self.pos.x += d.x * PLAYER_SPEED * dt
        self.rect = people.feet_rect(self.pos)
        for i in self.rect.collidelistall(solids):
            wall = solids[i]
            if d.x > 0:
                self.rect.right = wall.left
            elif d.x < 0:
                self.rect.left = wall.right
            self.pos.x = self.rect.centerx
        self.pos.y += d.y * PLAYER_SPEED * dt
        self.rect = people.feet_rect(self.pos)
        for i in self.rect.collidelistall(solids):
            wall = solids[i]
            if d.y > 0:
                self.rect.bottom = wall.top
            elif d.y < 0:
                self.rect.top = wall.bottom
            self.pos.y = self.rect.bottom

    def animate(self, d, dt):
        old = self.frame
        self.anim_time = self.anim_time + dt if d.length() > 0 else 0
        self.frame = int(self.anim_time * ANIM_FPS) % 4
        # шаг звучит, когда нога опустилась (кадр 1 или 3)
        self.step_event = d.length() > 0 and self.frame != old and self.frame in (1, 3)

    def update(self, dt, solids):
        d = self.read_input()
        self.move(d, dt, solids)
        self.animate(d, dt)

    def draw(self, surf, cam):
        people.draw_person(surf, LOOK, self.pos, cam, -2 if self.frame in (1, 3) else 0)
