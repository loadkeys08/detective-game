# Улицы и дороги акта II: каньон, торговый центр, школьная парковка, юрфак, заправка, шоссе.
from content.act2.people import NPCS
from engine.weather import Weather
from entities.npc import Npc, Pickup, Spot
from world import builders as b
from world import props as P
from world import terrain as T
from world.level import Level


def npc(lv, npc_id, x, y):
    lv.add(Npc(npc_id, (x, y), NPCS[npc_id]["look"]))


def trees(lv, coords, base=438):
    for x, y in coords:
        P.tree(lv, x, y, base + (x * 7 + y) % 2)


def build_canyon(dusk=False):
    tint = (34, 24, 50, 160) if dusk else (14, 20, 34, 55)
    lv = Level("Каньон Эхо, сумерки" if dusk else "Каньон Эхо", 48, 30, 888, tint=tint)
    T.grass(lv)
    T.patch(lv, [(0, 15, 12, 3), (10, 14, 8, 3), (16, 13, 10, 3), (24, 14, 8, 3),   # дорога вьётся по дну
                 (30, 15, 18, 3), (32, 11, 14, 9)])                          # и выходит на площадку
    P.edge(lv)
    P.forest(lv, 0, 0, 48, 10, 0.42, 5, (401, 403, 404))    # склоны каньона: густой ельник
    P.forest(lv, 0, 21, 48, 9, 0.42, 6, (401, 403, 404), skip=(30, 10, 18, 12))
    for x, y in ((9, 12), (26, 19), (35, 23), (40, 9), (18, 19), (6, 19), (21, 11), (29, 9)):
        lv.put(493, x, y, solid=True)                       # валуны у дороги
    P.tape(lv, 32, 10, 14, 11)                              # оцепление места находки
    for x, y in ((32, 13), (32, 18), (45, 13), (45, 18)):
        P.cone(lv, x, y)
    if dusk:
        lv.dark = 175
        lv.weather = Weather(0.0, 0.5)
        for oid, x, y in (("tire", 17, 16), ("gauze", 37, 12), ("receipt", 25, 17), ("scarf", 42, 19)):
            lv.add(Pickup(oid, (x, y), glint=True))
    else:
        npc(lv, "abe", 9, 17)
        npc(lv, "dave", 36, 14)
        lv.weather = Weather(0.0, 0.3)
    lv.start = b.my_car(lv, 2, 13)                          # машина детектива у въезда в каньон
    lv.render()
    return lv


def build_mall(night=False):
    tint = (4, 6, 22, 165) if night else (14, 18, 30, 40)
    lv = Level("Фэшн-Плейс, парковка ночью" if night else "Торговый центр Фэшн-Плейс", 56, 32, 714, tint=tint)
    lv.fill(0, 0, 56, 32, 714)
    lv.fill(0, 7, 56, 2, [703, 704, 705])                   # тротуар у входа
    lv.fill(0, 28, 56, 4, [888, 889])
    b.building(lv, 4, 2, 14, "gray", "orange")              # здание ТЦ
    b.building(lv, 20, 2, 16, "sand", "green")
    b.building(lv, 38, 2, 14, "red", "orange")
    for x in (18, 36):                                      # проходы между корпусами
        lv.fill(x, 2, 2, 5, [703, 704, 705])
        lv.block(x, 2, 2, 5)
    P.stripes(lv, 3, 10, 48, 6, 4)                          # места на парковке
    P.stripes(lv, 3, 19, 48, 6, 4)
    for x, y, c, f in ((6, 12, "gray", False), (14, 12, "orange", True), (22, 14, "green", False),
                       (36, 12, "gray", True), (44, 15, "orange", False), (9, 21, "green", True),
                       (30, 22, "gray", False), (42, 21, "orange", True), (18, 23, "gray", False),
                       (50, 24, "green", False)):
        b.car(lv, x, y, c, f)
    for x in (10, 22, 34, 46):
        P.lamp(lv, x, 9)
        P.lamp(lv, x, 17)
    P.edge(lv)
    trees(lv, [(4, 29), (14, 30), (26, 30), (38, 30), (48, 30)], 475)
    if night:
        lv.dark = 175
        lv.weather = Weather(0.5, 0.25)
        for oid, x, y in (("badge", 27, 8), ("matches", 29, 20)):
            lv.add(Pickup(oid, (x, y), glint=True))
    else:
        npc(lv, "folk", 20, 8)
        npc(lv, "wells", 32, 19)
        lv.weather = Weather(0.0, 0.15)
    lv.start = b.my_car(lv, 27, 26)
    lv.render()
    return lv


def build_school_night():
    lv = Level("Школьная парковка ночью", 44, 26, 888, tint=(4, 6, 22, 170))
    lv.fill(0, 0, 44, 26, [888, 889])
    lv.fill(6, 9, 32, 12, 714)                              # задняя парковка
    lv.fill(0, 7, 44, 2, [703, 704, 705])
    b.building(lv, 4, 2, 36, "sand", "green")
    P.stripes(lv, 8, 10, 28, 4, 4)
    for x, y, c, f in ((10, 15, "gray", False), (24, 17, "green", True), (32, 13, "orange", False)):
        b.car(lv, x, y, c, f)
    for x in (8, 20, 30):
        P.lamp(lv, x, 8)
    P.edge(lv)
    trees(lv, [(3, 14), (4, 22), (12, 23), (22, 23), (34, 23), (40, 15), (40, 21), (3, 10)])
    lv.dark = 175
    lv.weather = Weather(0.3, 0.3)
    for oid, x, y in (("key", 4, 16), ("oil", 22, 19), ("ribbon", 15, 10)):
        lv.add(Pickup(oid, (x, y), glint=True))
    lv.start = b.my_car(lv, 20, 20)
    lv.render()
    return lv


def build_law(night=False):
    tint = (4, 6, 22, 165) if night else (12, 16, 30, 50)
    lv = Level("Юрфак, ночь" if night else "Юридический факультет", 56, 34, 888, tint=tint)
    lv.fill(0, 0, 56, 34, [888, 889])
    lv.fill(0, 7, 56, 2, [703, 704, 705])
    lv.fill(2, 9, 28, 18, [706, 707, 708])                  # площадь перед корпусом
    lv.fill(32, 9, 22, 19, 714)                             # парковка преподавателей
    b.building(lv, 4, 2, 14, "gray", "orange")
    b.building(lv, 22, 2, 10, "sand", "green")
    b.building(lv, 36, 2, 14, "red", "green")
    for x in (18, 32):                                      # проходы между корпусами
        lv.fill(x, 2, 4, 5, [703, 704, 705])
        lv.block(x, 2, 4, 5)
    for x, y, c, f in ((34, 14, "orange", False), (40, 14, "green", False), (48, 14, "gray", True),
                       (34, 26, "gray", False), (51, 27, "orange", True), (46, 25, "gray", False)):
        b.car(lv, x, y, c, f)
    for x in (6, 14, 22, 30):
        P.lamp(lv, x, 8)
    for x in (35, 45):
        P.lamp(lv, x, 10)
    P.stripes(lv, 33, 20, 20, 7, 4)
    P.edge(lv)
    trees(lv, [(4, 14), (9, 21), (12, 12), (18, 24), (22, 12), (26, 22), (4, 30), (14, 30), (24, 30), (36, 31),
               (46, 31), (53, 20), (28, 15)], 475)
    P.bench(lv, 8, 17)
    P.bench(lv, 16, 18)
    P.bench(lv, 24, 12)
    if night:
        lv.weather = Weather(0.35, 0.25)
        lv.start = (4, 12)                                  # слежка: выход даёт сама сцена
    else:
        npc(lv, "paul", 15, 14)
        npc(lv, "becker", 20, 9)
        lv.weather = Weather(0.0, 0.1)
        lv.start = b.my_car(lv, 10, 11)
    lv.render()
    return lv


def build_gas():
    lv = Level("Заправка в Лейтоне", 40, 24, 888, tint=(14, 18, 30, 50))
    lv.fill(0, 0, 40, 24, [888, 889])
    lv.fill(0, 17, 40, 4, 714)                              # шоссе
    lv.fill(0, 19, 40, 1, 716)
    lv.fill(4, 8, 28, 9, 714)                               # площадка заправки
    lv.fill(0, 6, 40, 2, [703, 704, 705])
    b.building(lv, 5, 2, 12, "sand", "orange")
    for x in (10, 14, 20, 24):                              # колонки
        lv.put(550, x, 12, solid=True)
    P.stripes(lv, 4, 13, 28, 3, 7)
    b.car(lv, 12, 15, "gray", False)
    P.edge(lv)
    trees(lv, [(35, 10), (36, 14), (3, 22), (33, 22), (30, 4)])
    for x in (8, 28):
        P.lamp(lv, x, 9)
    npc(lv, "lou", 16, 11)
    lv.add(Pickup("gaslog", (9, 8)))
    lv.weather = Weather(0.0, 0.1)
    lv.start = b.my_car(lv, 4, 16)
    lv.render()
    return lv


def build_highway():
    lv = Level("Ночное шоссе у Грэнджера", 48, 20, 888, tint=(4, 6, 22, 150))
    lv.fill(0, 0, 48, 20, [888, 889])
    lv.fill(0, 6, 48, 7, 714)
    lv.fill(0, 9, 48, 1, 716)
    lv.fill(0, 5, 48, 1, [892, 893])
    lv.fill(0, 13, 48, 1, [892, 893])
    b.car(lv, 12, 8, "green", False)                        # патрульная машина
    b.car(lv, 24, 8, "gray", False)                         # светлый «Жук»
    for x in (6, 18, 34, 42):
        P.lamp(lv, x, 14)
    P.edge(lv)
    trees(lv, [(4, 17), (14, 17), (28, 17), (40, 17), (8, 3), (22, 3), (36, 3), (44, 3)])
    npc(lv, "harper2", 15, 9)
    npc(lv, "mitch_stop", 27, 9)
    lv.add(Pickup("window", (25, 10)))
    lv.add(Spot("осмотреть машину", "search", (22, 10)))
    lv.add(Spot("арестовать", "arrest", (17, 10)))
    lv.add(Spot("уехать с Харпером", "travel", (13, 9)))
    lv.weather = Weather(0.2, 0.35)
    lv.start = (4, 10)
    lv.render()
    return lv


BUILDERS = {"canyon": build_canyon, "canyon_dusk": lambda: build_canyon(True), "mall": build_mall,
            "mall_night": lambda: build_mall(True), "school_night": build_school_night, "law": build_law,
            "law_night": lambda: build_law(True), "gas": build_gas, "highway": build_highway}
