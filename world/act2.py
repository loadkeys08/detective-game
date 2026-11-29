# Интерьеры акта II: управление шерифа, пиццерия, дом Кэти, пансион, комната, школа, тюрьма.
import content
from content.act2.people import NPCS
from entities.npc import Npc, Pickup, Spot
from world import builders as b


def npc(lv, npc_id, x, y):
    lv.add(Npc(npc_id, (x, y), NPCS[npc_id]["look"]))


def build_hq():
    lv = b.room("Управление шерифа", 24, 14, 11, "@travel", (0, 0), floor=743, tint=(20, 16, 12, 45))
    b.counter(lv, 4, 2, 6)                                  # картотека
    b.counter(lv, 17, 2, 3)                                 # шкаф вещдоков
    for x, t in ((11, 18), (13, 340), (14, 341), (2, 16), (22, 17)):
        lv.put(t, x, 2, "i")
    for x in (3, 9, 15):                                    # столы со стульями
        b.table(lv, x, 6)
        b.chair(lv, x + 1, 5, "u")
        b.chair(lv, x + 1, 7, "d")
    lv.add(Spot("картотека", "records", (6, 3)))
    lv.add(Spot("доложить результаты главы", "report", (12, 3)))
    if content.act.CHAPTER == 3:
        lv.add(Spot("ходатайство об ордере", "warrant", (21, 3)))
    lv.add(Pickup("cuffs", (18, 3)))
    npc(lv, "ryder", 12, 10)
    npc(lv, "price", 5, 10)
    npc(lv, "karen", 19, 9)
    npc(lv, "harper", 21, 12)
    lv.render()
    return lv


def build_pizza():
    lv = b.room("«Пицца у Бена»", 18, 12, 8, "@travel", (0, 0), floor=746, tint=(30, 18, 8, 55))
    b.counter(lv, 4, 2, 8)
    lv.put(16, 2, 2, "i")
    lv.put(17, 15, 2, "i")
    for x, y in ((3, 6), (7, 6), (11, 6), (3, 9), (12, 9)):
        b.small_table(lv, x, y)
        b.chair(lv, x - 1, y, "r")
        b.chair(lv, x + 1, y, "l")
    npc(lv, "ben", 8, 4)
    npc(lv, "donna", 5, 8)
    npc(lv, "tommy", 14, 8)
    lv.render()
    return lv


def build_kathy():
    lv = b.room("Дом Кэти Ландри", 16, 12, 7, "@travel", (0, 0), floor=706, tint=(26, 18, 10, 60))
    b.counter(lv, 3, 2, 3)
    b.counter(lv, 11, 2, 3)
    for x, t in ((7, 18), (9, 340), (10, 341), (1, 16), (14, 17)):
        lv.put(t, x, 2, "i")
    b.table(lv, 5, 6)
    b.chair(lv, 6, 5, "u")
    b.chair(lv, 6, 7, "d")
    npc(lv, "kathy", 9, 8)
    npc(lv, "kmom", 12, 5)
    lv.render()
    return lv


def build_house():
    lv = b.room("Пансион миссис Грейнджер", 16, 12, 7, "@travel", (0, 0), floor=744, tint=(26, 18, 10, 55))
    b.counter(lv, 2, 2, 3)
    b.counter(lv, 11, 2, 3)
    for x, t in ((6, 340), (7, 341), (9, 18), (15, 16)):
        lv.put(t, x, 2, "i")
    b.table(lv, 6, 6)
    b.chair(lv, 7, 5, "u")
    b.chair(lv, 7, 7, "d")
    npc(lv, "grange", 9, 8)
    lv.render()
    return lv


def build_room():
    lv = b.room("Комната Митчелла", 14, 10, 6, "@travel", (0, 0), floor=744, tint=(20, 14, 10, 70))
    b.counter(lv, 2, 2, 3)
    b.counter(lv, 9, 2, 3)
    lv.put(18, 6, 2, "i")
    b.table(lv, 5, 5)
    b.chair(lv, 6, 4, "u")
    b.chair(lv, 6, 6, "d")
    lv.add(Pickup("map", (3, 2), prop="map"))               # на комоде
    lv.add(Pickup("receipts", (10, 2), prop="papers"))      # на шкафу
    lv.add(Pickup("brochure", (5, 5), prop="booklet"))      # на столе
    lv.add(Pickup("second_key", (7, 5), prop="key"))
    lv.render()
    return lv


def build_school():
    lv = b.room("Школа Ривервью, зал", 20, 14, 9, "@travel", (0, 0), floor=745, tint=(22, 16, 22, 55))
    b.counter(lv, 4, 2, 3)                                  # декорации сцены
    b.counter(lv, 12, 2, 3)
    for x, t in ((9, 340), (10, 341), (2, 16), (17, 17)):
        lv.put(t, x, 2, "i")
    for y in (7, 9):                                        # ряды кресел
        for x in (3, 4, 5, 7, 8, 9, 11, 12, 13, 15, 16):
            if y == 7 or x not in (8,):
                lv.put(55, x, y, "i", solid=True)
    npc(lv, "lowell", 9, 4)
    npc(lv, "tim", 4, 11)
    npc(lv, "coal", 16, 11)
    lv.render()
    return lv


def build_jail():
    lv = b.room("Окружная тюрьма", 20, 12, 9, "@travel", (0, 0), floor=740, wall=(189, 190), tint=(16, 18, 26, 70))
    b.counter(lv, 3, 2, 3)
    lv.put(16, 15, 2, "i")
    b.table(lv, 8, 5, 4)
    b.chair(lv, 9, 4, "u")
    b.chair(lv, 10, 6, "d")
    lv.add(Spot("окно опознания", "lineup", (16, 4)))
    lv.add(Spot("доложить итог", "report", (7, 3)))
    npc(lv, "mitch_jail", 9, 3)
    npc(lv, "jailer", 4, 8)
    npc(lv, "kathy_j", 15, 7)
    lv.render()
    return lv


BUILDERS = {"hq": build_hq, "pizza": build_pizza, "kathy": build_kathy, "house": build_house, "room": build_room,
            "school": build_school, "jail": build_jail}
