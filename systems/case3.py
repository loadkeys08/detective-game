# Логика акта III: доказательства, суд, поиск в горах, концовка.
import content
from content.act3.endings import PROOFS, STRONG

TAINTED = []            # в акте III всё добыто законно: обыск был по ордеру Юты


def proofs(state):
    got = []
    for pid, p in PROOFS.items():
        if "sets" in p and any(all(c in state.clues for c in g) for g in p["sets"]):
            got.append(pid)
        elif "any_n" in p:
            n, ids = p["any_n"]
            if sum(c in state.clues for c in ids) >= n:
                got.append(pid)
    return got


def caught_day(state):
    for f in state.flags:
        if f.startswith("caught_day"):
            return int(f.split("caught_day")[1])
    return None


def evaluate(state):
    day = caught_day(state)
    if day is None:
        return "lost"
    from content.act3.manhunt import CAUGHT_FAST
    return "fast" if day <= CAUGHT_FAST and len(proofs(state)) >= STRONG else "slow"


def report(state):
    got = proofs(state)
    lines = [f"Доказательств собрано: {len(got)} из {len(PROOFS)} (нужно {STRONG} для крепкого дела)."]
    for pid in PROOFS:
        lines.append(("  [x] " if pid in got else "  [ ] ") + PROOFS[pid]["name"])
    day = caught_day(state)
    lines.append(f"Задержан на {day}-й день поиска." if day else "Задержать не удалось.")
    if "u3_warned" in state.clues:
        lines.append("Вы предупреждали суд о побеге: это сократило фору.")
    lines.append(f"Улик в блокноте: {len(state.clues)} из {len(content.act.CLUES)}.")
    return lines


# --- Суд ---
def session_result(state, session, picked):
    """True, если выбранные улики закрывают возражение защиты."""
    return any(all(c in picked for c in group) for group in session["wins"])
