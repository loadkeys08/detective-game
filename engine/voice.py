# «Бормотание» персонажей: короткие слоги-гласные синхронно с печатью текста.
# У каждого свой голос: высота зависит от внешности (борода, длинные волосы, седина) и имени.
import math
import random

import pygame

from engine import audio, prefs

VOWELS = {"a": (760, 1250), "o": (520, 880), "u": (360, 760), "e": (520, 1750), "y": (420, 1450)}
BANKS = (88, 104, 122, 142, 166, 194, 226, 262)      # высоты голосов (Гц)
SYL = 0.085                                           # длина слога, секунды
_bank = {}                                            # высота -> список звуков слогов
_channel = None


def _table(f0, vowel, size=256):
    """Один период голосового тона с формантами гласной (таблица волны)."""
    f1, f2 = VOWELS[vowel]
    harm = [h for h in range(1, 40) if h * f0 < 3600]
    gain = [math.exp(-((h * f0 - f1) / 170) ** 2) + 0.6 * math.exp(-((h * f0 - f2) / 260) ** 2) + 0.12 / h
            for h in harm]
    tab = [sum(g * math.sin(2 * math.pi * h * i / size) for h, g in zip(harm, gain)) for i in range(size)]
    peak = max(abs(x) for x in tab) or 1.0
    return [x / peak for x in tab]


def _syllable(f0, vowel, seed, tables):
    """Один слог: тон с интонацией, мягкий согласный в начале, затухание."""
    rate = audio._rate
    rnd = random.Random(seed)
    tab = tables[vowel]
    size = len(tab)
    n = int(SYL * rate)
    glide = rnd.uniform(0.94, 1.08)
    out, phase = [], 0.0
    for i in range(n):
        t, k = i / rate, i / n
        phase = (phase + size * f0 * (glide + (1 - glide) * k) / rate) % size
        v = tab[int(phase)]
        env = min(1.0, t / 0.008) * (1 - k) ** 1.6
        if t < 0.012:
            v += rnd.uniform(-1, 1) * 0.3 * (1 - t / 0.012)
        out.append(v * env)
    peak = max(abs(x) for x in out) or 1.0
    return audio._to_sound([0.9 * x / peak for x in out])     # громко, но без хрипа


def bank(pitch):
    """Слоги для ближайшей высоты (готовятся при первом обращении)."""
    p = min(BANKS, key=lambda b: abs(b - pitch))
    if p not in _bank:
        tables = {v: _table(p, v) for v in VOWELS}
        _bank[p] = [_syllable(p, v, p * 7 + i, tables) for i, v in enumerate(list(VOWELS) * 2)]
        for s in _bank[p]:
            s.set_volume(1.0)
    return _bank[p]


def warm_up():
    """Готовит все голоса заранее, чтобы первый разговор не подтормаживал."""
    if audio._enabled:
        for p in BANKS:
            bank(p)


def pitch_for(pid, look):
    """Высота голоса по внешности и имени: каждому свой тембр."""
    hair = (look or {}).get("hair", "short")
    base = 128
    if hair in ("long", "long2", "blond_long", "dark_long") or (look or {}).get("torso") == 64:
        base = 214
    if hair == "beard":
        base = 98
    color = (look or {}).get("hair_color")
    if color and min(color) > 170:                         # седые: голос ниже и глуше
        base -= 14
    jitter = (sum(map(ord, pid or "x")) % 7 - 3) * 6
    return base + jitter


class Speaker:
    """Говорит слогами, пока печатается текст. Только внутри «кавычек», если они есть."""

    def __init__(self, pid, look):
        self.pitch = pitch_for(pid, look)
        self.count = 0
        self.rnd = random.Random(pid)

    def on_chars(self, chars, quoted):
        """chars - только что напечатанные буквы, quoted - идёт ли сейчас прямая речь."""
        global _channel
        if not (audio._enabled and prefs.get("voices")) or not quoted:
            return
        for ch in chars:
            if ch.isalpha():
                self.count += 1
                if self.count % 3 == 1:
                    if _channel is None:
                        _channel = pygame.mixer.Channel(2)
                    if not _channel.get_busy() or self.count % 6 == 1:
                        p = self.pitch * self.rnd.uniform(0.93, 1.08)
                        _channel.play(self.rnd.choice(bank(p)))
                        audio.duck()                   # фон стихает, пока звучит голос
