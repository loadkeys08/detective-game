# Карты акта III: округ Питкин, гостиница Сильвер-Крик, перевал, суд, тюрьма, горы.
from content.act3.people import NPCS
from engine.weather import Weather
from entities.npc import Npc, Pickup, Spot
from world import builders as b
from world import props as P
from world import terrain as T
from world.level import Level


def npc(lv, npc_id, x, y):
    lv.add(Npc(npc_id, (x, y), NPCS[npc_id]["look"]))


def build_hq3():
    lv = b.room("Управление шерифа округа Питкин", 24, 14, 11, "@travel", (0, 0), floor=743,
                tint=(20, 16, 12, 55))
    b.counter(lv, 2, 2, 4)
    b.counter(lv, 18, 2, 4)
    for x, t in ((8, 18), (10, 340), (11, 341), (14, 16), (16, 17)):
        lv.put(t, x, 2, "i")
    for x in (3, 10, 17):
        b.table(lv, x, 6)
        b.chair(lv, x + 1, 5, "u")
        b.chair(lv, x + 1, 7, "d")
    lv.add(Spot("картотека", "records", (7, 3)))
    lv.add(Spot("доложить результаты главы", "report", (12, 3)))
    import content
    if content.act.CHAPTER == 1:
        lv.add(Spot("разобрать выписку по карточке", "ledger", (16, 3)))
    if content.act.CHAPTER == 3:
        lv.add(Spot("штаб поиска", "manhunt", (16, 3)))
    npc(lv, "wallis", 12, 10)
    npc(lv, "dep3", 5, 10)
    npc(lv, "clerk3", 19, 9)
    lv.render()
    return lv


def build_lodge():
    lv = b.room("Гостиница «Сильвер-Лодж»", 26, 15, 12, "@travel", (0, 0), floor=744,
                tint=(26, 20, 14, 60))
    b.counter(lv, 2, 2, 5)                                  # стойка регистрации
    b.counter(lv, 18, 2, 6)                                 # барная стойка
    for x, t in ((9, 18), (11, 340), (12, 341), (15, 16), (8, 17)):
        lv.put(t, x, 2, "i")
    for x in (4, 11):
        b.round_table(lv, x, 7)
        b.chair(lv, x - 1, 7, "r")
        b.chair(lv, x + 2, 7, "l")
    for x in (19, 22):
        b.chair(lv, x, 4, "u")
    npc(lv, "desk3", 4, 4)
    npc(lv, "gus", 21, 4)
    npc(lv, "ruth", 15, 10)
    lv.render()
    return lv


def build_lodge_night():
    lv = Level("Служебный двор гостиницы", 40, 26, 888, tint=(6, 8, 26, 170))
    T.grass(lv)
    lv.fill(0, 7, 40, 2, [703, 704, 705])                   # тротуар вдоль стены
    lv.fill(2, 9, 34, 11, 714)                              # асфальт служебного двора
    T.patch(lv, [(16, 20, 6, 6)])                           # съезд к дороге, укатанный до земли
    b.backwall(lv, 2, 2, 34, "sand")                        # задняя стена гостиницы
    lv.put(982, 12, 6)                                      # служебная дверь
    P.stripes(lv, 4, 11, 30, 6, 5)                          # размеченные места под навесом
    for x, y, c, f in ((6, 14, "gray", False), (24, 13, "green", True), (30, 18, "orange", False)):
        b.car(lv, x, y, c, f)
    for x in (8, 20, 32):
        P.lamp(lv, x, 8)
    P.edge(lv)
    P.forest(lv, 0, 21, 15, 5, 0.3, 11, (401, 403))
    P.forest(lv, 24, 21, 16, 5, 0.3, 12, (401, 403))
    lv.dark = 175
    lv.weather = Weather(0.25, 0.45)
    for oid, x, y in (("bucket", 15, 10), ("tracks3", 11, 12), ("key14", 27, 17)):
        lv.add(Pickup(oid, (x, y), glint=True))
    lv.start = b.my_car(lv, 17, 17)
    lv.render()
    return lv


def build_pass():
    lv = Level("Дорога на перевал", 52, 28, 888, tint=(16, 22, 38, 60))
    T.grass(lv)
    T.patch(lv, [(0, 13, 18, 4), (16, 12, 12, 4), (26, 13, 26, 4), (30, 17, 8, 5)])
    P.edge(lv)
    P.forest(lv, 0, 0, 52, 11, 0.45, 21, (401, 403, 404))
    P.forest(lv, 0, 19, 52, 9, 0.4, 22, (401, 403, 404), skip=(28, 17, 12, 8))
    for x, y in ((8, 11), (22, 19), (36, 22), (44, 11), (14, 18), (48, 19)):
        lv.put(493, x, y, solid=True)
    P.tape(lv, 30, 16, 10, 7)
    for x, y in ((30, 18), (30, 21), (39, 18), (39, 21)):
        P.cone(lv, x, y)
    lv.add(Pickup("cast3", (34, 19), glint=True))
    npc(lv, "ranger", 20, 15)
    lv.weather = Weather(0.0, 0.35)
    lv.start = b.my_car(lv, 2, 11)
    lv.render()
    return lv


def build_court():
    lv = b.room("Окружной суд, зал заседаний", 24, 15, 11, "@travel", (0, 0), floor=745,
                tint=(22, 18, 24, 60))
    b.counter(lv, 9, 2, 6)                                  # судейский стол
    for x, t in ((4, 16), (6, 18), (18, 17), (20, 16)):
        lv.put(t, x, 2, "i")
    for x in (3, 16):                                       # столы сторон
        b.table(lv, x, 6)
        b.chair(lv, x + 1, 5, "u")
        b.chair(lv, x + 1, 7, "d")
    for x in range(2, 22):                                  # барьер перед публикой
        lv.put(538 + x % 2, x, 9)
    lv.block(2, 9, 9, 1)
    lv.block(13, 9, 9, 1)
    for y in (11, 13):                                      # скамьи для публики
        for x in (4, 8, 14, 18):
            b.chair(lv, x, y, "u")
    lv.add(Spot("заседание", "court", (12, 4)))
    npc(lv, "donnelly", 20, 10)
    lv.render()
    return lv


def build_library():
    lv = b.room("Юридическая библиотека суда", 20, 13, 9, "@travel", (0, 0), floor=744,
                tint=(24, 20, 12, 65))
    b.counter(lv, 2, 2, 4)
    for x in range(8, 18, 3):                               # стеллажи
        lv.row([351, 352, 353], x, 2, "i")
        lv.block(x, 2, 3, 1)
    for x in (4, 12):
        b.table(lv, x, 6)
        b.chair(lv, x + 1, 5, "u")
        b.chair(lv, x + 1, 7, "d")
    lv.add(Pickup("window3", (17, 4)))
    lv.add(Pickup("shelf3", (3, 3)))
    npc(lv, "libr", 5, 3)
    npc(lv, "janitor3", 16, 10)
    lv.render()
    return lv


def build_jail3():
    lv = b.room("Окружная тюрьма", 20, 12, 9, "@travel", (0, 0), floor=740, wall=(189, 190),
                tint=(10, 12, 20, 80))
    b.counter(lv, 3, 2, 3)
    lv.put(16, 15, 2, "i")
    b.table(lv, 8, 6)
    b.chair(lv, 9, 5, "u")
    b.chair(lv, 9, 7, "d")
    npc(lv, "mitch3", 9, 3)
    npc(lv, "guard3", 4, 8)
    lv.render()
    return lv


def build_ridge():
    lv = Level("Хребет над городом", 48, 28, 888, tint=(18, 24, 42, 70))
    T.grass(lv)
    T.patch(lv, [(0, 19, 14, 4), (12, 17, 10, 3), (20, 14, 10, 3),      # тропа поднимается вправо
                 (28, 11, 12, 3), (36, 8, 12, 3), (4, 22, 12, 5)])      # и площадка штаба внизу
    P.edge(lv)
    P.forest(lv, 0, 0, 48, 8, 0.5, 31, (401, 403, 404), skip=(34, 6, 14, 6))
    P.forest(lv, 0, 8, 20, 10, 0.4, 33, (401, 403, 404), skip=(0, 16, 20, 8))
    P.forest(lv, 22, 17, 26, 11, 0.4, 32, (401, 403, 404))
    for x, y in ((16, 9), (26, 6), (38, 5), (44, 14), (18, 23), (33, 20)):
        lv.put(493, x, y, solid=True)
    P.tape(lv, 4, 21, 12, 6)                                 # оцепление штаба
    for x, y in ((5, 23), (5, 25), (14, 23), (14, 25)):
        P.cone(lv, x, y)
    b.car(lv, 11, 25, "green", True)                         # машины поисковой группы
    lv.add(Spot("штаб поиска", "manhunt", (9, 24)))
    lv.weather = Weather(0.35, 0.4)
    lv.start = b.my_car(lv, 2, 19)
    lv.render()
    return lv


BUILDERS = {"hq3": build_hq3, "lodge": build_lodge, "lodge_night": build_lodge_night,
            "pass": build_pass, "court": build_court, "library": build_library,
            "jail3": build_jail3, "ridge": build_ridge}
