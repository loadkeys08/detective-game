# Заготовки для карт: здания, машины, комнаты, деревья.
from world.level import Level

STYLES = {   # плитки крыши (верх, низ) и кирпича/витрины
    "red": dict(top=2, roof=6, brick=(187, 188), shop=(224, 225)),
    "gray": dict(top=10, roof=14, brick=(189, 190), shop=(226, 227)),
    "sand": dict(top=26, roof=30, brick=(193, 194), shop=(230, 231)),
}
CARS = {"green": 623, "gray": 771, "orange": 919}   # левый верхний тайл машины


def building(lv, x, y, w, style="red", awning="green", door_x=None, target=None, spawn=None):
    """Здание высотой 5 плиток. Дверь работает, только если задана карта target."""
    s = STYLES[style]
    awn = (393, 394, 395, 396) if awning == "green" else (397, 398, 399, 400)
    door_x = x + w // 2 if door_x is None else door_x
    for c in range(w):
        lv.put(s["top"], x + c, y)
        lv.put(s["roof"], x + c, y + 1)
        lv.put(s["brick"][c % 2], x + c, y + 2)
        lv.put(s["brick"][(c + 1) % 2], x + c, y + 3)
        lv.put(s["shop"][c % 2], x + c, y + 4)
        lv.put(awn[c % 4], x + c, y + 3)
        if x + c == door_x:
            lv.put(982, x + c, y + 4)
        elif c % 2 == 1:
            lv.put(693, x + c, y + 4)
    for c in range(1, w - 1, 2):
        lv.put(580 + (c // 2) % 2, x + c, y + 2)
    if target:                       # стены вокруг двери, сама дверь проходима
        lv.block(x, y, w, 4)
        lv.block(x, y + 4, door_x - x, 1)
        lv.block(door_x + 1, y + 4, x + w - door_x - 1, 1)
        lv.door(door_x, y + 4, target, spawn)
    else:                            # декоративное здание: войти нельзя
        lv.block(x, y, w, 5)


def car(lv, x, y, color="green", flip=False):
    """Машина 3x2 плитки. y - нижний ряд. Столкновение только по низу кузова."""
    base = CARS[color] + (3 if flip else 0)
    lv.row([base, base + 1, base + 2], x, y - 1)
    lv.row([base + 37, base + 38, base + 39], x, y)
    lv.block(x, y - 1, 3, 2)


def backwall(lv, x, y, w, style="gray"):
    """Глухая задняя стена здания: кирпич без витрин и навесов."""
    t = STYLES[style]
    for c in range(w):
        lv.put(t["top"], x + c, y)
        lv.put(t["roof"], x + c, y + 1)
        for r in (2, 3, 4):
            lv.put(t["brick"][(c + r) % 2], x + c, y + r)
    for c in range(2, w - 2, 5):                 # редкие служебные окна
        lv.put(580, x + c, y + 3)
    lv.block(x, y, w, 5)


def my_car(lv, x, y, color="green", flip=False, label="сесть в свою машину"):
    """Машина детектива: единственный выход с уличной карты. Возвращает точку появления игрока."""
    from entities.npc import Spot
    car(lv, x, y, color, flip)
    lv.add(Spot(label, "travel", (x + 1, y + 1)))
    return (x + 1, y + 2)


def crosswalk(lv, x, y, w, h):
    """Зебра: плитки с белыми полосами поперёк дороги (дорога идёт слева направо)."""
    for r in range(h):
        for c in range(w):
            lv.ground[y + r][x + c] = 823


def table(lv, x, y, w=3):
    """Прямоугольный стол w плиток (одна плитка в высоту: столешница и ножки)."""
    lv.row([0] + [1] * (w - 2) + [2], x, y, "i")
    lv.block(x, y, w, 1)


def round_table(lv, x, y):
    """Овальный стол на две плитки."""
    lv.row([3, 4], x, y, "i")
    lv.block(x, y, 2, 1)


def small_table(lv, x, y):
    """Маленький круглый столик на одну плитку."""
    lv.put(33, x, y, "i", solid=True)


def chair(lv, x, y, side):
    """Стул: side - откуда стул смотрит на стол ('l' слева, 'r' справа, 'u' сверху, 'd' снизу)."""
    lv.put({"l": 56, "r": 57, "u": 54, "d": 55}[side], x, y, "i")


def counter(lv, x, y, w):
    """Стойка или шкаф в один ряд."""
    for i in range(w):
        lv.put(324 + i % 3, x + i, y, "i")
    lv.block(x, y, w, 1)


def water(lv, x, y, w, h):
    """Водоём с бетонной кромкой."""
    for r in range(h):
        for c in range(w):
            top, bot, left, right = r == 0, r == h - 1, c == 0, c == w - 1
            if top and left:
                t = 174
            elif top and right:
                t = 176
            elif bot and left:
                t = 248
            elif bot and right:
                t = 250
            elif top:
                t = 175
            elif bot:
                t = 249
            elif left:
                t = 211
            elif right:
                t = 213
            else:                                            # вода с редкими бликами
                t = 212 if (r * 5 + c * 3) % 11 == 0 else (214, 215)[(r + c) % 2]
            lv.ground[y + r][x + c] = t
    lv.block(x, y, w, h)


def room(name, w, h, exit_x, target, spawn, floor=706, wall=(187, 188), tint=(30, 20, 10, 40)):
    """Пустая комната со стенами и дверью внизу."""
    lv = Level(name, w, h, floor, tint, indoor=True)
    lv.fill(0, 0, w, h, [706, 707, 708] if floor == 706 else floor)
    for c in range(w):
        lv.put(wall[c % 2], c, 0)
        lv.put(wall[(c + 1) % 2], c, 1)
        lv.put(224 + c % 2, c, h - 1)
    for r in range(2, h - 1):
        lv.put(187, 0, r)
        lv.put(188, w - 1, r)
    lv.block(0, 0, w, 2)
    lv.block(0, 2, 1, h - 3)
    lv.block(w - 1, 2, 1, h - 3)
    lv.block(0, h - 1, exit_x, 1)
    lv.block(exit_x + 1, h - 1, w - exit_x - 1, 1)
    lv.put(982, exit_x, h - 1)
    lv.door(exit_x, h - 1, target, spawn)
    lv.start = (exit_x, h - 2)
    return lv
