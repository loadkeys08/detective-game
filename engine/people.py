# Люди: сборка спрайта из слоёв и рисование с тенью.
import pygame

from engine import assets
from settings import TILE

BASES = {"light": 0, "tan": 54, "brown": 108}
PANTS = 57
HAIR = {"short": 19, "short2": 73, "long": 20, "long2": 74, "blond": 235, "blond_long": 236,
        "dark": 239, "dark_long": 240, "red": 23, "beard": 21, "none": None}
_cache, _shadow = {}, []


def tint(surf, color, boost=1.3):
    """Перекрашивает картинку в цвет, сохраняя светотени."""
    out = surf.copy()
    for x in range(out.get_width()):
        for y in range(out.get_height()):
            r, g, b, a = out.get_at((x, y))
            if a:
                k = (r * 0.3 + g * 0.59 + b * 0.11) / 255 * boost
                out.set_at((x, y), tuple(min(255, int(c * k)) for c in color) + (a,))
    return out


def _hat(img, kind, color):
    dark = tuple(int(c * 0.65) for c in color)
    pygame.draw.rect(img, color, (4, 0, 8, 3))
    if kind == "fedora":
        pygame.draw.rect(img, dark, (4, 2, 8, 1))
        pygame.draw.rect(img, color, (2, 3, 12, 1))
    else:                                           # фуражка
        pygame.draw.rect(img, dark, (3, 3, 10, 1))
        pygame.draw.rect(img, (230, 200, 90), (7, 1, 2, 1))


def make_person(skin="light", torso=62, torso_color=None, hair="short", hair_color=None,
                hat=None, hat_color=(80, 62, 50), pants_color=(60, 62, 78)):
    """Собирает человека из слоёв: тело, штаны, одежда, волосы, шапка."""
    img = pygame.Surface((16, 16), pygame.SRCALPHA)
    img.blit(assets.CHARS.raw(BASES[skin]), (0, 0))
    img.blit(tint(assets.CHARS.raw(PANTS), pants_color), (0, 0))
    layer = assets.CHARS.raw(torso)
    img.blit(tint(layer, torso_color) if torso_color else layer, (0, 0))
    if HAIR.get(hair) is not None:
        layer = assets.CHARS.raw(HAIR[hair])
        img.blit(tint(layer, hair_color, 1.0) if hair_color else layer, (0, 0))
    if hat:
        _hat(img, hat, hat_color)
    return pygame.transform.scale(img, (TILE, TILE))


def person_image(look):
    """Спрайт по описанию (запоминается, чтобы не собирать заново)."""
    key = tuple(sorted(look.items()))
    if key not in _cache:
        _cache[key] = make_person(**look)
    return _cache[key]


def feet_rect(pos):
    """Коробка столкновений у ног: стоять можно вплотную к стене."""
    r = pygame.Rect(0, 0, 20, 12)
    r.midbottom = (round(pos.x), round(pos.y))
    return r


def draw_person(surf, look, pos, cam, bob=0):
    """Тень под ногами и спрайт; pos - точка между ног."""
    if not _shadow:
        s = pygame.Surface((26, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (0, 0, 0, 90), s.get_rect())
        _shadow.append(s)
    x, y = pos.x - cam.x, pos.y - cam.y
    surf.blit(_shadow[0], (x - 13, y - 7))
    surf.blit(person_image(look), (x - TILE // 2, y - TILE + 2 + bob))
