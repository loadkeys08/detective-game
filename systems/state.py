# Состояние прохождения: улики, разговоры, время, запросы, список подозреваемых.
import datetime
import json
import os

from settings import SAVE_FILE, START_DATE

MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября",
          "октября", "ноября", "декабря"]


class GameState:
    def __init__(self, limit=28, start=START_DATE, act=1):
        self.act, self.chapter = act, 1   # номер акта и главы
        self.start = tuple(start)          # дата начала текущей главы
        self.carry = {}                    # что принесено из прошлого акта (итог, флаги)
        self.diff = 1                      # уровень сложности
        self.clues = []          # id найденных улик по порядку
        self.asked = {}          # id человека -> множество номеров заданных вопросов
        self.day = 0             # сколько дней прошло
        self.limit = limit       # срок передачи дела, в днях
        self.requests = {}       # id запроса -> день, когда придёт ответ
        self.delivered = []      # id полученных ответов
        self.shortlist = []      # id подозреваемых, которых выбрал игрок
        self.opened = []         # осмотренные предметы
        self.place = "street"    # где игрок сейчас (для сохранения)
        self.battery = 75.0      # секунд света в фонаре на ночь
        self.flags = []          # события: слежка, спугнули и т.д.
        self.cooldown = {}       # id свидетеля -> день, когда с ним снова можно говорить
        self.linked = []         # id сопоставлений, которые игрок уже свёл в блокноте
        self.news = []           # номера сводок хроники, которые уже показаны
        self.tips = []           # памятки, которые игрок уже видел (переходят из акта в акт)
        self.hints = {}          # id зацепки -> сколько уровней совета куплено
        self.hints_used = 0      # сколько платных советов взято в этом акте
        self.half = 0            # полдня, потраченные на советы (два полдня = день)

    def add_clue(self, clue_id):
        """True, если улика новая."""
        if clue_id in self.clues:
            return False
        self.clues.append(clue_id)
        return True

    def has(self, ids):
        return all(c in self.clues for c in ids)

    def flag(self, name):
        if name not in self.flags:
            self.flags.append(name)

    def days_left(self):
        return max(0, self.limit - self.day)

    def date_text(self):
        d = datetime.date(*self.start) + datetime.timedelta(days=self.day)
        return f"{d.day} {MONTHS[d.month - 1]}"

    # --- Время ---
    def advance(self, days):
        """Двигает календарь. Возвращает id запросов, ответы на которые пришли."""
        self.day += days
        ready = [r for r, d in self.requests.items() if d <= self.day and r not in self.delivered]
        self.delivered += ready
        return ready

    # --- Сохранение ---
    def to_dict(self):
        return dict(clues=self.clues, asked={k: sorted(v) for k, v in self.asked.items()},
                    day=self.day, limit=self.limit, requests=self.requests,
                    delivered=self.delivered, shortlist=self.shortlist, opened=self.opened,
                    flags=self.flags, cooldown=self.cooldown, act=self.act, chapter=self.chapter,
                    start=list(self.start), carry=self.carry, place=self.place, diff=self.diff,
                    linked=self.linked, news=self.news, tips=self.tips, hints=self.hints,
                    hints_used=self.hints_used, half=self.half)

    @classmethod
    def from_dict(cls, d):
        s = cls(d["limit"], d.get("start", START_DATE), d.get("act", 1))
        s.diff = d.get("diff", 1)
        s.chapter, s.carry, s.place = d.get("chapter", 1), d.get("carry", {}), d.get("place", "street")
        s.clues, s.day, s.requests = d["clues"], d["day"], d["requests"]
        s.delivered, s.shortlist, s.opened = d["delivered"], d["shortlist"], d["opened"]
        s.asked = {k: set(v) for k, v in d["asked"].items()}
        s.flags, s.cooldown = d.get("flags", []), d.get("cooldown", {})
        s.linked, s.news = d.get("linked", []), d.get("news", [])
        s.tips, s.hints = d.get("tips", []), d.get("hints", {})
        s.hints_used, s.half = d.get("hints_used", 0), d.get("half", 0)
        return s

    def save(self, path=SAVE_FILE):
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, ensure_ascii=False)
        except OSError:
            pass                 # не страшно: просто не сохранилось

    @staticmethod
    def load(path=SAVE_FILE):
        try:
            with open(path, encoding="utf-8") as f:
                return GameState.from_dict(json.load(f))
        except (OSError, ValueError, KeyError):
            return None

    @staticmethod
    def exists(path=SAVE_FILE):
        return os.path.exists(path)
