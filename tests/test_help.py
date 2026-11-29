# Проверка помощников: зацепки, памятки, советы, подсветка, причины в допросе, учебное дело.
import glob
import re

import _setup  # noqa: F401  (пути, без окна и звука)
import pygame

import content
from content.tips import TIPS
from core.game import Game
from settings import TILE
from systems import hints, leads, links
from systems.dialogue import Conversation
from systems.interrogation import Interrogation
from systems.state import GameState

bad = 0


def check(cond, msg):
    global bad
    if not cond:
        bad += 1
        print("FAIL:", msg)


g = Game()


def frames(n=1):
    for _ in range(n):
        g.update(1 / 60)
        g.draw()


def key(k, sc=0):
    g.scene.handle(pygame.event.Event(pygame.KEYDOWN, key=k, scancode=sc, mod=0, unicode=""))


# 1. Зацепки: все id существуют
for act in (0, 1, 2, 3):
    content.select(act)
    A = content.act
    nch = len(getattr(A, "CHAPTERS", [None]))
    check(A.ADVISOR in A.NPCS, f"акт {act}: советчик {A.ADVISOR}")
    for lead in A.LEADS:
        for c in lead["req"] + lead["done"] + lead["done_all"]:
            check(c in A.CLUES, f"акт {act} зацепка {lead['id']}: нет улики {c}")
        for r in lead["done_req"]:
            check(r in A.REQUESTS, f"акт {act} зацепка {lead['id']}: нет запроса {r}")
        check(
            lead["place"] is None or lead["place"] in A.PLACES,
            f"акт {act} зацепка {lead['id']}: нет места {lead['place']}",
        )
        check(all(lead[k] for k in ("text", "where", "how")), f"акт {act} зацепка {lead['id']}: пустой текст")
        check(lead["ch"] is None or 1 <= lead["ch"] <= nch, f"акт {act} зацепка {lead['id']}: глава")
        check(
            lead["done"] or lead["done_all"] or lead["done_req"] or lead["done_flags"],
            f"акт {act} {lead['id']}: нет условия",
        )
    ids = [lead["id"] for lead in A.LEADS]
    check(len(ids) == len(set(ids)), f"акт {act}: повтор id зацепок")

# 2. Прогон «всё, что можно сделать»: каждая зацепка главы закрывается
SPECIAL = {  # что дают особые сцены
    2: lambda st: (["u_warrant", "u_entry"] if st.chapter == 3 and st.has(["u_name"]) else [])
    + (
        ["s_mask", "s_pantyhose", "s_crowbar", "s_cuffs", "s_icepick", "s_bags", "s_sheet", "u_arrest"]
        if "u_harper_plan" in st.clues
        else []
    )
    + (["u_lineup"] if "u_arrest" in st.clues else [])
    + (["u_tail_badge"] if st.has(["u_name", "u_paul_vw"]) else []),
    3: lambda st: (["u3_lodge_bill", "u3_gas_pass", "u3_denver"] if "u3_ledger" in st.clues else [])
    + (["u3_win1", "u3_win2", "u3_win3"] if st.chapter == 2 else [])
    + (["u3_caught"] if "u3_escape" in st.clues else []),
}
FLAGS = {
    2: lambda st: ["roseland_done"] if "u_tail_badge" in st.clues else [],
    3: lambda st: (["ledger_done"] if "u3_ledger" in st.clues else [])
    + (["court_car", "court_money", "court_face"] if st.chapter == 2 else []),
}


def simulate(act, st):
    A = content.act
    for _ in range(14):
        for npc in A.NPCS.values():
            if npc["id"] in A.DUELS:
                for t in A.DUELS[npc["id"]]["topics"]:
                    if st.has(t.get("requires", [])) and t.get("gives"):
                        st.add_clue(t["gives"])
            elif npc["topics"]:
                conv = Conversation(npc, st)
                for i in range(len(npc["topics"])):
                    conv.ask(i)
        for o in A.OBJECTS.values():
            if st.has(o["requires"]):
                st.add_clue(o["gives"])
        for rid, q in A.REQUESTS.items():
            if st.has(q["requires"]) and st.chapter in q.get("chapters", (st.chapter,)):
                st.requests[rid] = st.day
                gv = q["gives"]
                for c in (gv(st) if callable(gv) else gv):
                    st.add_clue(c)
        for (a, b), v in A.LINKS.items():
            if a in st.clues and b in st.clues:
                st.add_clue(v["gives"])
        for c in SPECIAL.get(act, lambda s: [])(st):
            st.add_clue(c)
        for f in FLAGS.get(act, lambda s: [])(st):
            st.flag(f)
        if act == 1:
            for c in ("franks_cleared", "tail_sling", "watcher"):
                st.add_clue(c)
        if act == 0 and "t_kevin_lie" in st.clues:
            st.add_clue("t_laura")


for act in (0, 1, 2, 3):
    content.select(act)
    A = content.act
    st = GameState(act=act)
    chs = range(1, len(getattr(A, "CHAPTERS", [None])) + 1)
    if act == 2:
        st.carry = dict(a1="good", proofs=[], clues=[], flags=[])
    if act == 3:
        st.carry = dict(a2="strong", proofs=[], clues=[], flags=[], a1="good")
    for ch in chs:
        st.chapter = ch
        A.CHAPTER = ch
        if hasattr(A, "CHAPTERS"):
            for c in A.CHAPTERS[ch - 1]["grant"](st):
                st.add_clue(c)
        check(leads.goal(st) is not None, f"акт {act} глава {ch}: нет цели в начале")
        simulate(act, st)
        left = [lead["id"] for lead in leads.active(st)]
        check(not left, f"акт {act} глава {ch}: не закрылись зацепки {left}")
        check(leads.goal_text(st), f"акт {act} глава {ch}: пустая цель в конце")
    print("акт", act, "зацепки ок, улик", len(st.clues))

# 3. Памятки: все вызовы with_tip ссылаются на существующие
used = set()
for f in glob.glob("core/*.py") + glob.glob("scenes/*.py"):
    used |= set(re.findall(r'with_tip\("([a-z_]+)"', open(f, encoding="utf-8").read()))
used |= {"dark", "tail"}
check(used <= set(TIPS), f"нет памяток: {used - set(TIPS)}")
check(set(TIPS) - used == set(), f"памятки без вызова: {set(TIPS) - used}")

g.start(1)
check(type(g.scene).__name__ == "TipScene", "первая памятка не показалась")
frames(5)
key(pygame.K_RETURN)  # допечатать
check(type(g.scene).__name__ == "TipScene", "Enter во время печати должен допечатать")
frames(2)
key(pygame.K_RETURN)
check(type(g.scene).__name__ == "PlayScene", "памятка не закрылась")
g.open_records()
check(type(g.scene).__name__ == "TipScene", "памятка картотеки")
key(pygame.K_ESCAPE)
check(type(g.scene).__name__ == "RecordsScene", "после памятки - картотека")
g.back_to_play()
g.open_records()
check(type(g.scene).__name__ == "RecordsScene", "памятка второй раз")
g.back_to_play()
g.open_pause(g.scene)
key(pygame.K_ESCAPE)
from scenes.pause import PauseScene

check(isinstance(g.scene, PauseScene), "памятка о советах перед паузой")
g.scene.choose(2)
frames(2)
check(type(g.scene).__name__ == "GuideScene" and len(g.scene.items) >= 3, "справочник")
key(pygame.K_DOWN)
frames(1)
None

# 4. Совет напарника: цена и лимит
from scenes.hint import HintScene

g.back_to_play()
st = g.state
day0 = st.day
h = HintScene(g, g.scene)
h.buy(2)
check(st.hints == {}, "нельзя купить «как» раньше «где»")
h.buy(1)
check(st.half == 1 and st.day == day0, "полдня за совет")
h.buy(2)
check(st.half == 0 and st.day == day0 + 1, "второй совет: день прошёл")
frames(1)
g.scene = h
frames(1)
None
g.new_game(2)
g.state.tips = list(TIPS)
st = g.state
for c in ("case_file", "nora", "sketch", "jill"):
    st.add_clue(c)
h = HintScene(g, g.scene)
for _ in range(5):
    if h.items:
        h.buy(1)
        h.buy(2)
        h.sel = (h.sel + 1) % len(h.items)
check(st.hints_used == 3, f"на «Детективе» лимит три совета: {st.hints_used}")
check(st.day == 3, f"на «Детективе» совет стоит день: {st.day}")

# 5. Подсветка: состояния и отрисовка на всех картах
g.new_game(1)
g.state.tips = list(TIPS)
content.select(1)
st = g.state
check(hints.npc_state(st, "holloway") == "new", "Холлоуэй сначала с новым")
check(hints.spot_state(st, "records") == "idle", "картотека без запросов")
st.add_clue("nora")
check(hints.spot_state(st, "records") == "new", "картотека с запросом")
st.requests = {"ted": 9, "med": 9}
check(hints.spot_state(st, "records") == "idle", "запросы поданы")
st.add_clue("case_file")
conv = Conversation(content.act.NPCS["donovan"], st)
for i in range(3):
    conv.ask(i)
check(hints.npc_state(st, "donovan") == "done", "Донован выжат")
for act in (0, 1, 2, 3):
    content.select(act)
    A = content.act
    st = GameState(act=act)
    st.tips = list(TIPS)
    if act == 2:
        st.carry = dict(a1="good", proofs=[], clues=[], flags=[])
    g.state = st
    for ch in range(1, len(getattr(A, "CHAPTERS", [None])) + 1):
        A.CHAPTER = ch
        st.chapter = ch
        g.levels = {}
        for k in A.BUILDERS:
            g.load_level(k, A.SPAWNS.get(k))
            from scenes.play import PlayScene

            g.scene = PlayScene(g)
            g.hl.look_around(g.player.pos)
            try:
                for _ in range(25):
                    g.hl.update(1 / 30)
                    g.scene.draw(g.screen)
            except Exception as e:
                check(False, f"подсветка упала: акт {act} {k}: {e!r}")
    print("акт", act, "подсветка на картах ок")

# 6. Причины в допросе
content.select(1)
st = GameState()
st.add_clue("case_file")
it = Interrogation(content.act.DUELS["nora"], st)
check(it.missing(1) == ["trust"], f"Нора: не хватает доверия {it.missing(1)}")
it.gentle()
check(it.missing(1) == [], "после подбадривания Нора готова")
st.add_clue("earl_lie")
st.add_clue("earl_tickets")
it = Interrogation(content.act.DUELS["earl"], st)
check(set(it.missing(2)) == {"show", "low"}, f"Эрл: показать и надавить {it.missing(2)}")

# 7. Учебное дело целиком через сцены
g.start_tutorial(1)
check(content.act.N == 0 and type(g.scene).__name__ == "CardScene", "учебное дело не началось")
frames(30)
key(pygame.K_RETURN)
key(pygame.K_RETURN)
frames(30)
check(type(g.scene).__name__ == "TipScene", "памятка «как осматриваться» в начале обучения")
g.state.tips = list(TIPS)
g.back_to_play()
frames(2)
None
st = g.state
check(leads.goal(st)["id"] == "start", "первая цель обучения")


def talk(npc_id, n):
    conv = Conversation(content.act.NPCS[npc_id], st)
    for i in range(n):
        conv.ask(i)


g.go_to("station", (11, 12))
frames(40)
talk("holloway", 2)
talk("oakley", 3)
talk("holloway", 3)
check({"t_case", "t_owner", "t_nephew", "t_danny", "t_danny_clear"} <= set(st.clues), "участок")
g.go_to("street", (12, 9))
frames(40)
talk("pike", 2)
from scenes.records import RecordsScene

RecordsScene(g).send("parking")
g.travel("oakley")
frames(60)
check(g.level_key == "oakley" and "t_registry" in st.clues, "ответ картотеки после поездки")
check(st.day == 0, "в обучении дни не идут")
hook = [e for e in g.level.entities if getattr(e, "id", "") == "hook"][0]
hook.interact(g)
from scenes.interrogate import InterrogateScene

kev = [e for e in g.level.entities if getattr(e, "id", "") == "kevin"][0]
sc = InterrogateScene(g, kev)
sc.do_ask(0)
check("t_kevin_lie" in st.clues and "t_hook" in st.clues, "дом Окли")
g.travel("lot_night")
frames(60)
for e in [e for e in g.level.entities if getattr(e, "id", "") in ("ticket", "keyring", "wrapper")]:
    e.interact(g)
check({"t_ticket", "t_keyring"} <= set(st.clues), "стоянка ночью")
got, _ = links.try_link(st, "t_keyring", "t_hook")
check(got == "t_inside", "сопоставление в обучении")
# слежка за Кевином ботом
g.travel("tail_kevin")
frames(80)
tsc = g.scene
check(type(tsc).__name__ == "TailScene", f"слежка обучения: {type(tsc).__name__}")
for step in range(60 * 120):
    if tsc.result:
        break
    w = getattr(tsc, "walker", None)
    if w:
        p = g.player
        p.pos = pygame.Vector2(w.pos - w.facing * 5.5 * TILE)
        p.rect = pygame.Rect(0, 0, 20, 12)
        p.rect.midbottom = (int(p.pos.x), int(p.pos.y))
    g.update(1 / 60)
    g.draw()
check(tsc.result == "meet_seen" and "t_laura" in st.clues, f"слежка обучения: {tsc.result}")
frames(60)
g.travel("oakley")
frames(60)
kev = [e for e in g.level.entities if getattr(e, "id", "") == "kevin"][0]
sc = InterrogateScene(g, kev)
g.scene = sc
sc.do_show("t_ticket")
sc.do_ask(2)
check("t_confess" in st.clues, f"признание Кевина: стресс {sc.it.stress}")
frames(1)
None
check(leads.goal(st) is None and "доска" in leads.goal_text(st), "цель в конце обучения")
g.open_board()
frames(1)
key(pygame.K_1)
key(pygame.K_RETURN)
key(pygame.K_RETURN)
check(type(g.scene).__name__ == "CardScene" and g.scene.title == "Дело закрыто", "итог обучения")
key(pygame.K_RETURN)
frames(30)
key(pygame.K_RETURN)
key(pygame.K_RETURN)
frames(30)
check(g.scene.title == "Три часа ночи", "звонок")
key(pygame.K_RETURN)
key(pygame.K_RETURN)
frames(30)
check(content.act.N == 1 and g.scene.title == "Акт I", "переход в акт I")
check("duel" in g.state.tips and g.state.day == 0 and g.state.clues == [], "в акт I перенесены только памятки")
key(pygame.K_RETURN)
key(pygame.K_RETURN)
frames(30)
check(type(g.scene).__name__ == "PlayScene", f"акт I после обучения: {type(g.scene).__name__}")
print("учебное дело пройдено")
print("ПОМОЩНИКИ: ошибок", bad)
