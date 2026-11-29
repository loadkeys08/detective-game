# Акт II целиком: всё, что движок берёт из content.act.
from content.act2.chapters import CHAPTERS, chapter_result  # noqa: F401
from content.act2.clues import CLUES  # noqa: F401
from content.act2.endings import ENDINGS, PROOFS, STRONG  # noqa: F401
from content.act2.leads import ADVISOR, GOAL_IDLE, LEADS  # noqa: F401
from content.act2.links import LINKS  # noqa: F401
from content.act2.news import NEWS  # noqa: F401
from content.act2.objects import OBJECTS  # noqa: F401
from content.act2.people import NPCS  # noqa: F401
from content.act2.places import ORDER, PLACES  # noqa: F401
from content.act2.records import REQUESTS  # noqa: F401
from content.act2.story import INTRO, SUBTITLE  # noqa: F401
from content.act2.tails import TAILS, on_tail  # noqa: F401
from content.act2.witnesses import DUELS  # noqa: F401
from scenes.board2 import BoardScene  # noqa: F401
from systems.case2 import evaluate, report  # noqa: F401
from world.registry2 import BUILDERS, SPAWNS  # noqa: F401

FIRST = "hq"
HOME = "hq"
CHAPTER = 1
