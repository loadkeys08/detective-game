# Акт I целиком: всё, что движок берёт из content.act.
from content.act1.clues import CLUES  # noqa: F401
from content.act1.endings import ENDINGS, PROOFS, STRONG  # noqa: F401
from content.act1.leads import ADVISOR, GOAL_IDLE, LEADS  # noqa: F401
from content.act1.links import LINKS  # noqa: F401
from content.act1.news import NEWS  # noqa: F401
from content.act1.objects import OBJECTS  # noqa: F401
from content.act1.people import NPCS  # noqa: F401
from content.act1.places import ORDER, PLACES  # noqa: F401
from content.act1.records import REQUESTS  # noqa: F401
from content.act1.story import INTRO, SUBTITLE  # noqa: F401
from content.act1.tails import TAILS, on_tail  # noqa: F401
from content.act1.witnesses import DUELS  # noqa: F401
from scenes.board import BoardScene  # noqa: F401
from systems.deduction import evaluate, report  # noqa: F401
from world.registry import BUILDERS, SPAWNS  # noqa: F401

FIRST = "street"        # первая карта акта
HOME = "street"         # куда возвращает после слежки
