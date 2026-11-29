# Сопоставление улик в блокноте: две записи вместе дают новый вывод.
import content


def pair_key(a, b):
    return tuple(sorted((a, b)))


def table():
    return getattr(content.act, "LINKS", {})


def known(state):
    """Сколько связей уже найдено и сколько их всего."""
    return len([k for k in state.linked if tuple(k) in table()]), len(table())


def try_link(state, a, b):
    """Возвращает (id новой улики, текст вывода) или (None, текст отказа)."""
    if a == b:
        return None, "Одна и та же запись."
    key = pair_key(a, b)
    link = table().get(key)
    if not link:
        return None, "Эти две записи ничего не дают друг другу."
    if key in [tuple(k) for k in state.linked]:
        return None, "Этот вывод уже записан."
    state.linked.append(list(key))
    state.add_clue(link["gives"])
    return link["gives"], link["say"]


def pending(state):
    """Связи, которые ещё можно свести: обе улики есть, а вывода нет."""
    done = [tuple(k) for k in state.linked]
    return [k for k, v in table().items()
            if k not in done and all(c in state.clues for c in k)]
