# Карты акта I: озеро Уоллис, общежитие, центр помощи, квартира Лиз.
from content.act1.people import NPCS
from engine.weather import Weather
from entities.npc import Npc, Pickup
from entities.walker import Watcher
from world import builders as b
from world import props as P
from world import terrain as T
from world.level import Level

CAR_SPAWN = {"lake": (13, 30), "dorm": (17, 16), "clinic": (9, 10), "apartment": (7, 10)}


def npc(lv, npc_id, x, y):
    lv.add(Npc(npc_id, (x, y), NPCS[npc_id]["look"]))


def build_lake():
    lv = Level("Озеро Уоллис", 56, 36, 888, tint=(14, 18, 36, 40))
    lv.fill(0, 0, 56, 36, [888, 889])
    b.water(lv, 4, 3, 48, 9)                                # озеро
    lv.fill(0, 12, 56, 4, [894, 895])                       # пляж
    T.patch(lv, [(26, 16, 3, 10), (25, 15, 5, 2)])          # тропа от пляжа к стоянке
    lv.fill(8, 26, 40, 8, 714)                              # стоянка
    for x, y, c, f in ((12, 29, "gray", False), (20, 31, "orange", True),
                       (34, 28, "green", False), (41, 31, "gray", True)):
        b.car(lv, x, y, c, f)
    b.my_car(lv, 12, 29, "gray")
    P.edge(lv)
    for x, y in ((4, 19), (9, 22), (3, 26), (4, 32), (50, 19), (46, 22), (52, 27), (51, 33),
                 (16, 20), (22, 23), (35, 21), (41, 23)):
        P.tree(lv, x, y, 438 + (x * 5 + y) % 2)
    for x, y in ((18, 14), (36, 14)):                       # скамейки на пляже
        P.bench(lv, x, y)
    for x, y in ((24, 25), (31, 25), (10, 25), (46, 25)):
        P.lamp(lv, x, y)
    npc(lv, "nora", 14, 14)
    npc(lv, "lanz", 44, 13)
    npc(lv, "earl", 28, 25)
    lv.add(Pickup("booth", (31, 25), glint=False))
    lv.weather = Weather(0.0, 0.42)
    lv.start = CAR_SPAWN["lake"]
    lv.render()
    return lv


def build_dorm(night=False):
    lv = Level("Проулок ночью" if night else "Общежитие на Третьей", 40, 26, 888,
               tint=(4, 6, 24, 150) if night else (10, 12, 34, 80))
    lv.fill(0, 0, 40, 26, [888, 889])
    lv.fill(0, 12, 40, 1, [703, 704, 705])                  # тротуар у двора
    lv.fill(0, 13, 40, 4, 714)                              # проулок
    lv.fill(0, 17, 40, 1, [703, 704, 705])
    b.building(lv, 6, 2, 28, "gray", "orange")              # общежитие
    b.building(lv, 4, 18, 32, "sand", "green")              # склад напротив
    b.my_car(lv, 16, 15, "orange")
    P.edge(lv)
    for x, y in ((9, 11), (21, 11), (33, 11)):              # деревья на газоне
        P.tree(lv, x, y, 438 + (x + y) % 2)
    P.flowerbed(lv, 13, 7, 3, 1)
    P.flowerbed(lv, 25, 7, 3, 1)
    for x in (10, 24, 36):
        P.lamp(lv, x, 12)
    for x in (12, 30):
        P.lamp(lv, x, 17)
    if night:
        lv.dark = 175
        lv.weather = Weather(0.75, 0.3)
        for oid, x, y in (("tip", 6, 14), ("plaster", 34, 16), ("hairpin", 23, 13), ("butts", 12, 12)):
            lv.add(Pickup(oid, (x, y), glint=True))
        lv.add(Watcher((37, 14)))
    else:
        npc(lv, "jill", 12, 10)
        npc(lv, "gann", 30, 12)
        lv.weather = Weather(0.4, 0.2)
    lv.start = CAR_SPAWN["dorm"]
    lv.render()
    return lv


def build_clinic():
    lv = b.room("Центр помощи по телефону", 20, 12, 9, "@travel", (0, 0), tint=(12, 18, 28, 50))
    b.counter(lv, 4, 2, 6)
    for x, t in ((12, 340), (13, 341), (2, 16), (17, 17), (15, 18)):
        lv.put(t, x, 2, "i")
    for x in (4, 12):                                       # рабочие столы с телефонами
        b.table(lv, x, 5)
        b.chair(lv, x + 1, 4, "u")
        b.chair(lv, x + 1, 6, "d")
    npc(lv, "ann", 9, 8)
    lv.start = CAR_SPAWN["clinic"]
    lv.render()
    return lv


def build_apartment():
    lv = b.room("Квартира Лиз Кэмпбелл", 16, 12, 7, "@travel", (0, 0), tint=(26, 18, 10, 55))
    b.counter(lv, 3, 2, 3)
    b.counter(lv, 11, 2, 3)                                 # шкаф Артура
    for x, t in ((7, 18), (9, 340), (10, 341), (1, 16)):
        lv.put(t, x, 2, "i")
    b.table(lv, 5, 6)
    b.chair(lv, 6, 5, "u")
    b.chair(lv, 6, 7, "d")
    lv.add(Pickup("wardrobe", (12, 3)))
    npc(lv, "liz", 9, 8)
    lv.start = CAR_SPAWN["apartment"]
    lv.render()
    return lv


BUILDERS = {"lake": build_lake, "dorm": build_dorm, "dorm_night": lambda: build_dorm(True), "clinic": build_clinic,
            "apartment": build_apartment}
