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
        raw = random.random() * 2 - 1
        prev = prev * 0.6 + raw * 0.4        # сглаживаем: убираем резкий свист
        out.append(0.35 * prev * math.sin(math.pi * i / n))
    return out


def _noise(dur, lowpass=0.5, vol=0.5, decay=0.0, tremolo=0.0):
    """Шум: lowpass - сглаживание (меньше - глуше), decay - затухание, tremolo - дрожание."""
    n, prev, out = int(dur * _rate), 0.0, []
    for i in range(n):
        t = i / _rate
        prev = prev * (1 - lowpass) + (random.random() * 2 - 1) * lowpass
        env = math.exp(-decay * t) * (1 - tremolo + tremolo * (0.5 + 0.5 * math.sin(2 * math.pi * 7 * t)))
        out.append(vol * prev * env)
    return out


def _heart():
    """Два глухих удара сердца: тревога при слежке."""
    out = _note(58, 0.16, 0.9, decay=22, attack=0.004)
    out += [0.0] * int(0.1 * _rate) + _note(50, 0.2, 0.7, decay=18, attack=0.004)
    return out + [0.0] * int(0.25 * _rate)


def _phone():
    """Звонок старого телефона."""
    out = []
    for ring in range(2):
        n = int(0.5 * _rate)
        for i in range(n):
            t = i / _rate
            am = 0.5 + 0.5 * math.sin(2 * math.pi * 22 * t)
            out.append(0.35 * am * (math.sin(2 * math.pi * 440 * t) + math.sin(2 * math.pi * 480 * t)) / 2)
        out += [0.0] * int(0.35 * _rate)
    return out


def _rain_loop():
    """Ровный шум дождя: зациклен, поэтому ровно две секунды."""
    return _noise(2.0, lowpass=0.55, vol=0.22)


def _build_effects():
    _sounds["heart"] = _to_sound(_heart())
    _sounds["thunder"] = _to_sound(_noise(2.6, 0.04, 0.9, decay=1.6))
    _sounds["phone"] = _to_sound(_phone())
    _sounds["creak"] = _to_sound(_noise(0.5, 0.07, 0.6, decay=5, tremolo=0.7))
    _sounds["whisper"] = _to_sound(_noise(1.1, 0.3, 0.3, decay=1.5, tremolo=0.8))
    _sounds["alarm"] = _to_sound(_join([_note(300, 0.12, 0.5, 4), _note(250, 0.25, 0.5, 3)]))
    _sounds["click_flash"] = _to_sound(_note(1500, 0.03, 0.4, decay=60))
    _sounds["rain"] = _to_sound(_rain_loop())
    _sounds["click"] = _to_sound(_note(900, 0.04, 0.35, decay=40))
    _sounds["tick"] = _to_sound(_note(1250, 0.03, 0.12, decay=70))          # вошли в зону действия
    _sounds["sonar"] = _to_sound(_note(420, 0.5, 0.22, 5))       # волна «Осмотреться»
    _sounds["type"] = _to_sound(_noise(0.025, 0.9, 0.35, decay=120))         # клавиша машинки
    _sounds["bell"] = _to_sound(_note(2100, 0.5, 0.18, decay=7))             # звонок каретки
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
        pygame.mixer.set_reserved(3)      # 0 - музыка, 1 - дождь, 2 - голоса: эффекты их не займут
        _enabled = True
    except (pygame.error, AttributeError):
        _enabled = False


def play(name):
    if _enabled and name in _sounds:
        _sounds[name].play()


def start_music():
    if _enabled and _music_on:
        _music_channel.play(_music, loops=-1)


def stop_music():
    if _enabled:
        _music_channel.stop()


_ambient = None


def ambient(name):
    """Фоновый шум на втором канале: 'rain' или None (тишина)."""
    global _ambient
    if not _enabled or name == _ambient:
        return
    _ambient = name
    ch = pygame.mixer.Channel(1)
    if name and name in _sounds:
        _sounds[name].set_volume(0.5)
        ch.play(_sounds[name], loops=-1)
    else:
        ch.stop()


_duck = 0.0               # сколько ещё секунд приглушать фон под голос
_level = 1.0              # текущая громкость фона (1.0 - обычная)
DUCK_TO = 0.3             # до какой доли стихают музыка и дождь, пока персонаж говорит


def duck(seconds=0.35):
    """Персонаж говорит: музыка и дождь ненадолго стихают, чтобы голос было слышно."""
    global _duck
    _duck = max(_duck, seconds)


def update(dt):
    """Плавно опускает и возвращает громкость фона (вызывается каждый кадр)."""
    global _duck, _level
    if not _enabled:
        return
    _duck = max(0.0, _duck - dt)
    target = DUCK_TO if _duck > 0 else 1.0
    step = dt * (6.0 if target < _level else 1.5)        # стихает быстро, возвращается мягко
    _level = max(target, _level - step) if target < _level else min(target, _level + step)
    pygame.mixer.Channel(0).set_volume(_level)
    pygame.mixer.Channel(1).set_volume(_level)


def set_music(on):
    """Включить или выключить музыку по настройке."""
    global _music_on
    _music_on = bool(on)
    if _enabled and not _music_on:
        _music_channel.stop()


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
