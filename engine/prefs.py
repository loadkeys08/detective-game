# Настройки игрока: экран, музыка, голоса, скорость текста. Хранятся в settings.json рядом с игрой.
import json

FILE = "settings.json"
DEFAULTS = {"fullscreen": True, "music": True, "voices": True, "text_speed": 1}
SPEEDS = [("Медленно", 32), ("Обычно", 55), ("Быстро", 110), ("Сразу", 0)]   # букв в секунду, 0 - сразу

data = dict(DEFAULTS)


def load():
    try:
        with open(FILE, encoding="utf-8") as f:
            data.update({k: v for k, v in json.load(f).items() if k in DEFAULTS})
    except (OSError, ValueError):
        pass


def save():
    try:
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
    except OSError:
        pass


def get(key):
    return data.get(key, DEFAULTS[key])


def set(key, value):
    data[key] = value
    save()


def chars_per_second():
    return SPEEDS[get("text_speed")][1]
