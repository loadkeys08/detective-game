# Акт III целиком: всё, что движок берёт из content.act.
from content.act3.chapters import CHAPTERS, chapter_result  # noqa: F401
from content.act3.clues import CLUES  # noqa: F401
from content.act3.court import SESSIONS as COURT  # noqa: F401
from content.act3.endings import ENDINGS, PROOFS, STRONG  # noqa: F401
from content.act3.leads import ADVISOR, GOAL_IDLE, LEADS  # noqa: F401
from content.act3.ledger import CHARGES as LEDGER  # noqa: F401
from content.act3.links import LINKS  # noqa: F401
from content.act3.manhunt import PATH as HUNT_PATH  # noqa: F401
from content.act3.manhunt import REPORTS as HUNT_REPORTS  # noqa: F401
from content.act3.manhunt import SECTORS as HUNT_SECTORS  # noqa: F401
from content.act3.news import NEWS  # noqa: F401
from content.act3.objects import OBJECTS  # noqa: F401
from content.act3.people import NPCS  # noqa: F401
from content.act3.places import ORDER, PLACES  # noqa: F401
from content.act3.records import REQUESTS  # noqa: F401
from content.act3.story import INTRO, SUBTITLE  # noqa: F401
from content.act3.witnesses import DUELS  # noqa: F401
from scenes.board3 import BoardScene  # noqa: F401
from systems.case3 import evaluate, report  # noqa: F401
from world.registry3 import BUILDERS, SPAWNS  # noqa: F401

TAILS = {}
FIRST = "hq3"
HOME = "hq3"
CHAPTER = 1


def on_tail(game, case, result, observed):      # в акте III слежки нет
    game.back_street()
