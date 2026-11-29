# Проверка акта III: допросы, разрешимость, суд, выписка, поиск в горах, концовки.

import _setup  # noqa: F401  (пути, без окна и звука)

import content
from core.game import Game

Game.with_tip = lambda self, tid, scene: scene  # памятки проверяет test_help.py
from systems import case3
from systems.dialogue import Conversation
from systems.state import GameState

g = Game()
content.select(3)
A = content.act
bad = 0


def check(cond, msg):
    global bad
    if not cond:
        bad += 1
        print("FAIL:", msg)


def begin(carry="strong", chapter=1, diff=1):
    st = GameState(act=3)
    st.diff = diff
    st.carry = dict(a2=carry, a1="good", proofs=[], clues=[], flags=[])
    g.state, g.levels = st, {}
    g.start_chapter(chapter)
    g.scene.on_done()
    return st


# 1. допросы решаются при любом переносе из акта II
def solve(w):
    holds = list(w.get("reacts", {}))
    best = {"n": -1}
    seen = set()

    def dfs(trust, stress, turns, asked, shown):
        key = (trust, stress, turns, asked, shown)
        if key in seen:
            return
        seen.add(key)
        best["n"] = max(best["n"], len(asked))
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
            if tr > 0 and sr < 100:
                dfs(tr, sr, turns - 1, a, sh)

    dfs(w["trust"], w["stress"], w["turns"], frozenset(), frozenset())
    return best["n"], len(w["topics"])


for carry in ("strong", "weak", "escaped"):
    begin(carry, 1)
    for wid, w in A.DUELS.items():
        n, total = solve(w)
        check(n == total, f"[{carry}] допрос {wid}: {n} из {total}")
        if carry == "strong":
            print("допрос", wid, n, "/", total)


# 2. все улики достижимы
def closure(carry="strong"):
    st = begin(carry, 1)
    for chapter in (1, 2, 3):
        st.chapter = chapter
        A.CHAPTER = chapter
        for cid in A.CHAPTERS[chapter - 1]["grant"](st):
            st.add_clue(cid)
        for _ in range(12):
            for npc in A.NPCS.values():
                if npc["id"] in A.DUELS:
                    for t in A.DUELS[npc["id"]]["topics"]:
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
            for rid, q in A.REQUESTS.items():
                if st.has(q["requires"]):
                    for c in q["gives"]:
                        st.add_clue(c)
            for (a, b), link in A.LINKS.items():
                if a in st.clues and b in st.clues:
                    st.add_clue(link["gives"])
            for c in A.LEDGER:  # сцена выписки
                if c.get("right") and "u3_ledger" in st.clues:
                    st.add_clue(c["gives"])
            for s in A.COURT:  # заседания
                if any(all(c in st.clues for c in grp) for grp in s["wins"]):
                    st.add_clue(s["gives"])
            st.add_clue("u3_caught")
            st.add_clue("u3_dog")
            if chapter == 1:
                A.chapter_result(st)  # итог главы даёт экстрадицию
    return st


for carry in ("strong", "escaped"):
    st = closure(carry)
    miss = set(A.CLUES) - set(st.clues)
    check(not miss, f"[{carry}] недостижимые улики: {miss}")
    print(carry, "улик:", len(st.clues), "доказательств:", len(case3.proofs(st)), "из", len(A.PROOFS))

# 3. выписка по карточке: ровно три верных платежа
right = [c for c in A.LEDGER if c.get("right")]
check(len(right) == 3, f"в выписке {len(right)} верных платежей, нужно 3")
check(all(c.get("gives") for c in right), "у верного платежа нет улики")

# 4. каждое заседание выигрывается из достижимых улик
st = closure("strong")
for s in A.COURT:
    ok = any(all(c in st.clues for c in grp) for grp in s["wins"])
    check(ok, f"заседание {s['id']} невыигрываемо")
    for grp in s["wins"]:
        check(all(c in s["options"] for c in grp), f"заседание {s['id']}: набор {grp} не в списке выбора")

# 5. поиск в горах: путь ловится, сектора существуют
from content.act3 import manhunt as M

check(len(M.PATH) >= 5, "путь беглеца короче срока")
check(all(0 <= s < len(M.SECTORS) for s in M.PATH), "в пути есть несуществующий сектор")
for day, items in M.REPORTS.items():
    check(any(t for *_, t in items), f"день {day}: нет ни одной правдивой сводки")
    check(not all(t for *_, t in items), f"день {day}: нет ни одной ложной сводки")

# 6. концовки
st = closure("strong")
st.flag("caught_day2")
check(case3.evaluate(st) == "fast", f"быстрый исход: {case3.evaluate(st)} при {len(case3.proofs(st))} док.")
st2 = closure("strong")
st2.flag("caught_day6")
check(case3.evaluate(st2) == "slow", "поздний исход")
st3 = closure("strong")
check(case3.evaluate(st3) == "lost", "упущенный исход")

# 7. главы: лимиты и доклад
for i, ch in enumerate(A.CHAPTERS):
    check(len(ch["limit"]) == 2 and ch["limit"][1] < ch["limit"][0], f"глава {i+1}: странный срок")
    check(ch["first"] in A.BUILDERS, f"глава {i+1}: нет стартовой карты")
check(len(M.PATH) >= A.CHAPTERS[2]["limit"][0], "путь короче срока последней главы")

# 8. сцены акта III запускаются
for chapter, spot in ((1, "ledger"), (2, "court"), (3, "manhunt")):
    st = begin("strong", chapter)
    st.add_clue("u3_ledger")
    getattr(g, "act_" + spot)()
    g.scene.draw(g.screen)
    check(g.scene.__class__.__name__.lower().startswith(spot[:4]), f"сцена {spot} не открылась")
print("АКТ III: ошибок", bad)
