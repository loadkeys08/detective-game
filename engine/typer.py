# Печать реплики по буквам: короткие паузы на знаках препинания, голос говорящего.
from engine import prefs

PAUSE = {".": 0.22, "!": 0.22, "?": 0.22, ",": 0.09, ":": 0.12, ";": 0.12, "—": 0.1, "…": 0.25}


class Typer:
    def __init__(self, speaker=None):
        self.speaker = speaker
        self.text, self.shown, self.wait = "", 0.0, 0.0
        self.quoted, self.key = False, None

    def set(self, text, key=None):
        """Новая реплика: печатаем с начала. key - чтобы повторить ту же фразу после нового хода."""
        if text == self.text and key == self.key:
            return
        self.text, self.shown, self.wait, self.key = text, 0.0, 0.0, key
        self.quoted = False
        if prefs.chars_per_second() == 0:
            self.shown = len(text)

    @property
    def done(self):
        return self.shown >= len(self.text)

    def skip(self):
        """Допечатать сразу. Возвращает True, если было что допечатывать."""
        was = not self.done
        self.shown = len(self.text)
        return was

    def visible(self):
        return self.text[:int(self.shown)]

    def update(self, dt):
        speed = prefs.chars_per_second()
        if self.done or speed == 0:
            self.shown = len(self.text)
            return
        if self.wait > 0:
            self.wait -= dt
            return
        has_quotes = "«" in self.text
        start = int(self.shown)
        self.shown = min(len(self.text), self.shown + speed * dt)
        new = self.text[start:int(self.shown)]
        for i, ch in enumerate(new):
            if ch == "«":
                self.quoted = True
            elif ch == "»":
                self.quoted = False
            if ch in PAUSE and (i == len(new) - 1):
                self.wait = PAUSE[ch]
        if self.speaker:
            self.speaker.on_chars(new, self.quoted or not has_quotes)
