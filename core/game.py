# Главный объект игры: сцены, карты, время, переходы, цикл.
import sys

import pygame

import content
from core.act2 import ActFlow
from engine import assets, audio, prefs, ui, voice
from entities.player import Player
from scenes.dialog import DialogScene
from scenes.ending import EndingScene
from scenes.interrogate import InterrogateScene
from scenes.intro import IntroScene
from scenes.notebook import NotebookScene
from scenes.play import PlayScene
from scenes.records import RecordsScene
from scenes.tail import TailScene
from scenes.travel import TravelScene
from settings import DIFFICULTY, FADE_TIME, FPS, HEIGHT, TITLE, TRIP_DAYS, WIDTH
from systems.state import GameState


class Game(ActFlow):
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)    # настройки звука: до init
        pygame.init()
        prefs.load()
        pygame.display.set_caption(TITLE)
        self.screen = None
        self.apply_screen()
        self.clock = pygame.time.Clock()
        assets.init()
        audio.init()
        audio.set_music(prefs.get("music"))
        voice.warm_up()
        ui.init()
        content.select(1)
        self.time = 0
        self.fade = None                  # плавный переход между картами
        self.toast_text, self.toast_time, self.toasts = "", 0, []
        self.new_game()
        self.scene = IntroScene(self)

    def apply_screen(self):
        """Полный экран или окно. SCALED: картинка 1280x720 растягивается на весь монитор без искажений."""
        flags = pygame.SCALED | (pygame.FULLSCREEN if prefs.get("fullscreen") else 0)
        try:
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT), flags, vsync=1)
        except pygame.error:
            try:
                self.screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
            except pygame.error:                   # старый драйвер: обычное окно
                self.screen = pygame.display.set_mode((WIDTH, HEIGHT))

    def toggle_fullscreen(self):
        prefs.set("fullscreen", not prefs.get("fullscreen"))
        try:
            pygame.display.toggle_fullscreen()
        except pygame.error:
            self.apply_screen()

    def new_game(self, diff=1):
        content.select(1)
        self.state = GameState(DIFFICULTY[diff][1])
        self.state.diff = diff
        self.player = Player()
        self.levels = {}
        self.load_level(content.act.FIRST)

    # --- Карты ---
    def load_level(self, key, spawn=None):
        A = content.act
        if key not in self.levels:
            self.levels[key] = A.BUILDERS[key]()
        self.level_key, self.level = key, self.levels[key]
        self.state.place = key if key in A.PLACES or key in A.SPAWNS else self.state.place
        self.player.place(spawn or self.level.start)
        if hasattr(self, "hl"):
            self.hl.wave_t, self.last_near = None, None     # волна не переезжает на новую карту
        w = self.level.weather
        audio.ambient("rain" if w and w.rain else None)

    def go_to(self, key, spawn):
        if key == "@travel":                       # дверь центра или квартиры: сесть в машину
            self.player.pos.y -= 44
            self.open_travel()
            return
        self.fade = {"t": 0, "key": key, "spawn": spawn, "done": False}
        audio.play("door")

    def solids(self):
        """Стены карты плюс люди: в них тоже нельзя врезаться."""
        rects = list(self.level.solids)
        rects += [r for r in (e.blocker() for e in self.level.entities) if r]
        return rects

    # --- Время и поездки ---
    def travel(self, key):
        """Едем в другое место: идут дни, приходят ответы на запросы."""
        A, st = content.act, self.state
        self.pass_days(0 if getattr(A, "FREE_TIME", False) else TRIP_DAYS)
        st.place = key
        st.save()
        if st.days_left() == 0:
            self.timeout()
            return
        p = A.PLACES[key]
        level = p.get("level", key)
        if p["kind"] == "dark":
            st.battery = 75.0
            self.levels.pop(level, None)               # свежая карта: предметы на месте
        scene = TailScene(self, p["case"]) if p["kind"] == "tail" else PlayScene(self)
        if p["kind"] in ("dark", "tail"):
            scene = self.with_tip(p["kind"], scene)    # памятка при первой ночи и первой слежке
        self.scene = scene
        self.go_to(level, A.SPAWNS.get(level))
        audio.play("door")
        if p["kind"] != "tail":
            self.show_news(scene)

    def pass_days(self, n):
        """Двигаем календарь; пришедшие ответы на запросы попадают в блокнот."""
        A, st = content.act, self.state
        for rid in st.advance(n):
            gives = A.REQUESTS[rid]["gives"]
            for cid in (gives(st) if callable(gives) else gives):
                st.add_clue(cid)
            self.toasts.append(f"Пришёл ответ: {A.REQUESTS[rid]['title']}")

    def spend_half(self, n=1):
        """Совет напарника стоит полдня. Возвращает True, если срок вышел."""
        st = self.state
        st.half += n
        while st.half >= 2:
            st.half -= 2
            self.pass_days(1)
        st.save()
        return st.days_left() == 0

    def show_news(self, after=None):
        """Хроника: пока вы ездили, город жил своей жизнью."""
        from scenes.card import CardScene
        from systems import news
        item = news.due(self.state)
        if item:
            done = (lambda: setattr(self, "scene", after)) if after else self.back_to_play
            card = CardScene(self, item["title"], item["lines"], "Enter: дальше", done, tone=item.get("tone", "mid"))
            self.scene = self.with_tip("news", card)

    def with_tip(self, tid, scene):
        """Перед сценой показать памятку, если игрок встречает механику впервые."""
        st = self.state
        if tid in st.tips:
            return scene
        st.tips.append(tid)
        from scenes.tip import TipScene
        return TipScene(self, tid, scene)

    def finish_tail(self, case, result, observed):
        """Итог слежки: улики и события считает акт; потом возвращаемся на карту."""
        content.act.on_tail(self, case, result, observed)

    def back_street(self):
        self.scene = PlayScene(self)
        self.go_to(content.act.HOME, content.act.SPAWNS.get(content.act.HOME))

    def timeout(self):
        """Срок вышел: в акте с главами заканчивается глава, иначе игра."""
        if getattr(content.act, "CHAPTERS", None):
            self.end_chapter()
        else:
            self.finish()

    def finish(self):
        self.state.save()
        self.scene = EndingScene(self)

    # --- Сообщения ---
    def toast(self, text, seconds=3.0):
        self.toast_text, self.toast_time = text, seconds

    def found_clue(self, cid):
        audio.play("pickup")
        self.toast(f"Новая запись: {content.act.CLUES[cid]['name']}")

    # --- Сцены ---
    def open_dialog(self, npc):
        self.scene = self.with_tip("dialog", DialogScene(self, npc))
        audio.play("blip")

    def open_interrogation(self, npc):
        """Допрос ключевого свидетеля. После срыва с ним можно говорить только на следующий день."""
        if self.state.cooldown.get(npc.id, -1) > self.state.day:
            self.toast("Сегодня разговора не будет. Приходите завтра.")
            return
        self.scene = self.with_tip("duel", InterrogateScene(self, npc))
        audio.play("blip")

    def open_notebook(self):
        from systems import links
        nb = NotebookScene(self)
        if "notebook" not in self.state.tips:
            nb = self.with_tip("notebook", nb)
        elif links.pending(self.state):
            nb = self.with_tip("link", nb)          # впервые есть что сопоставить
        self.scene = nb
        audio.play("page")

    def open_board(self):
        self.scene = self.with_tip("board", content.act.BoardScene(self))
        audio.play("page")

    def open_travel(self):
        self.scene = self.with_tip("travel", TravelScene(self))
        audio.play("click")

    def open_records(self):
        self.scene = self.with_tip("records", RecordsScene(self))
        audio.play("page")

    def back_to_play(self):
        self.scene = PlayScene(self)

    def start(self, diff=1, intro=False):
        """Новая игра с акта I. intro - сначала показать вступление акта карточкой."""
        self.new_game(diff)
        audio.play("click")
        if intro:
            from scenes.card import CardScene
            self.scene = CardScene(self, "Акт I", content.act.INTRO, "Enter: начать", self.begin_tutorial,
                                   sub=content.act.SUBTITLE)
            return
        audio.start_music()
        self.back_to_play()
        self.scene = self.with_tip("move", self.scene)

    # --- Учебное дело ---
    def start_tutorial(self, diff=1):
        """Нулевая глава: учебный угон. Время стоит, механики объясняются по ходу."""
        from scenes.card import CardScene
        content.select(0)
        st = GameState(5, (1973, 9, 10), act=0)
        st.diff = diff
        self.state, self.player, self.levels = st, Player(), {}
        self.load_level(content.act.FIRST, content.act.SPAWNS.get(content.act.FIRST))
        audio.play("click")
        self.scene = CardScene(self, "Учебное дело", content.act.INTRO, "Enter: начать", self.begin_tutorial,
                               sub=content.act.SUBTITLE)

    def begin_tutorial(self):
        audio.start_music()
        self.back_to_play()
        self.scene = self.with_tip("move", self.scene)

    def finish_tutorial(self, pick):
        """Итог учебного дела, звонок в три часа ночи и переход в акт I."""
        from scenes.card import CardScene
        st = self.state
        st.save()
        if pick == "kevin" and "t_confess" in st.clues:
            title, tone, lines = "Дело закрыто", "win", [
                "Кевин вернул ключ и долго извинялся перед дядей. Мистер Окли забрал заявление.",
                "Холлоуэй хмыкает: «Неплохо для первого дня. Ключ, а не провода. Мелочи решают всё»."]
        elif pick == "kevin":
            title, tone, lines = "Дело закрыто, но шатко", "mid", [
                "Вы назвали Кевина, но признания нет. Мистер Окли верит племяннику, и дело повисает.",
                "Холлоуэй: «Ты прав, но доказать не смог. На настоящем деле этого не хватит»."]
        else:
            who = "Ривз в ту ночь сидел у нас в камере." if pick == "danny" else \
                "Случайный угонщик не снимает ключ с крючка в чужом доме."
            title, tone, lines = "Не тот человек", "lose", [
                who + " Холлоуэй молча закрывает дело сам: на Кевина.",
                "«Сначала факты, потом имя. Запомни это, пригодится»."]
        diff, tips = st.diff, list(st.tips)

        def call():
            audio.play("phone")
            self.scene = CardScene(self, "Три часа ночи", [
                "Через десять месяцев телефон звонит в три часа ночи. Голос Холлоуэя хриплый:",
                "«Забудь про угоны. С озера пропали две девушки. Среди бела дня».",
                "  Учебное дело окончено. Дальше настоящая работа: здесь каждый день на счету."],
                "Enter: дальше", lambda: self.start_after_tutorial(diff, tips))
        self.scene = CardScene(self, title, lines, "Enter: дальше", call, tone=tone)

    def start_after_tutorial(self, diff, tips):
        from scenes.card import CardScene
        self.new_game(diff)
        self.state.tips = tips
        self.state.save()
        self.scene = CardScene(self, "Акт I", content.act.INTRO, "Enter: начать", self.begin_tutorial,
                               sub=content.act.SUBTITLE)

    def continue_game(self):
        saved = GameState.load()
        if not saved:
            return
        content.select(saved.act)
        content.act.CHAPTER = saved.chapter
        self.new_game_blank(saved)
        key = saved.place if saved.place in content.act.BUILDERS and "night" not in saved.place else content.act.FIRST
        self.load_level(key, content.act.SPAWNS.get(key))
        audio.start_music()
        self.back_to_play()

    def restart(self):
        self.new_game()
        self.scene = IntroScene(self)

    def to_menu(self):
        """Выход в главное меню из паузы: игра уже сохранена."""
        audio.stop_music()
        self.scene = IntroScene(self)

    def open_pause(self, back):
        from scenes.pause import PauseScene
        self.scene = self.with_tip("hints", PauseScene(self, back))
        audio.play("page")

    def quit(self):
        pygame.quit()
        sys.exit()

    # --- Цикл ---
    def update(self, dt):
        audio.update(dt)
        self.time += dt
        self.toast_time = max(0, self.toast_time - dt)
        if self.toasts and self.toast_time <= 0 and isinstance(self.scene, PlayScene):
            self.toast(self.toasts.pop(0))
        if self.fade:
            f = self.fade
            f["t"] += dt
            if f["t"] >= FADE_TIME / 2 and not f["done"]:      # в самом тёмном месте меняем карту
                f["done"] = True
                self.load_level(f["key"], f["spawn"])
            if f["t"] >= FADE_TIME:
                self.fade = None
            return
        self.scene.update(dt)

    def draw(self):
        self.scene.draw(self.screen)
        if self.fade:
            a = 1 - abs(self.fade["t"] / (FADE_TIME / 2) - 1)
            s = pygame.Surface((WIDTH, HEIGHT))
            s.set_alpha(int(255 * max(0, min(1, a))))
            self.screen.blit(s, (0, 0))

    def run(self):
        while True:
            dt = min(self.clock.tick(FPS) / 1000, 0.05)        # ограничиваем скачки при лагах
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.quit()
                if event.type == pygame.KEYDOWN and event.scancode == pygame.KSCAN_M:
                    audio.toggle_music()
                    prefs.set("music", audio.is_on())
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                elif not self.fade:
                    self.scene.handle(event)
            self.update(dt)
            self.draw()
            pygame.display.update()
