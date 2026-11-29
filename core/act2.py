# Переходы между актами и главами (миксин для Game).
import content
from engine import audio
from entities.player import Player
from scenes.card import CardScene
from systems.state import GameState


class ActFlow:
    def new_game_blank(self, saved):
        """Продолжение игры: подставляем сохранённое состояние."""
        self.state = saved
        self.player = Player()
        self.levels = {}

    def begin_act2(self):
        """Из итога акта I рождается акт II: переносим результат и найденное."""
        from systems import deduction as D
        prev = self.state
        carry = dict(a1=D.evaluate(prev), proofs=D.proofs(prev), clues=list(prev.clues), flags=list(prev.flags))
        content.select(2)
        st = GameState(act=2)
        st.diff, st.carry, st.tips = prev.diff, carry, list(prev.tips)
        self.state, self.player, self.levels = st, Player(), {}
        self.start_chapter(1)

    def begin_act3(self):
        """Из итога акта II рождается акт III: в Колорадо едет тот же детектив."""
        from systems import case2 as C2
        prev = self.state
        carry = dict(a2=C2.evaluate(prev), proofs=C2.proofs(prev), clues=list(prev.clues),
                     flags=list(prev.flags), a1=prev.carry.get("a1", "empty"))
        content.select(3)
        st = GameState(act=3)
        st.diff, st.carry, st.tips = prev.diff, carry, list(prev.tips)
        self.state, self.player, self.levels = st, Player(), {}
        self.start_chapter(1)

    def start_chapter(self, n):
        """Новая глава: свежий календарь, свежие запросы, карточка-заставка."""
        A, st = content.act, self.state
        ch = A.CHAPTERS[n - 1]
        content.act.CHAPTER = n
        st.chapter, st.day, st.start = n, 0, ch["start"]
        st.limit = ch["limit"][st.diff - 1]
        st.requests, st.cooldown, st.battery = {}, {}, 75.0
        for cid in ch["grant"](st):
            st.add_clue(cid)
        self.levels = {}
        self.load_level(ch["first"], A.SPAWNS.get(ch["first"]))
        st.save()
        intro = ch["intro"](st) if callable(ch["intro"]) else ch["intro"]
        self.scene = CardScene(self, ch["title"], intro, "Enter: начать", self.begin_play, sub=ch["sub"])

    def begin_play(self):
        audio.start_music()
        self.back_to_play()
        self.scene = self.with_tip("chapters", self.scene)

    def act_report(self):
        """Спот «доложить»: подтверждение конца главы."""
        ch = content.act.CHAPTERS[self.state.chapter - 1]
        self.scene = CardScene(self, "Сдать главу?", ch["report_text"] + [f"Осталось дней: {self.state.days_left()}."],
                               "Enter: сдать главу     Esc: вернуться", self.end_chapter, self.back_to_play)

    def end_chapter(self):
        st = self.state
        title, lines, tone = content.act.chapter_result(st)
        last = st.chapter >= len(content.act.CHAPTERS)
        st.save()
        self.scene = CardScene(self, title, lines, "Enter: дальше",
                               self.finish if last else (lambda: self.start_chapter(st.chapter + 1)), tone=tone)

    # --- Новые сцены акта II ---
    def act_warrant(self):
        from scenes.warrant import WarrantScene
        self.scene = self.with_tip("warrant", WarrantScene(self))
        audio.play("page")

    def act_lineup(self):
        from scenes.lineup import LineupScene
        self.scene = self.with_tip("lineup", LineupScene(self))
        audio.play("page")

    def act_search(self):
        st = self.state
        if "u_plain" not in st.clues and "u_consent" not in st.clues:
            self.toast("Без повода и без согласия машину не досмотреть. Загляните в окно или убедите водителя.")
            return
        from scenes.search import SearchScene
        self.scene = self.with_tip("search", SearchScene(self))
        audio.play("page")

    # --- Сцены акта III ---
    def act_ledger(self):
        if "u3_ledger" not in self.state.clues:
            self.toast("Выписки ещё нет. Закажите её в картотеке и дождитесь ответа банка.", 4)
            return
        from scenes.ledger import LedgerScene
        self.scene = self.with_tip("ledger", LedgerScene(self))
        audio.play("page")

    def act_court(self):
        from scenes.court import CourtScene
        self.scene = self.with_tip("court", CourtScene(self))
        audio.play("page")

    def act_manhunt(self):
        from scenes.manhunt import ManhuntScene
        self.scene = self.with_tip("manhunt", ManhuntScene(self))
        audio.play("page")

    def act_arrest(self):
        st = self.state
        n = sum(1 for c in ("s_mask", "s_pantyhose", "s_crowbar", "s_cuffs", "s_icepick", "s_bags", "s_sheet")
                if c in st.clues)
        if n < 3:
            self.toast("Для ареста пока мало оснований. Осмотрите машину (нужно три находки).")
            return
        st.add_clue("u_arrest")
        st.save()
        self.toast("Митчелл задержан. Его везут в окружную тюрьму.", 4)
        audio.play("alarm")
        self.go_to("jail", content.act.SPAWNS.get("jail"))
