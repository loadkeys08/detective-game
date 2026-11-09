# Звуки и музыка для игры «Холодный след».
# Все звуки создаются кодом при запуске: внешние файлы не нужны.
# Если на компьютере нет звуковой карты, игра просто работает без звука.

import array
import math
import random

import pygame

MUSIC_VOLUME = 0.35        # громкость музыки (0.0 - 1.0)
SFX_VOLUME = 0.7           # громкость эффектов (0.0 - 1.0)

_sounds = {}               # готовые эффекты по имени
_music = None              # звук музыки
_music_channel = None
_music_on = True
_enabled = False
_rate = 22050


# --- Инструменты для генерации ---
def _to_sound(samples):
    """Превращает список чисел (-1..1) в звук pygame."""
    freq, fmt, channels = pygame.mixer.get_init()
    data = array.array("h")
    for s in samples:
        v = int(max(-1.0, min(1.0, s)) * 32767)
        for _ in range(channels):      # для стерео дублируем канал
            data.append(v)
    return pygame.mixer.Sound(buffer=data.tobytes())


def _note(freq, dur, vol=0.5, decay=6.0, attack=0.005):
    """Один тон: быстрое нарастание и затухание по экспоненте."""
    n = int(dur * _rate)
    out = []
    for i in range(n):
        t = i / _rate
        env = min(t / attack, 1.0) * math.exp(-decay * t)
        out.append(vol * env * math.sin(2 * math.pi * freq * t))
    return out


def _join(parts, gap=0.0):
    """Склеивает звуки один за другим."""
    out = []
    for p in parts:
        out += p + [0.0] * int(gap * _rate)
    return out


def _freq(midi):
    """Номер ноты MIDI -> частота в герцах (69 = ля первой октавы, 440 Гц)."""
    return 440.0 * 2 ** ((midi - 69) / 12)


# --- Эффекты ---
def _step(kind):
    """Шаг: на улице больше шороха, в помещении глухой стук."""
    n = int(0.09 * _rate)
    base = 85 if kind == "wood" else 140
    noise_amount = 0.25 if kind == "wood" else 0.55
    out = []
    for i in range(n):
        t = i / _rate
        env = math.exp(-t * 45)
        tone = math.sin(2 * math.pi * base * t)
        noise = (random.random() * 2 - 1) * noise_amount
        out.append(0.45 * env * (0.6 * tone + noise))
    return out


def _door():
    n = int(0.28 * _rate)
    out = []
    for i in range(n):
        t = i / _rate
        thud = math.sin(2 * math.pi * 70 * t) * math.exp(-t * 12)
        creak = (random.random() * 2 - 1) * math.exp(-t * 22) * 0.4
        out.append(0.6 * (thud + creak))
    return out


def _page():
    """Шелест страницы блокнота: короткий шум, который стихает."""
    n = int(0.14 * _rate)
    out = []
    prev = 0.0
    for i in range(n):
        t = i / _rate
        raw = random.random() * 2 - 1
        prev = prev * 0.6 + raw * 0.4        # сглаживаем: убираем резкий свист
        out.append(0.35 * prev * math.sin(math.pi * i / n))
    return out


def _build_effects():
    _sounds["click"] = _to_sound(_note(900, 0.04, 0.35, decay=40))
    _sounds["blip"] = _to_sound(_note(540, 0.06, 0.3, decay=25))
    _sounds["pickup"] = _to_sound(_join([_note(660, 0.14, 0.4, 9), _note(880, 0.30, 0.4, 7)]))
    _sounds["door"] = _to_sound(_door())
    _sounds["page"] = _to_sound(_page())
    _sounds["step_wood"] = _to_sound(_step("wood"))
    _sounds["step_street"] = _to_sound(_step("street"))
    win = [_note(_freq(m), 0.22, 0.4, 5) for m in (60, 64, 67)] + [_note(_freq(72), 0.7, 0.4, 3)]
    _sounds["win"] = _to_sound(_join(win))
    lose = [_note(_freq(m), 0.32, 0.4, 4) for m in (64, 62, 59)] + [_note(_freq(55), 0.8, 0.4, 3)]
    _sounds["lose"] = _to_sound(_join(lose))
    for s in _sounds.values():
        s.set_volume(SFX_VOLUME)


# --- Музыка: медленный нуар-цикл (ля минор) ---
def _build_music():
    chord_len = 4.0
    # (бас, три ноты аккорда): Am - F - Dm - E
    chords = [(45, (57, 60, 64)), (41, (53, 57, 60)), (38, (50, 53, 57)), (40, (52, 56, 59))]
    total = int(chord_len * len(chords) * _rate)
    buf = [0.0] * total

    def add(start, samples):
        for i, v in enumerate(samples):
            buf[(start + i) % total] += v        # % total: хвост переходит в начало цикла

    for k, (bass, notes) in enumerate(chords):
        start = int(k * chord_len * _rate)
        # бас: протяжная нота
        add(start, _note(_freq(bass), chord_len + 0.5, 0.22, decay=0.5, attack=0.05))
        # подложка: три мягких тона с плавным входом и выходом
        for m in notes:
            f = _freq(m)
            n = int((chord_len + 1.0) * _rate)
            pad = []
            for i in range(n):
                t = i / _rate
                env = min(t / 1.0, 1.0) * min((chord_len + 1.0 - t) / 1.0, 1.0)
                pad.append(0.05 * env * (math.sin(2 * math.pi * f * t)
                                         + 0.3 * math.sin(4 * math.pi * f * t)))
            add(start, pad)
        # редкие звуки «пианино» над аккордом
        pattern = (0, 2, 1, 2, 0, 1, 2, 1)
        for j, idx in enumerate(pattern):
            at = start + int(j * 0.5 * _rate)
            add(at, _note(_freq(notes[idx] + 12), 1.2, 0.07, decay=3.5, attack=0.01))
    return _to_sound(buf)


# --- Управление ---
def init():
    """Готовит звук. Если не получилось, игра идёт без звука."""
    global _enabled, _rate, _music, _music_channel
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(22050, -16, 1, 512)
        freq, fmt, channels = pygame.mixer.get_init()
        if fmt != -16:
            return
        _rate = freq
        random.seed(3)
        _build_effects()
        _music = _build_music()
        _music.set_volume(MUSIC_VOLUME)
        _music_channel = pygame.mixer.Channel(0)
        _enabled = True
    except (pygame.error, AttributeError):
        _enabled = False


def play(name):
    if _enabled and name in _sounds:
        _sounds[name].play()


def start_music():
    if _enabled and _music_on:
        _music_channel.play(_music, loops=-1)


def toggle_music():
    """Включает и выключает музыку (клавиша M)."""
    global _music_on
    if not _enabled:
        return
    _music_on = not _music_on
    if _music_on:
        _music_channel.play(_music, loops=-1)
    else:
        _music_channel.stop()


def is_on():
    return _enabled and _music_on
