# Выбор акта: content.act хранит данные текущего акта (улики, люди, места...).
import importlib

KEEP = ("evaluate", "report", "on_tail", "BoardScene", "chapter_result")


class _Act:
    N = 0


act = _Act()
_set = []          # что положили в act в прошлый раз: при смене акта это стирается


def select(n):
    """Подключает данные акта n: модуль content/actN/pack.py."""
    global _set
    pack = importlib.import_module(f"content.act{n}.pack")
    for k in _set:                                  # чистим прошлый акт, чтобы не осталось хвостов
        if hasattr(act, k):
            delattr(act, k)
    _set = [k for k in vars(pack) if k.isupper() or k in KEEP]
    for k in _set:
        setattr(act, k, getattr(pack, k))
    act.N = n
