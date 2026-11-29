# Карты учебного дела: улица и участок (как в акте I), дом Окли, ночная стоянка у кинотеатра.
from content.act0.data import NPCS
from engine.weather import Weather
from entities.npc import Npc, Pickup, Spot
from world import act1
from world import builders as b
from world import props as P
from world.level import Level


def npc(lv, npc_id, x, y):
    lv.add(Npc(npc_id, (x, y), NPCS[npc_id]["look"]))


def street_cast(lv):
    npc(lv, "pike", 12, 8)                     # у киоска напротив


def build_station():
    lv = b.room("Полицейский участок", 24, 14, 11, "street", (30, 7))
    b.counter(lv, 4, 2, 6)
    lv.row([351, 352, 353], 14, 2, "i")
    lv.block(14, 2, 3, 1)
    for x, t in ((11, 18), (19, 340), (20, 341), (2, 16), (21, 17)):
        lv.put(t, x, 2, "i")
    for x in (3, 9, 15):
        b.table(lv, x, 6)
        b.chair(lv, x + 1, 5, "u")
        b.chair(lv, x + 1, 7, "d")
    lv.add(Spot("картотека", "records", (6, 3)))
    npc(lv, "holloway", 12, 9)
    npc(lv, "oakley", 17, 9)
    lv.render()
    return lv


def build_cafe():
    lv = b.room("Кофейня «Бин»", 18, 12, 8, "street", (47, 7), tint=(26, 16, 8, 50))
    b.counter(lv, 5, 2, 8)
    lv.put(16, 2, 2, "i")
    lv.put(17, 15, 2, "i")
    for x, y in ((3, 6), (13, 6), (3, 9), (13, 9)):
        b.round_table(lv, x, y)
        b.chair(lv, x - 1, y, "r")
        b.chair(lv, x + 2, y, "l")
    npc(lv, "mary", 9, 4)
    lv.render()
    return lv


def build_oakley():
    lv = b.room("Дом мистера Окли", 16, 12, 7, "@travel", (0, 0), tint=(26, 18, 10, 55))
    b.counter(lv, 9, 2, 5)                       # кухонные шкафы
    for x, t in ((3, 18), (5, 340), (6, 341), (1, 16), (14, 17)):
        lv.put(t, x, 2, "i")
    b.table(lv, 9, 6)
    b.chair(lv, 10, 5, "u")
    b.chair(lv, 10, 7, "d")
    lv.add(Pickup("hook", (2, 9)))               # крючок для ключей у входной двери
    lv.put(351, 2, 9, "i")
    npc(lv, "kevin", 5, 6)
    lv.start = (7, 10)
    lv.render()
    return lv


def build_lot_night():
    lv = Level("Стоянка у «Нептуна», ночь", 40, 24, 714, tint=(4, 6, 22, 168))
    lv.fill(0, 0, 40, 24, 714)
    lv.fill(0, 7, 40, 2, [703, 704, 705])        # тротуар у кинотеатра
    lv.fill(0, 21, 40, 3, [888, 889])
    b.building(lv, 4, 2, 14, "red", "orange")    # кинотеатр «Нептун»
    b.building(lv, 20, 2, 16, "gray", "green")
    lv.fill(18, 2, 2, 5, [703, 704, 705])
    lv.block(18, 2, 2, 5)
    P.stripes(lv, 3, 11, 32, 6, 4)
    for x, y, c, f in ((6, 13, "gray", False), (14, 15, "orange", True), (30, 13, "green", False)):
        b.car(lv, x, y, c, f)
    for x in (8, 20, 32):
        P.lamp(lv, x, 9)
    P.edge(lv)
    lv.dark = 175
    lv.weather = Weather(0.55, 0.28)
    for oid, x, y in (("ticket", 23, 10), ("keyring", 25, 17), ("wrapper", 10, 9)):
        lv.add(Pickup(oid, (x, y), glint=True))
    lv.start = b.my_car(lv, 19, 18)
    lv.render()
    return lv


BUILDERS = {"street": lambda: act1.build_street(False, street_cast),
            "street_night": lambda: act1.build_street(True),
            "station": build_station, "cafe": build_cafe, "oakley": build_oakley, "lot_night": build_lot_night}
SPAWNS = {"street": (37, 16), "street_night": (18, 28), "oakley": (7, 10)}
