# Логика разговоров (без pygame): вопросы открываются строго по порядку.
class Conversation:
    def __init__(self, npc, state):
        self.npc, self.state = npc, state
        self.asked = state.asked.setdefault(npc["id"], set())
        self.answer = npc["greeting"]
        self.new_clue = None

    @property
    def topics(self):
        return self.npc["topics"]

    def next_index(self):
        """Номер первого ещё не заданного вопроса."""
        i = 0
        while i in self.asked:
            i += 1
        return i

    def status(self, i):
        """'asked' (уже задан), 'open' (можно), 'need' (нужна улика), 'locked' (не по порядку)."""
        if i in self.asked:
            return "asked"
        if i > self.next_index():
            return "locked"
        return "open" if self.state.has(self.topics[i].get("requires", [])) else "need"

    def ask(self, i):
        """Задаёт вопрос, если он доступен. Возвращает True при успехе."""
        if not 0 <= i < len(self.topics) or self.status(i) not in ("open", "asked"):
            return False
        t = self.topics[i]
        self.answer, self.new_clue = t["a"], None
        self.asked.add(i)
        if t.get("gives") and self.state.add_clue(t["gives"]):
            self.new_clue = t["gives"]
        return True


def display(npc, state):
    """Имя и роль человека: после открытия улики они могут измениться."""
    r = npc.get("reveal")
    if r and r["clue"] in state.clues:
        return r["name"], r["role"]
    return npc["name"], npc["role"]
