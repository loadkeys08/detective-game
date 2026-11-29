# Проверка содержимого: пары улик, id улик в коде, блокнот после ареста.
import glob
import json
import re
import sys

import _setup  # noqa: F401  (пути, без окна и звука)
import pygame

import content
from systems import links
from systems.state import GameState

errors = 0


def check(cond, msg):
    global errors
    if not cond:
        errors += 1
        print("FAIL:", msg)


# 1. Пары улик: каждая даёт свой вывод, повтор и обратный порядок ничего не дают
for act in (0, 1, 2, 3):
    content.select(act)
    st = GameState()
    for (a, b), v in links.table().items():
        st.add_clue(a)
        st.add_clue(b)
        got, _ = links.try_link(st, a, b)
        check(got == v["gives"], f"акт {act}: пара {a} + {b}")
        check(links.try_link(st, b, a)[0] is None, f"акт {act}: повтор пары {a} + {b}")
    st.linked = json.loads(json.dumps(st.linked))          # как после сохранения
    links.known(st)
    links.pending(st)

# 2. Все id улик, которые выдаются или требуются в коде, описаны в своём акте
PREFIX = {0: ("t_",), 1: ("a1_",), 2: ("u_", "j_", "s_"), 3: ("u3_",)}
for act in (0, 1, 2, 3):
    content.select(act)
    known = content.act.CLUES
    files = glob.glob(f"content/act{act}/*.py")
    files += ["core/act2.py", "core/game.py", "systems/case2.py", "systems/case3.py"]
    for f in files:
        src = open(f, encoding="utf-8").read()
        ids = set(re.findall(r'add_clue\(\s*"([a-z0-9_]+)"', src))
        for m in re.finditer(r'(?:gives|requires|shown|appear|grant)\s*=\s*(\[[^\]]*\]|"[a-z0-9_]+")', src):
            ids |= set(re.findall(r'"([a-z0-9_]+)"', m.group(1)))
        for cid in sorted(ids):
            if cid.startswith(PREFIX[act]) and cid not in known and not (act == 2 and cid == "a1_file"):
                check(False, f"акт {act}: в {f} нет улики {cid}")

# 3. Блокнот после ареста (раньше падал на неописанной улике)
pygame.init()
screen = pygame.display.set_mode((1280, 720))
from core.game import Game  # noqa: E402
from scenes.notebook import NotebookScene  # noqa: E402

content.select(2)
g = Game()
g.state.add_clue("u_arrest")
NotebookScene(g).draw(screen)

print("СОДЕРЖИМОЕ: ошибок", errors)
sys.exit(1 if errors else 0)
