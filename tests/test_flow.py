# Сквозная проверка: переходы между актами, сохранение, открытие всех экранов.

import os

import _setup  # noqa: F401  (пути, без окна и звука)
import pygame

import content
from core.game import Game

Game.with_tip = lambda self, tid, scene: scene  # памятки проверяет test_help.py
from systems.state import GameState

g = Game()
bad = 0


def check(cond, msg):
    global bad
    if not cond:
        bad += 1
        print("FAIL:", msg)


class K(dict):
    def __missing__(self, k):
        return False


pygame.key.get_pressed = lambda: K()


def skip_cards():
    """Пропускает все карточки подряд (заставка главы, хроника)."""
    for _ in range(6):
        if g.scene.__class__.__name__ != "CardScene":
            return
        g.scene.on_done()


def enter():
    """Нажатие Enter в текущей сцене."""
    g.scene.handle(
        pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, scancode=pygame.KSCAN_RETURN, unicode="\r", mod=0)
    )


def frames(n=3):
    for _ in range(n):
        g.update(1 / 60)
        g.draw()


# 1. Акт I: старт, переход к акту II
g.new_game(1)
frames()
check(content.act.N == 1, "новая игра не в акте I")
g.state.clues = list(content.act.CLUES)  # условно собрали всё
g.finish()
check(g.scene.__class__.__name__ == "EndingScene", "нет концовки акта I")
g.scene.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, scancode=pygame.KSCAN_RETURN))
check(content.act.N == 2, "не перешли в акт II")
check(g.state.carry.get("a1"), "итог акта I не перенесён")
skip_cards()  # пропускаем карточку главы
frames()
check(g.scene.__class__.__name__ == "PlayScene", f"после карточки не карта: {g.scene.__class__.__name__}")

# 2. Акт II: все три главы и переход к акту III
for chapter in (1, 2, 3):
    g.start_chapter(chapter)
    skip_cards()
    frames()
    check(g.state.chapter == chapter, f"глава {chapter} не началась")
    check(content.act.CHAPTER == chapter, f"контент не знает о главе {chapter}")
g.state.clues = [c for c in content.act.CLUES]
g.finish()
check(g.scene.__class__.__name__ == "EndingScene", "нет концовки акта II")
g.scene.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, scancode=pygame.KSCAN_RETURN))
check(content.act.N == 3, "не перешли в акт III")
check(g.state.carry.get("a2"), "итог акта II не перенесён")
skip_cards()
frames()

# 3. Акт III: главы и концовка
for chapter in (1, 2, 3):
    g.start_chapter(chapter)
    skip_cards()
    frames()
    check(g.state.chapter == chapter, f"акт III: глава {chapter} не началась")
g.state.clues = list(content.act.CLUES)
g.state.flag("caught_day2")
g.finish()
check(g.scene.__class__.__name__ == "EndingScene", "нет концовки акта III")
frames()

# 4. Сохранение и загрузка в каждом акте
for act in (1, 2, 3):
    content.select(act)
    st = GameState(act=act)
    st.chapter = 2 if act > 1 else 1
    st.clues = list(content.act.CLUES)[:5]
    st.linked = [["a", "b"]]
    st.news = [0]
    st.flag("test")
    st.save("/tmp/save_test.json")
    back = GameState.load("/tmp/save_test.json")
    check(back and back.act == act and back.clues == st.clues, f"акт {act}: сохранение не вернулось")
    check(back.linked == st.linked and back.news == st.news, f"акт {act}: связи и хроника не сохранились")
os.remove("/tmp/save_test.json")

# 5. Все экраны открываются и рисуются
SCREENS = {
    1: ["open_notebook", "open_board", "open_records", "open_travel"],
    2: [
        "open_notebook",
        "open_board",
        "open_records",
        "open_travel",
        "act_warrant",
        "act_lineup",
        "act_search",
        "act_report",
    ],
    3: [
        "open_notebook",
        "open_board",
        "open_records",
        "open_travel",
        "act_ledger",
        "act_court",
        "act_manhunt",
        "act_report",
    ],
}
for act in (1, 2, 3):
    content.select(act)
    st = GameState(act=act)
    st.carry = dict(a1="good", a2="strong", proofs=[], clues=[], flags=[])
    g.state, g.levels = st, {}
    if getattr(content.act, "CHAPTERS", None):
        g.start_chapter(1)
        skip_cards()
    else:
        g.new_game(1)
    st.clues = list(content.act.CLUES)
    for name in SCREENS[act]:
        getattr(g, name)()
        try:
            frames(2)
        except Exception as e:  # noqa: BLE001
            check(False, f"акт {act}: экран {name} упал: {e}")
        g.back_to_play()
    print(f"акт {act}: экраны ок")

# 6. Меню паузы: выход с любой карты
content.select(2)
st = GameState(act=2)
st.carry = dict(a1="good", proofs=[], clues=[], flags=[])
g.state, g.levels = st, {}
g.start_chapter(1)
skip_cards()
frames()
play = g.scene
g.open_pause(play)
check(g.scene.__class__.__name__ == "PauseScene", "пауза не открылась")
frames(2)
g.scene.choose(4)  # «Уехать отсюда»
check(g.scene.__class__.__name__ == "TravelScene", "из паузы нельзя уехать")
print("СКВОЗНОЙ ПРОГОН: ошибок", bad)
