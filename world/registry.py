# Все карты игры и места появления после поездки на машине.
from world import act1, places

BUILDERS = {**act1.BUILDERS, **places.BUILDERS}
SPAWNS = {"street": (37, 16), "street_night": (18, 28), "lake": places.CAR_SPAWN["lake"],
          "dorm": places.CAR_SPAWN["dorm"], "dorm_night": places.CAR_SPAWN["dorm"],
          "clinic": places.CAR_SPAWN["clinic"], "apartment": places.CAR_SPAWN["apartment"]}
