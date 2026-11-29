# Хроника: пока вы ездите, город живёт своей жизнью. Сводки приходят по дням.
import content


def due(state):
    """Первая непоказанная сводка, срок которой уже наступил."""
    for i, item in enumerate(getattr(content.act, "NEWS", [])):
        if i in state.news:
            continue
        if item.get("chapter", state.chapter) != state.chapter:
            continue
        if state.day >= item["day"]:
            state.news.append(i)
            return item
    return None
