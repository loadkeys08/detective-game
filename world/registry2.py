# Все карты акта II и места появления после поездки.
from world import act2, act2b

BUILDERS = {**act2.BUILDERS, **act2b.BUILDERS}
# Точку появления задаёт сама карта (lv.start). Здесь только исключения.
SPAWNS = {"hq": (11, 12), "pizza": (8, 10), "kathy": (7, 10), "house": (7, 10), "room": (6, 8),
          "school": (9, 12), "jail": (9, 10)}
