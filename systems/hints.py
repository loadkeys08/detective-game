# Что можно сделать с объектом на карте (без pygame): тип значка и состояние.
# Состояния: "new" - есть что-то новое, "idle" - пока нечего, "done" - всё выжато.
import content
from systems.dialogue import Conversation

SEARCH_ITEMS = ("s_mask", "s_pantyhose", "s_crowbar", "s_cuffs", "s_icepick", "s_bags", "s_sheet")


def npc_state(st, npc_id):
    A = content.act
    if npc_id in A.DUELS:
        topics = A.DUELS[npc_id]["topics"]
        asked = st.asked.get("duel_" + npc_id, set())
        if st.cooldown.get(npc_id, -1) > st.day:
            return "idle"                       # сегодня говорить не будет
        if any(i not in asked and st.has(t.get("requires", [])) for i, t in enumerate(topics)):
            return "new"
        return "done" if len(asked) == len(topics) else "idle"
    conv = Conversation(A.NPCS[npc_id], st)
    if len(conv.asked) >= len(conv.topics):
        return "done"
    return "new" if conv.status(conv.next_index()) == "open" else "idle"


def spot_state(st, action):
    """Точки действия: машина, картотека, ордер и т.п."""
    A = content.act
    if action == "travel":
        return "idle"
    if action == "report":                      # доклад горит, когда главные нити закрыты
        from systems import leads
        return "new" if leads.goal(st) is None else "idle"
    if action == "records":
        free = [r for r, q in A.REQUESTS.items() if st.has(q["requires"]) and r not in st.requests
                and st.chapter in q.get("chapters", (st.chapter,))]
        return "new" if free else "idle"
    done = {"warrant": "u_warrant" in st.clues, "lineup": "u_lineup" in st.clues,
            "arrest": "u_arrest" in st.clues, "ledger": "ledger_done" in st.flags,
            "manhunt": "u3_caught" in st.clues,
            "search": all(c in st.clues for c in SEARCH_ITEMS)}
    if done.get(action):
        return "done"
    ready = {"ledger": "u3_ledger" in st.clues,
             "search": "u_plain" in st.clues or "u_consent" in st.clues,
             "arrest": sum(c in st.clues for c in SEARCH_ITEMS) >= 3}
    return "new" if ready.get(action, True) else "idle"


def entity_info(st, e):
    """(значок, состояние) для объекта или None, если он не подсвечивается."""
    if not getattr(e, "interactive", True):
        return None
    kind = type(e).__name__
    if kind == "Npc":
        return "talk", npc_state(st, e.id)
    if kind == "Pickup":
        o = content.act.OBJECTS.get(e.id, {})
        if e.id in st.opened:
            return "look", "done"
        return "look", ("new" if st.has(o.get("requires", [])) else "idle")
    if kind == "Spot":
        icon = "car" if e.action == "travel" else "file"
        return icon, spot_state(st, e.action)
    return None
