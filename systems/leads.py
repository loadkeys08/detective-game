# Зацепки (без pygame): открытые нити следствия, текущая цель и места, где есть что делать.
import content


def L(id, text, where, how, req=(), done=(), done_all=(), done_req=(), done_flags=(), place=None, main=True, ch=None):
    """Описание зацепки.
    text - что известно (цель на экране), where - где искать, how - как сделать.
    req - нужные улики, done/done_all/done_req/done_flags - когда нить закрыта."""
    return dict(id=id, text=text, where=where, how=how, req=list(req), done=list(done), done_all=list(done_all),
                done_req=list(done_req), done_flags=list(done_flags), place=place, main=main, ch=ch)


def table():
    return getattr(content.act, "LEADS", [])


def closed(st, lead):
    if lead["done"] and any(c in st.clues for c in lead["done"]):
        return True
    if lead["done_all"] and all(c in st.clues for c in lead["done_all"]):
        return True
    if lead["done_req"] and all(r in st.requests for r in lead["done_req"]):
        return True
    return bool(lead["done_flags"]) and all(f in st.flags for f in lead["done_flags"])


def active(st):
    """Открытые зацепки текущей главы, в порядке списка."""
    return [lead for lead in table() if lead["ch"] in (None, st.chapter) and st.has(lead["req"]) and not closed(st,
                                                                                                                lead)]


def goal(st):
    """Главная открытая зацепка (или None)."""
    act = active(st)
    main = [lead for lead in act if lead["main"]]
    return (main or act or [None])[0]


def goal_text(st):
    g = goal(st)
    if g:
        return g["text"]
    idle = getattr(content.act, "GOAL_IDLE", "")
    return idle(st) if callable(idle) else idle


def places(st):
    """Места, куда ведут открытые зацепки (для точек на карте поездок)."""
    return {lead["place"] for lead in active(st) if lead["place"]}
