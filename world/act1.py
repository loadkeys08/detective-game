# Карты акта I: университетский район Сиэтла, участок, кофейня.
from content.act1.people import NPCS
from engine.weather import Weather
from entities.npc import Npc, Spot
from world import builders as b
from world import props as P
from world.level import Level


def npc(lv, npc_id, x, y):
    lv.add(Npc(npc_id, (x, y), NPCS[npc_id]["look"]))


def build_street(night=False, cast=None):
    """cast - кто стоит на улице днём (по умолчанию люди акта I)."""
    tint = (4, 6, 22, 178) if night else (10, 14, 40, 70)
    lv = Level("Университетский район, ночь" if night else "Университетский район, Сиэтл", 64, 40, 888, tint=tint)
    lv.fill(0, 0, 64, 40, [888, 889])                       # трава
    lv.fill(0, 7, 64, 2, [703, 704, 705])                   # северный тротуар
    lv.fill(0, 9, 64, 6, 714)                               # дорога
    lv.fill(0, 11, 64, 2, 716)                              # двойная жёлтая линия
    lv.fill(0, 15, 64, 2, [703, 704, 705])                  # южный тротуар
    lv.fill(26, 17, 4, 23, [740, 741, 742])                 # аллея в парк
    lv.fill(18, 22, 28, 9, [706, 707, 708])                 # площадь кампуса
    b.crosswalk(lv, 28, 9, 3, 6)
    b.crosswalk(lv, 46, 9, 3, 6)
    # здания (двери только у участка и кофейни)
    b.building(lv, 2, 2, 7, "red", "green")
    b.building(lv, 10, 2, 8, "sand", "orange")
    b.building(lv, 19, 2, 6, "gray", "green")
    b.building(lv, 26, 2, 9, "red", "orange", 30, "station", (11, 12))
    b.building(lv, 36, 2, 6, "sand", "green")
    b.building(lv, 43, 2, 9, "red", "green", 47, "cafe", (8, 8))
    b.building(lv, 53, 2, 9, "gray", "orange")
    for x in (9, 18, 25, 35, 42, 52):                        # узкие проходы между домами
        lv.fill(x, 2, 1, 5, [703, 704, 705])
        lv.block(x, 2, 1, 5)
    P.edge(lv)
    # фонари вдоль улицы
    for x in (8, 20, 38, 56):
        P.lamp(lv, x, 8)
    for x in (12, 22, 40, 52):
        P.lamp(lv, x, 16)
    # деревья: ряды вдоль дорожек и по углам лужаек
    for x, y in ((5, 20), (12, 20), (8, 27), (4, 33), (13, 34), (8, 38),
                 (49, 20), (56, 20), (58, 27), (51, 33), (59, 35), (47, 38),
                 (22, 36), (31, 36), (39, 36)):
        P.tree(lv, x, y, 438 + (x * 7 + y) % 2)
    for x, y in ((23, 23), (31, 23), (40, 28), (35, 29), (30, 26), (42, 23)):   # деревья на площади
        P.tree(lv, x, y, 475 + (x + y) % 2)
    # клумбы, живая изгородь и скамейки
    P.flowerbed(lv, 22, 18, 3, 2)
    P.flowerbed(lv, 31, 18, 3, 2)
    for x0, x1 in ((18, 25), (30, 45)):
        P.hedge(lv, x0, 21, x1 - x0 + 1)
    for x, y in ((20, 26), (43, 26), (21, 30), (38, 30)):
        P.bench(lv, x, y)
    # машины
    b.car(lv, 5, 14, "gray")
    b.car(lv, 14, 10, "orange", True)
    b.car(lv, 36, 14, "green")                              # машина детектива
    b.car(lv, 52, 10, "gray", True)
    b.car(lv, 58, 14, "orange")
    if night:                                               # укрытия на площади для слежки
        for x, y in ((24, 27), (33, 27), (38, 23), (26, 30)):
            lv.put(285, x, y, solid=True)
        lv.weather = Weather(0.8, 0.35, True)
        lv.start = (18, 28)
    else:
        if cast:
            cast(lv)
        else:
            npc(lv, "donovan", 29, 8)
            npc(lv, "maggie", 24, 25)
            npc(lv, "graves", 12, 8)
            npc(lv, "crow", 40, 24)
        lv.add(Spot("сесть в свою машину", "travel", (37, 15)))   # ночью улица - только для слежки
        lv.weather = Weather(0.3, 0.18)
        lv.start = (28, 16)
    lv.render()
    return lv


def build_station():
    lv = b.room("Полицейский участок", 24, 14, 11, "street", (30, 7))
    b.counter(lv, 4, 2, 6)                                  # шкафы вдоль стены
    lv.row([351, 352, 353], 14, 2, "i")
    lv.block(14, 2, 3, 1)
    for x, t in ((11, 18), (19, 340), (20, 341), (2, 16), (21, 17)):
        lv.put(t, x, 2, "i")
    for x in (3, 9, 15):                                    # столы со стульями
        b.table(lv, x, 6)
        b.chair(lv, x + 1, 5, "u")
        b.chair(lv, x + 1, 7, "d")
    lv.add(Spot("картотека", "records", (6, 3)))
    npc(lv, "holloway", 12, 9)
    npc(lv, "shirley", 4, 9)
    npc(lv, "woods", 19, 9)
    npc(lv, "arthur", 21, 11)
    lv.render()
    return lv


def build_cafe():
    lv = b.room("Кофейня «Бин»", 18, 12, 8, "street", (47, 7), tint=(26, 16, 8, 50))
    b.counter(lv, 5, 2, 8)
    lv.put(16, 2, 2, "i")
    lv.put(17, 15, 2, "i")
    for x, y in ((3, 6), (13, 6), (3, 9), (13, 9)):          # овальные столы со стульями
        b.round_table(lv, x, y)
        b.chair(lv, x - 1, y, "r")
        b.chair(lv, x + 2, y, "l")
    npc(lv, "hank", 8, 4)
    npc(lv, "barrow", 11, 4)
    lv.render()
    return lv


BUILDERS = {"street": build_street, "street_night": lambda: build_street(True), "station": build_station,
            "cafe": build_cafe}
