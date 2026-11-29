# Проверка акта II: главы, допросы, ордер, опознание, досмотр, арест, концовки.
import itertools
import os
from collections import deque

import _setup  # noqa: F401  (пути, без окна и звука)
import pygame

from core.game import Game

Game.with_tip = lambda self, tid, scene: scene  # памятки проверяет test_help.py
import content
from settings import TILE
from systems import case2
from systems.dialogue import Conversation
from systems.state import GameState

g = Game()
S = g.screen
content.select(2)
A = content.act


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


def begin(carry="good", chapter=1, diff=1):
    st = GameState(act=2)
    st.diff = diff
    st.carry = dict(a1=carry, proofs=[], clues=[], flags=[])
    g.state, g.levels = st, {}
    g.start_chapter(chapter)
    g.scene.on_done()  # пропускаем заставку
    return st


# 1. карты
for key in A.BUILDERS:
    for chap in ((1, 2, 3) if key == "hq" else (3,)):
        A.CHAPTER = chap
        begin("good", chap)
        g.levels.pop(key, None)
        g.load_level(key)
        lv = g.level
        solids = g.solids()
        start = A.SPAWNS.get(key) or lv.start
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
            check(any(x in seen for x in (t, (t[0], t[1] - 1), (t[0], t[1] + 1))), f"{key}: дверь недостижима")
        if key == "law_night":
            from content.act2.tails import ROUTE, TAILS

            for x, y, *_ in (
                ROUTE
                + TAILS["roseland"]["lure"]["route"]
                + TAILS["roseland"]["lure"]["exit_route"]
                + TAILS["roseland"]["lure"]["walker_exit"]
            ):
                check((x, y) in seen, f"маршрут roseland: узел {(x, y)} не свободен")
        if key == "hq" and chap == 3:
            check(any(getattr(e, "action", "") == "warrant" for e in lv.entities), "нет Spot ордера")
    print(key, "ok", len(seen))


# 2. допросы
def solve(w):
    holds = list(w.get("reacts", {}))
    best = {"n": -1}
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
            if (
                trust >= t.get("trust_min", 0)
                and stress >= t.get("stress_min", 0)
                and stress <= t.get("stress_max", 100)
                and all(c in shown for c in t.get("shown", []))
            ):
                moves.append((trust, stress, asked | {i}, shown))
        for tr, sr, a, sh in moves:
            if tr <= 0 or sr >= 100:
                continue
            dfs(tr, sr, turns - 1, a, sh)

    dfs(w["trust"], w["stress"], w["turns"], frozenset(), frozenset())
    return best["n"], len(w["topics"])


for carry in ("good", "weak", "miss", "empty"):
    begin(carry, 1)  # grant1 меняет реакцию Райдера
    for wid, w in A.DUELS.items():
        n, total = solve(w)
        check(n == total, f"[{carry}] допрос {wid}: {n} из {total}")
        if carry == "good":
            print("допрос", wid, n, "/", total)


# 3. общая разрешимость
def closure(carry="empty"):
    st = begin(carry, 1)
    for _ in range(15):
        for npc in A.NPCS.values():
            if npc["id"] in A.DUELS:
                for i, t in enumerate(A.DUELS[npc["id"]]["topics"]):
                    if st.has(t.get("requires", [])) and (not t.get("shown") or st.has(t["shown"])):
                        if t.get("gives"):
                            st.add_clue(t["gives"])
            else:
                conv = Conversation(npc, st)
                for i in range(len(npc["topics"])):
                    conv.ask(i)
        for o in A.OBJECTS.values():
            if st.has(o["requires"]):
                st.add_clue(o["gives"])
        for q in A.REQUESTS.values():
            if st.has(q["requires"]):
                for c in (q["gives"](st) if callable(q["gives"]) else q["gives"]):
                    st.add_clue(c)
        for c in ("u_nov8", "u_nancy"):
            st.add_clue(c)
        if st.has(A.PLACES["tail_roseland"]["requires"]):
            st.add_clue("u_tail_badge")
            st.add_clue("u_tail_confront")
        # ходатайство
        if "u_warrant" not in st.clues:
            cand = [c for c in st.clues if A.CLUES[c]["kind"] != "hear"]
            for combo in itertools.combinations(cand, 4):
                if case2.warrant_check(st, list(combo))[0]:
                    st.add_clue("u_warrant")
                    st.add_clue("u_entry")
                    break
        if "u_stop_lie" in st.clues:
            for c in (
                "u_plain",
                "s_mask",
                "s_pantyhose",
                "s_crowbar",
                "s_cuffs",
                "s_icepick",
                "s_bags",
                "s_sheet",
                "u_arrest",
            ):
                st.add_clue(c)
        if "u_kathy_face" in st.clues:
            st.add_clue("u_lineup")
        for (a, b), link in A.LINKS.items():  # сопоставления в блокноте
            if a in st.clues and b in st.clues:
                st.add_clue(link["gives"])
    return st


for carry in ("empty", "good"):
    st = closure(carry)
    miss = set(A.CLUES) - set(st.clues) - {"u_grange_say"} if False else set(A.CLUES) - set(st.clues)
    check(not miss, f"[{carry}] недостижимые улики: {miss}")
    print(carry, "доказательств:", len(case2.proofs(st)), case2.evaluate(st))
    check(case2.evaluate(st) == "strong", f"[{carry}] сильная концовка")
placed = set()
for k in A.BUILDERS:
    A.CHAPTER = 3
    for e in A.BUILDERS[k]().entities:
        if hasattr(e, "id"):
            placed.add(e.id)
check(set(A.NPCS) <= placed, f"нет на картах: {set(A.NPCS)-placed}")

# 4. слежка ботами


def run_tail(case, bot):
    st = begin("good", 2)
    for c in A.PLACES["tail_" + case]["requires"]:
        st.add_clue(c)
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
    return sc.result, sc


def good_bot(sc, step):
    w = getattr(sc, "walker", None)
    if not w:
        return
    p = g.player
    p.pos = pygame.Vector2(w.pos - w.facing * 5.5 * TILE)
    p.rect = pygame.Rect(0, 0, 20, 12)
    p.rect.midbottom = (int(p.pos.x), int(p.pos.y))
    if sc.lure_timer is not None:
        p.pos = w.pos + pygame.Vector2(-60, 4)
        g.scene.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e, scancode=pygame.KSCAN_E, mod=0, unicode=""))


def naive_bot(sc, step):
    w = getattr(sc, "walker", None)
    if w:
        g.player.pos = w.pos + pygame.Vector2(30, 0)


def lazy_bot(sc, step):
    pass


r, sc = run_tail("roseland", good_bot)
print("roseland good:", r, g.state.clues[-3:])
check(r == "intervene" and "u_tail_badge" in g.state.clues, f"roseland good: {r}")
frames(100)
r, sc = run_tail("roseland", naive_bot)
print("roseland naive:", r, g.state.flags)
check(r == "detected" and "alerted" in g.state.flags, f"roseland naive: {r}")
frames(100)
r, sc = run_tail("roseland", lazy_bot)
print("roseland lazy:", r)
check(r == "lost", f"roseland lazy: {r}")
frames(100)
shot("n2_tail")

# 5. ночные осмотры
for key, want in (
    ("canyon_dusk", {"u_tire", "u_gauze", "u_receipt", "u_scarf"}),
    ("mall_night", {"u_badge_case", "u_matches"}),
    ("school_night", {"u_key", "u_oil", "u_ribbon"}),
):
    st = begin("good", 1)
    g.travel(key)
    frames(80)
    check(g.level_key == key and g.state.battery > 70, f"{key}: ночной осмотр не стартовал")
    for e in g.level.entities:
        if hasattr(e, "id") and e.id in A.OBJECTS:
            g.player.pos = e.pos + pygame.Vector2(0, 20)
            e.interact(g)
    check(want <= set(g.state.clues), f"{key}: находки {want - set(g.state.clues)}")
    g.player.pos = pygame.Vector2(*[v for v in g.level.start]) * TILE + pygame.Vector2(16, 16)
    frames(3)
    shot("n2_" + key)

# 6. новые сцены
st = begin("good", 3)
for cid in (
    "u_plates",
    "u_lab_gauze",
    "u_donna_man",
    "u_kathy_story",
    "u_wash",
    "u_kathy_face",
    "u_kathy_cuffs",
    "u_hunter_call",
):
    st.add_clue(cid)
g.act_warrant()
sc = g.scene
frames(2)
sc.picked = ["u_wash"]
sc.do_submit()
check("u_warrant" not in st.clues and sc.notes, "ордер: слабый набор не должен проходить")
d0 = st.day
sc.picked = ["u_plates", "u_lab_gauze", "u_donna_man", "u_kathy_story"]
sc.do_submit()
check("u_warrant" in st.clues and "u_entry" in st.clues, "ордер: сильный набор должен проходить")
check(d0 >= 0, "")
frames(2)
begin("good", 3)
st = g.state
for cid in ("u_kathy_face", "u_kathy_cuffs"):
    st.add_clue(cid)
g.act_lineup()
sc = g.scene
frames(2)
sc.sel = 3
sc.pick()
check("u_lineup" not in st.clues, "опознание: неверный выбор")
sc.sel = 0
sc.pick()
check("u_lineup" in st.clues, "опознание: верный выбор")
shot("n2_lineup")
begin("good", 3)
st = g.state
g.act_search()
check(type(g.scene).__name__ != "SearchScene", "осмотр без повода")
st.add_clue("u_stop_lie")
st.add_clue("u_plain")
g.act_search()
sc = g.scene
check(type(sc).__name__ == "SearchScene", "осмотр")
for i in range(7):
    sc.open(i)
frames(2)
shot("n2_search")
g.back_to_play()
g.act_arrest()
frames(80)
check("u_arrest" in st.clues and g.level_key == "jail", f"арест: {g.level_key}")
g.open_board()
frames(2)
shot("n2_board")
g.back_to_play()

# 7. главы и концовки
st = begin("good", 1)
g.act_report()
check(type(g.scene).__name__ == "CardScene", "отчёт главы")
g.scene.t = 1
g.scene.on_done()
check(type(g.scene).__name__ == "CardScene", "итог главы 1")
g.scene.on_done()
check(g.state.chapter == 2 and g.state.day == 0 and A.CHAPTER == 2, f"глава 2: {g.state.chapter}")
g.scene.on_done()
g.end_chapter()
g.scene.on_done()
check(g.state.chapter == 3 and A.CHAPTER == 3, "глава 3")
g.scene.on_done()
g.end_chapter()
check(type(g.scene).__name__ == "CardScene", "итог главы 3")
g.scene.on_done()
check(
    type(g.scene).__name__ == "EndingScene" and g.scene.key == "escaped",
    f"финал без ареста: {getattr(g.scene, 'key', None)}",
)
frames(2)
shot("n2_ending")
st = closure("good")
st.clues.remove("u_arrest")
g.state = st
check(case2.evaluate(st) == "escaped", "escaped")
st.add_clue("u_arrest")
for p in (
    "u_lineup",
    "j_slip1",
    "j_slip2",
    "j_slip3",
    "u_lab_key",
    "s_mask",
    "s_pantyhose",
    "s_crowbar",
    "s_cuffs",
    "u_hours",
):
    if p in st.clues:
        st.clues.remove(p)
check(case2.evaluate(st) == "weak", f"weak {len(case2.proofs(st))}")

# 8. путь Акт I -> Акт II и сохранение
content.select(1)
g.new_game(1)
g.state.shortlist = ["mitchell"]
for c in ("liz_crutches", "scene_plaster", "tail_sling", "ann_name", "liz_call"):
    g.state.add_clue(c)
g.finish()
sc = g.scene
check(type(sc).__name__ == "EndingScene", "финал акта I")
sc.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, scancode=pygame.KSCAN_RETURN, mod=0, unicode=""))
check(
    content.act.N == 2 and g.state.act == 2 and g.state.carry.get("a1") in ("good", "weak"),
    f"переход: {content.act.N} {g.state.carry}",
)
check("u_name" in g.state.clues, "u_name перенесён")
g.scene.t = 1
g.scene.on_done()
frames(3)
shot("n2_hq")
g.state.save()
GS = GameState.load()
check(GS and GS.act == 2 and GS.chapter == 1 and GS.carry["a1"] == g.state.carry["a1"], "сохранение акта II")
content.select(1)
g.continue_game()
check(content.act.N == 2 and g.state.act == 2, "продолжение акта II")
frames(3)
os.remove("savegame.json")
# возврат к акту I: новая игра
g.restart()
content.select(1)
g.new_game(1)
check(content.act.N == 1, "новая игра возвращает акт I")
print("АКТ II: ошибок", bad)
