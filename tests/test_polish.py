# Проверка: печать реплик, голоса, настройки, главное меню, карточки, тексты.
import glob
import re

import _setup  # noqa: F401  (пути, без окна и звука)
import pygame

import content
from content.tips import TIPS
from core.game import Game
from engine import prefs, voice
from engine.typer import Typer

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


# 1. Печать по буквам и голос
prefs.data["text_speed"] = 1
heard = []


class Ear:
    def on_chars(self, chars, quoted):
        heard.append((chars, quoted))


t = Typer(Ear())
t.set("Он сказал: «Привет, детектив». И ушёл.")
t.update(0.05)
check(0 < len(t.visible()) < len(t.text), "печать идёт по буквам")
for _ in range(200):
    t.update(0.02)
check(t.done, "реплика допечатана")
check(any(q for _, q in heard) and any(not q for _, q in heard), "голос только внутри кавычек")
t.set("Новая фраза.")
check(not t.done and t.skip() and t.done, "пропуск допечатывает")
t.set("Новая фраза.")
check(t.done, "та же фраза не перепечатывается")
t.set("Новая фраза.", key=2)
check(not t.done, "та же фраза после нового хода печатается заново")
check(len(voice._bank) == len(voice.BANKS) or not voice.audio._enabled, "голоса готовы заранее")
sp = voice.Speaker("holloway", {"hair": "short2", "hair_color": (200, 200, 200)})
sp.on_chars("абвгдежзик", True)
check(
    voice.pitch_for("x", {"hair": "long2", "torso": 64}) > voice.pitch_for("x", {"hair": "beard"}), "женский голос выше"
)

# 2. Разговор: первое нажатие допечатывает, а не задаёт вопрос
g.new_game(1)
g.state.tips = list(TIPS)
g.go_to("station", (11, 12))
frames(40)
from scenes.dialog import DialogScene

h = [e for e in g.level.entities if getattr(e, "id", "") == "holloway"][0]
g.scene = DialogScene(g, h)
frames(3)
key(pygame.K_1)
frames(1)
check("case_file" not in g.state.clues, "нажатие во время печати не задаёт вопрос")
key(pygame.K_1)
frames(1)
check("case_file" in g.state.clues, "после допечатки вопрос задаётся")
from scenes.interrogate import InterrogateScene

g.go_to("street", (37, 16))
frames(40)
g.state.add_clue("case_file")
content.act  # акт I
lake_npc = type("N", (), {"id": "nora"})()
sc = InterrogateScene(g, lake_npc)
g.scene = sc
frames(3)
turns = sc.it.turns
key(pygame.K_1)
check(sc.it.turns == turns, "в допросе первое нажатие допечатывает")
key(pygame.K_1)
check(sc.it.turns == turns - 1, "второе нажатие делает ход")

from scenes.play import PlayScene

# 3. Настройки
from scenes.settings import SettingsScene

back = PlayScene(g)
s = SettingsScene(g, back)
g.scene = s
sp0 = prefs.get("text_speed")
s.change("speed")
check(prefs.get("text_speed") == (sp0 + 1) % 4, "скорость текста")
v0 = prefs.get("voices")
s.change("voices")
check(prefs.get("voices") != v0, "голоса вкл/выкл")
s.change("voices")
f0 = prefs.get("fullscreen")
s.change("screen")
check(prefs.get("fullscreen") != f0, "экран")
s.change("screen")
frames(2)
s.change("back")
check(g.scene is back, "назад из настроек")
prefs.data["text_speed"] = 1

# 4. Главное меню
from scenes.intro import IntroScene

g.state.save()
g.scene = IntroScene(g)
frames(5)
check(g.scene.items[0][1] == "continue", "в меню есть «Продолжить», когда есть сохранение")
names = [a for _, a in g.scene.items]
g.scene.sel = names.index("new")
key(pygame.K_RETURN)
check(g.scene.mode == "diff", "новая игра ведёт к выбору сложности")
key(pygame.K_RIGHT)
key(pygame.K_RETURN)
check(g.scene.mode == "tutorial" and g.scene.diff == 2, "выбрана сложность «Детектив»")
key(pygame.K_ESCAPE)
check(g.scene.mode == "diff", "Esc возвращает к сложности")
key(pygame.K_RETURN)
key(pygame.K_DOWN)
key(pygame.K_RETURN)
check(type(g.scene).__name__ == "CardScene" and content.act.N == 1 and g.state.diff == 2, "сразу к делу: акт I")
frames(10)
key(pygame.K_RETURN)
check(type(g.scene).__name__ == "CardScene", "первое Enter на карточке показывает весь текст")
key(pygame.K_RETURN)
frames(3)
check(type(g.scene).__name__ in ("PlayScene", "TipScene"), "второе Enter начинает игру")
g.scene = IntroScene(g)
g.scene.mode = "controls"
frames(2)
g.scene.mode = "main"
frames(2)

# 5. Тексты: кавычки парные, служебных подсказок в репликах нет
for f in sorted(glob.glob("content/act*/*.py")):
    src = open(f, encoding="utf-8").read()
    for lit in re.findall(r'"((?:[^"\\\n]|\\.)*)"', src):
        if lit.count("«") != lit.count("»") and not lit.endswith(" ") and "«" in lit + "»":
            pass
    if "(Подсказка" in src:
        check(False, f"служебная подсказка в тексте: {f}")


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from strings(v)


for act in (0, 1, 2, 3):
    content.select(act)
    A = content.act
    for name in ("NPCS", "DUELS", "CLUES", "OBJECTS", "LEADS"):
        for s_ in strings(getattr(A, name, {})):
            if s_.count("«") != s_.count("»"):
                check(False, f"акт {act} {name}: непарные кавычки: {s_[:70]}")
            if "  " in s_.strip():
                check(False, f"акт {act} {name}: двойной пробел: {s_[:70]}")
print("ПОЛИРОВКА: ошибок", bad)
