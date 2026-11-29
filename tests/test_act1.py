# Проверка акта I: допросы решаемы, слежки проходимы, ночной осмотр, концовки.
from collections import deque

import _setup  # noqa: F401  (пути, без окна и звука)
import pygame

from core.game import Game

Game.with_tip = lambda self, tid, scene: scene  # памятки проверяет test_help.py
from content.act1.clues import CLUES
from content.act1.objects import OBJECTS
from content.act1.people import NPCS
from content.act1.places import PLACES
from content.act1.records import REQUESTS
from content.act1.witnesses import DUELS
from settings import TILE
from systems import deduction as D
from systems import tail as T
from systems.dialogue import Conversation
from systems.state import GameState
from world.registry import BUILDERS, SPAWNS

g = Game()
S = g.screen


class K(dict):
    def __missing__(self, k):
        return False


keys = K()
pygame.key.get_pressed = lambda: keys


def frames(n, dt=1 / 60):
    for _ in range(n):
        g.update(dt)
        g.draw()


def shot(n):
    frames(1)  # снимки экрана в тестах не нужны


def feet(c, r):
    pr = pygame.Rect(0, 0, 20, 12)
    pr.midbottom = (c * TILE + 16, r * TILE + TILE - 2)
    return pr


bad = 0


def check(cond, msg):
    global bad
    if not cond:
        bad += 1
        print("FAIL:", msg)


# 1. карты
for key in BUILDERS:
    g.levels.pop(key, None)
    g.load_level(key)
    lv = g.level
    solids = g.solids()
    start = SPAWNS.get(key, lv.start)
    check(not any(feet(*start).colliderect(s) for s in lv.solids), f"{key}: старт в стене")
    seen, q = {start}, deque([start])
    while q:
        c, r = q.popleft()
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c + dc, r + dr)
            if (
                0 <= n[0] < lv.w
                and 0 <= n[1] < lv.h
                and n not in seen
                and not any(feet(*n).colliderect(s) for s in solids)
            ):
                seen.add(n)
                q.append(n)
    for e in lv.entities:
        if not getattr(e, "interactive", True):
            continue
        ok = any(pygame.Vector2(c * TILE + 16, r * TILE + TILE - 2).distance_to(e.pos) < 50 for c, r in seen)
        check(ok, f"{key}: {getattr(e, 'id', e.label)} недостижим")
    for rect, tgt, sp in lv.doors:
        t = rect.x // TILE, rect.y // TILE
        check(any(x in seen for x in (t, (t[0], t[1] - 1), (t[0], t[1] + 1))), f"{key}: дверь {tgt} недостижима")
    if key == "street_night":
        for case, route in T.ROUTES.items():
            for x, y, *_ in route:
                check((x, y) in seen, f"маршрут {case}: узел {(x, y)} не свободен")
        for x, y, *_ in T.STUDENT_ROUTE + T.STUDENT_EXIT:
            check((x, y) in seen, f"маршрут студентки: {(x, y)}")
    print(key, "ok", len(seen))


# 2. допросы: можно ли получить все ответы за один допрос (при лучших действиях)
def solve(wid):
    w = DUELS[wid]
    st = GameState()
    st.clues = list(CLUES)  # у игрока есть всё нужное для вопросов
    # убираем улики, которые сам допрос выдаёт: проверяем по структуре
    holds = [c for c in CLUES if c in w.get("reacts", {})]
    best = {"n": -1}
    start = (w["trust"], w["stress"], w["turns"], frozenset(), frozenset())
    seen = set()

    def dfs(trust, stress, turns, asked, shown):
        key = (trust, stress, turns, asked, shown)
        if key in seen:
            return
        seen.add(key)
        if len(asked) > best["n"]:
            best["n"] = len(asked)
        if turns <= 0 or stress >= 100 or trust <= 0:
            return

        def cl(v):
            return max(0, min(100, v))

        moves = [
            (cl(trust + w.get("gentle", 14)), cl(stress - 8), asked, shown),
            (cl(trust - 12), cl(stress + w.get("pressure", 18)), asked, shown),
            (cl(trust + 3), cl(stress - 18), asked, shown),
        ]
        for h in holds:
            if h not in shown:
                r = w["reacts"][h]
                moves.append((cl(trust + r.get("trust", 0)), cl(stress + r.get("stress", 0)), asked, shown | {h}))
        for i, t in enumerate(w["topics"]):
            if i in asked:
                continue
            ok = (
                trust >= t.get("trust_min", 0)
                and stress >= t.get("stress_min", 0)
                and stress <= t.get("stress_max", 100)
                and all(c in shown for c in t.get("shown", []))
            )
            if ok:
                moves.append((trust, stress, asked | {i}, shown))
        for tr, sr, a, sh in moves:
            if tr <= 0 or sr >= 100:
                continue
            dfs(tr, sr, turns - 1, a, sh)

    dfs(*start)
    return best["n"], len(w["topics"])


for wid in DUELS:
    n, total = solve(wid)
    check(n == total, f"допрос {wid}: достижимо {n} из {total} вопросов")
    print("допрос", wid, n, "/", total)

# 3. общая разрешимость
st = GameState(28)
for _ in range(12):
    for npc in NPCS.values():
        if npc["id"] in DUELS:
            for i, t in enumerate(DUELS[npc["id"]]["topics"]):
                if st.has(t.get("requires", [])) and (not t.get("shown") or st.has(t["shown"])):
                    if t.get("gives"):
                        st.add_clue(t["gives"])
        else:
            conv = Conversation(npc, st)
            for i in range(len(npc["topics"])):
                conv.ask(i)
    for o in OBJECTS.values():
        if st.has(o["requires"]):
            st.add_clue(o["gives"])
    for q in REQUESTS.values():
        if st.has(q["requires"]):
            for c in q["gives"]:
                st.add_clue(c)
    if st.has(PLACES["tail_franks"]["requires"]):
        st.add_clue("franks_cleared")
    if st.has(PLACES["tail_mitchell"]["requires"]):
        st.add_clue("tail_sling")
        st.add_clue("tail_confront")
    if st.has(PLACES["dorm_night"]["requires"]):
        st.add_clue("watcher")
    from content.act1.links import LINKS as _L

    for (a, b), link in _L.items():
        if a in st.clues and b in st.clues:
            st.add_clue(link["gives"])
miss = set(CLUES) - set(st.clues)
check(not miss, f"недостижимые улики: {miss}")
st.shortlist = ["mitchell"]
check(D.evaluate(st) == "good", "хорошая концовка")
print("доказательства:", D.proofs(st))
placed = {e.id for k in BUILDERS for e in (g.levels.get(k) or BUILDERS[k]()).entities if hasattr(e, "id")}
check(set(NPCS) <= placed, f"нет на картах: {set(NPCS)-placed}")


# 4. слежка ботами
def run_tail(case, bot):
    g.start(1)
    for c in PLACES["tail_" + case]["requires"]:
        g.state.add_clue(c)
    g.travel("tail_" + case)
    frames(80)
    sc = g.scene
    assert type(sc).__name__ == "TailScene", type(sc).__name__
    for step in range(60 * 150):
        if sc.result:
            break
        bot(sc, step)
        g.update(1 / 60)
        g.draw()
        if step in (200,) and case == "mitchell":
            shot("tail_" + case)
    return sc.result, sc


def good_bot(sc, step):
    w = sc.walker if hasattr(sc, "walker") else None
    if not w:
        return
    p = g.player
    # держимся сзади на 5 плиток и чуть в стороне
    back = -w.facing * 5.5 * TILE
    goal = w.pos + back
    p.pos = pygame.Vector2(goal)
    p.rect = pygame.Rect(0, 0, 20, 12)
    p.rect.midbottom = (int(p.pos.x), int(p.pos.y))
    if sc.lure_timer is not None:
        p.pos = w.pos + pygame.Vector2(-60, 4)
        g.scene.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e, scancode=pygame.KSCAN_E, mod=0, unicode=""))


def naive_bot(sc, step):
    w = sc.walker if hasattr(sc, "walker") else None
    if w:
        g.player.pos = w.pos + pygame.Vector2(30, 0)


def lazy_bot(sc, step):
    pass


r, sc = run_tail("franks", good_bot)
print("franks good:", r)
check(r == "meet_seen", f"franks good: {r}")
r, sc = run_tail("franks", naive_bot)
print("franks naive:", r)
check(r == "detected", f"franks naive: {r}")
r, sc = run_tail("franks", lazy_bot)
print("franks lazy:", r)
check(r == "lost", f"franks lazy: {r}")
r, sc = run_tail("mitchell", good_bot)
print("mitchell good:", r, g.state.clues[-2:])
check(r == "intervene" and "tail_sling" in g.state.clues, f"mitchell good: {r}")
frames(100)
r, sc = run_tail("mitchell", naive_bot)
print("mitchell naive:", r, g.state.flags)
check(r == "detected" and "alerted" in g.state.flags, f"mitchell naive: {r}")

# 5. ночной осмотр
g.start(1)
g.state.add_clue("jill")
g.state.add_clue("case_file")
g.travel("dorm_night")
frames(80)
check(g.level_key == "dorm_night" and g.state.battery > 70, "ночной осмотр не стартовал")
pick = [e for e in g.level.entities if hasattr(e, "id") and e.id in ("tip", "plaster", "hairpin", "butts")]
for e in pick:
    g.player.pos = e.pos + pygame.Vector2(0, 20)
    e.interact(g)
check({"scene_tip", "scene_plaster", "scene_hairpin", "scene_butts"} <= set(g.state.clues), "находки")
g.state.battery = 40
w = [e for e in g.level.entities if type(e).__name__ == "Watcher"][0]
g.player.pos = w.pos + pygame.Vector2(100, 0)
frames(5)
check("watcher" in g.state.clues, "силуэт")
g.player.pos = pygame.Vector2(8 * TILE, 15 * TILE)
frames(2)
shot("dark")
g.state.battery = 0
frames(2)
shot("dark_out")
g.travel("street")
frames(80)
shot("street_rain")
print("АКТ I: ошибок", bad)
