# Логика расследования (без pygame): приметы, подозреваемые, доказательства, концовка.
from content.act1.clues import CLUES
from content.act1.endings import PROOFS, STRONG
from content.act1.suspects import FEATURE_ORDER, SUSPECT_ORDER, SUSPECTS


def sources(state, feat):
    """Независимые источники, которые подтверждают примету (ненадёжные не считаются)."""
    found = set()
    for cid in state.clues:
        c = CLUES[cid]
        if feat in c.get("feat", []) and not c.get("weak"):
            found.add(c.get("src", cid))
    return found


def feature_level(state, feat):
    """0 - нет данных, 1 - один источник (слух), 2 - подтверждено двумя и больше."""
    n = len(sources(state, feat))
    return 2 if n >= 2 else n


def visible_suspects(state):
    return [s for s in SUSPECT_ORDER if any(c in state.clues for c in SUSPECTS[s]["appear"])]


def cell(state, sid, attr):
    """Что игрок знает о признаке: None (неизвестно), True, False или 'fake'."""
    s = SUSPECTS[sid]
    if attr in ("ted", "vw", "injury", "free") and any(c in state.clues for c in s["reveal"][attr]):
        return s["truth"][attr]
    return None


def young(sid):
    return 22 <= SUSPECTS[sid]["age"] <= 32


def cleared(state, sid):
    return any(c in state.clues for c in SUSPECTS[sid]["cleared"])


def matches(state, sid):
    """(совпадения, расхождения) по подтверждённым приметам, которые игрок уже знает."""
    ok = bad = 0
    for f in FEATURE_ORDER:
        if feature_level(state, f) < 2:
            continue
        v = young(sid) if f == "young" else cell(state, sid, f)
        if v is None:
            continue
        ok, bad = (ok + 1, bad) if v else (ok, bad + 1)
    return ok, bad


def proofs(state):
    """Доказательства против Митчелла, которые игрок уже собрал."""
    got = []
    for pid, p in PROOFS.items():
        if "sets" in p and any(state.has(group) for group in p["sets"]):
            got.append(pid)
        elif "any_n" in p:
            n, ids = p["any_n"]
            if sum(c in state.clues for c in ids) >= n:
                got.append(pid)
    return got


def evaluate(state):
    """Концовка по выбранному списку: good, weak, miss или empty."""
    if not state.shortlist:
        return "empty"
    if "mitchell" not in state.shortlist:
        return "miss"
    return "good" if len(proofs(state)) >= STRONG else "weak"


def report(state):
    """Короткий итог для экрана концовки: строки текста."""
    lines = []
    for sid in state.shortlist:
        if cleared(state, sid):
            lines.append(f"В списке {SUSPECTS[sid]['name']}, у которого есть алиби. Зря потрачено время.")
    got = proofs(state)
    lines.append(f"Доказательств против Митчелла собрано: {len(got)} из {len(PROOFS)}.")
    for pid in PROOFS:
        lines.append(("  [x] " if pid in got else "  [ ] ") + PROOFS[pid]["name"])
    if "lure_missed" in state.flags:
        lines.append("Вы видели, как он увёл студентку за угол, и не успели вмешаться. Утром в газете ещё одно "
                     "заявление.")
    if "alerted" in state.flags:
        lines.append("Артур заметил слежку и стал осторожнее. Он уехал раньше срока.")
    if "watcher" in state.flags:
        lines.append("Силуэт в проулке так и остался загадкой.")
    lines.append(f"Улик в блокноте: {len(state.clues)} из {len(CLUES)}. Дней прошло: {state.day}.")
    return lines
