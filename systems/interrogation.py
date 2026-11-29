# Допрос как поединок (без pygame): доверие, напряжение, тактики, улики и ложь.
# Игрок выбирает тактику; свидетель отвечает на вопрос только в нужном состоянии.

TACTICS = ("gentle", "pressure", "pause", "evidence")


def clamp(v):
    return max(0, min(100, v))


class Interrogation:
    def __init__(self, wdef, state):
        self.w, self.state = wdef, state
        self.trust, self.stress = wdef["trust"], wdef["stress"]
        self.turns = wdef["turns"]
        self.asked = state.asked.setdefault("duel_" + wdef["id"], set())     # номера вопросов, на которые уже ответили
        self.shown = set()            # улики, которые показали в этом допросе
        self.reply = wdef["opening"]
        self.new_clues = []           # что записали за последний ход
        self.over = None              # None, 'walkout', 'turns', 'done'
        self.rot = 0                  # счётчик для смены реплик

    # --- Состояние для экрана ---
    @property
    def topics(self):
        return self.w["topics"]

    def visible(self, i):
        """Вопрос виден, если у игрока есть улики, нужные, чтобы о нём вообще спросить."""
        return self.state.has(self.topics[i].get("requires", []))

    def missing(self, i):
        """Чего не хватает, чтобы вопрос сработал: show, trust, high, low (пусто - можно спрашивать)."""
        t, out = self.topics[i], []
        if any(c not in self.shown for c in t.get("shown", [])):
            out.append("show")
        if self.trust < t.get("trust_min", 0):
            out.append("trust")
        if self.stress > t.get("stress_max", 100):
            out.append("high")
        if self.stress < t.get("stress_min", 0):
            out.append("low")
        return out

    def mood(self):
        if self.stress >= 80:
            return "на грани срыва"
        if self.trust >= 65:
            return "доверяет вам"
        if self.stress >= 50:
            return "напряжение растёт"
        if self.trust >= 40:
            return "приоткрывается"
        return "замкнуто"

    # --- Ходы ---
    def _line(self, key):
        lines = self.w[key]
        self.rot += 1
        return lines[self.rot % len(lines)]

    def _end_check(self):
        if self.stress >= 100 or self.trust <= 0:
            self.over = "walkout"
            self.reply = self.w["walkout"]
        elif self.turns <= 0:
            self.over = "turns"
            self.reply = self.w["tired"]
        elif all(i in self.asked or not self.visible(i) for i in range(len(self.topics))):
            self.over = "done"

    def _spend(self):
        self.turns -= 1
        self.new_clues = []

    def gentle(self):
        self._spend()
        self.trust = clamp(self.trust + self.w.get("gentle", 14))
        self.stress = clamp(self.stress - 8)
        self.reply = self._line("gentle_lines")
        self._end_check()

    def pressure(self):
        self._spend()
        self.trust = clamp(self.trust - 12)
        self.stress = clamp(self.stress + self.w.get("pressure", 18))
        self.reply = self._line("pressure_lines")
        self._end_check()

    def pause(self):
        self._spend()
        self.stress = clamp(self.stress - 18)
        self.trust = clamp(self.trust + 3)
        self.reply = self._line("pause_lines")
        self._end_check()

    def show(self, clue_id):
        """Показать улику из блокнота. Если свидетель на неё реагирует, это меняет разговор."""
        self._spend()
        r = self.w.get("reacts", {}).get(clue_id)
        if r and clue_id not in self.shown:
            self.shown.add(clue_id)
            self.trust = clamp(self.trust + r.get("trust", 0))
            self.stress = clamp(self.stress + r.get("stress", 0))
            self.reply = r["say"]
        else:
            self.stress = clamp(self.stress + 5)
            self.reply = self.w["nothing"]
        self._end_check()

    def ask(self, i):
        """Задать вопрос. Возвращает False, если вопрос недоступен (без траты хода)."""
        if not 0 <= i < len(self.topics) or not self.visible(i) or self.over:
            return False
        t = self.topics[i]
        if i in self.asked:
            self.reply = "Вы уже говорили об этом."
            return False
        self._spend()
        ok = (self.trust >= t.get("trust_min", 0) and self.stress >= t.get("stress_min", 0)
              and self.stress <= t.get("stress_max", 100)
              and all(c in self.shown for c in t.get("shown", [])))
        if ok:
            self.asked.add(i)
            self.reply = t["a"]
            for cid in ([t["gives"]] if t.get("gives") else []):
                if self.state.add_clue(cid):
                    self.new_clues.append(cid)
        else:
            self.stress = clamp(self.stress + 4)
            self.reply = t["fail"]
        self._end_check()
        return ok
