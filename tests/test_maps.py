# Проверка карт всех актов: старт, выход, достижимость людей, предметов и дверей.

from collections import deque

import _setup  # noqa: F401  (пути, без окна и звука)
import pygame

import content
from core.game import Game

Game.with_tip = lambda self, tid, scene: scene  # памятки проверяет test_help.py
from settings import TILE
from systems.state import GameState

TAIL_LEVELS = {"street_night", "law_night", "aspen_night"}  # выход даёт сама сцена слежки
g = Game()
bad = 0


def check(cond, msg):
    global bad
    if not cond:
        bad += 1
        print("FAIL:", msg)


def feet(c, r):
    pr = pygame.Rect(0, 0, 20, 12)
    pr.midbottom = (c * TILE + 16, r * TILE + TILE - 2)
    return pr


def walkable(lv, solids, start):
    seen, q = {start}, deque([start])
    while q:
        c, r = q.popleft()
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c + dc, r + dr)
            if 0 <= n[0] < lv.w and 0 <= n[1] < lv.h and n not in seen:
                if not any(feet(*n).colliderect(s) for s in solids):
                    seen.add(n)
                    q.append(n)
    return seen


def near(seen, pos, dist=50):
    return any(pygame.Vector2(c * TILE + 16, r * TILE + TILE - 2).distance_to(pos) < dist for c, r in seen)


for act in (0, 1, 2, 3):
    try:
        content.select(act)
    except ModuleNotFoundError:
        continue
    A = content.act
    st = GameState(act=act)
    st.carry = dict(a1="good", a2="strong", proofs=[], clues=[], flags=[])
    g.state, g.levels = st, {}
    print(f"--- акт {act} ---")
    for key in A.BUILDERS:
        for chap in (1, 2, 3) if getattr(A, "CHAPTERS", None) else (1,):
            A.CHAPTER = chap
            g.levels.pop(key, None)
            lv = A.BUILDERS[key]()
            solids = list(lv.solids) + [r for r in (e.blocker() for e in lv.entities) if r]
            start = A.SPAWNS.get(key) or lv.start
            check(not any(feet(*start).colliderect(s) for s in lv.solids), f"{key}: старт в стене")
            seen = walkable(lv, solids, start)
            exits = [e for e in lv.entities if getattr(e, "action", None) == "travel"]
            exits += [d for d in lv.doors if d[1] in ("@travel",) or d[1] in A.BUILDERS]
            if key not in TAIL_LEVELS:
                check(exits, f"{key} (гл. {chap}): нет выхода с карты")
            for e in lv.entities:
                if getattr(e, "interactive", True):
                    check(near(seen, e.pos), f"{key} (гл. {chap}): {getattr(e, 'id', e.label)} недостижим")
            for rect, tgt, _ in lv.doors:
                t = (rect.x // TILE, rect.y // TILE)
                check(
                    any(x in seen for x in (t, (t[0], t[1] - 1), (t[0], t[1] + 1))), f"{key}: дверь в {tgt} недостижима"
                )
# 2. С каждой карты можно реально уехать: встать на точку выхода и нажать E
from scenes.play import PlayScene

for act in (0, 1, 2, 3):
    content.select(act)
    A = content.act
    st = GameState(act=act)
    st.carry = dict(a1="good", a2="strong", proofs=[], clues=[], flags=[])
    g.state, g.levels = st, {}
    if getattr(A, "CHAPTERS", None):
        A.CHAPTER = 1
    for key in A.BUILDERS:
        if key in TAIL_LEVELS:
            continue
        g.levels.pop(key, None)
        g.load_level(key, A.SPAWNS.get(key))
        g.scene = PlayScene(g)
        spots = [e for e in g.level.entities if getattr(e, "action", None) == "travel"]
        if spots:  # уличная карта: подходим к машине и жмём E
            g.player.pos = pygame.Vector2(spots[0].pos)
            found = g.scene.nearest()
            check(found is spots[0], f"акт {act}, {key}: у машины не видно действия")
            found.interact(g)
            check(g.scene.__class__.__name__ == "TravelScene", f"акт {act}, {key}: по E у машины не открылась поездка")
            g.scene = PlayScene(g)
        else:  # комната: дверь вниз ведёт к поездке
            doors = [d for d in g.level.doors if d[1] == "@travel" or d[1] in A.BUILDERS]
            check(doors, f"акт {act}, {key}: нет двери наружу")
print("КАРТЫ: ошибок", bad)
