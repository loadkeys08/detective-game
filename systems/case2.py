# Логика акта II (без pygame): доказательства, ходатайство об ордере, опознание, концовка.
import content
from content.act2.endings import PROOFS, STRONG, TAINTED

WHO = {"u_kathy": "kathy", "u_lowell": "lowell", "u_donna": "donna", "u_busboy": "tommy", "u_couple": "wells",
       "u_paul": "paul", "u_lou": "lou", "u_tim": "tim", "u_guard": "folk", "u_grange": "grange",
       "u_tail": "you", "u_diary": "mel", "u_canyon_road": "abe", "j_": "mitch", "u_consent": "mitch",
       "u_stop_lie": "mitch", "u_harper": "harper", "u_price": "price", "u_plain": "you"}


def who(cid):
    for p, w in WHO.items():
        if cid.startswith(p):
            return w
    return cid


def usable(state):
    """Улики для доказательств: найденное при обыске без ордера не считается."""
    tainted = [] if "u_warrant" in state.clues else TAINTED
    return [c for c in state.clues if c not in tainted]


def proofs(state):
    ok, got = set(usable(state)), []
    for pid, p in PROOFS.items():
        if "sets" in p and any(all(c in ok for c in g) for g in p["sets"]):
            got.append(pid)
        elif "any_n" in p:
            n, ids = p["any_n"]
            if sum(c in ok for c in ids) >= n:
                got.append(pid)
    return got


def arrested(state):
    return "u_arrest" in state.clues


def evaluate(state):
    if not arrested(state):
        return "escaped"
    return "strong" if len(proofs(state)) >= STRONG else "weak"


def report(state):
    got = proofs(state)
    lines = [f"Доказательств собрано: {len(got)} из {len(PROOFS)} (нужно {STRONG} для обвинения)."]
    for pid in PROOFS:
        lines.append(("  [x] " if pid in got else "  [ ] ") + PROOFS[pid]["name"])
    if "u_entry" in state.clues and "u_warrant" not in state.clues:
        lines.append("Комнату обыскали по согласию хозяйки, без ордера: адвокат оспорит найденное.")
    if "alerted" in state.flags:
        lines.append("Митчелл заметил слежку у юрфака и стал осторожнее.")
    if "lure_missed" in state.flags:
        lines.append("Вы видели значок, но не успели вмешаться: студентка ушла с ним к машине.")
    lines.append(f"Улик в блокноте: {len(state.clues)} из {len(content.act.CLUES)}.")
    return lines


# --- Ходатайство об ордере ---
def warrant_check(state, picked):
    """Вердикт судьи Тейлора. Возвращает (одобрено, строки замечаний)."""
    notes = []
    kinds = [content.act.CLUES[c]["kind"] for c in picked]
    names = any(content.act.CLUES[c]["names"] for c in picked)
    thing = sum(k in ("phys", "rec") for k in kinds)
    people = len({who(c) for c, k in zip(picked, kinds) if k == "wit"})
    hear = sum(k == "hear" for k in kinds)
    if not picked:
        return False, ["Вы принесли пустую папку."]
    if thing < 1:
        notes.append("Нет вещи или лабораторного результата.")
    if people < 2:
        notes.append("Нужны показания двух независимых людей: слова одного человека судья считает за одно.")
    if not names:
        notes.append("Ни одна бумага не называет имя.")
    if hear:
        notes.append("Слухи судья выбросил, не читая.")
    return (not notes), notes


# --- Опознание ---
LINEUP = [  # пробор, голос, рост, полоса на запястье, сложение
    dict(part="center", voice="soft", height="tall", strip=True, build="athletic"),     # он
    dict(part="center", voice="sharp", height="tall", strip=False, build="heavy"),
    dict(part="side", voice="soft", height="tall", strip=True, build="athletic"),
    dict(part="center", voice="soft", height="short", strip=False, build="athletic"),
    dict(part="side", voice="sharp", height="medium", strip=False, build="thin"),
    dict(part="center", voice="soft", height="tall", strip=False, build="heavy"),
]
TRUE_ONE = 0
FEATS = {   # какие приметы открывают улики Кэти
    "part": ["u_kathy_face", "u_lowell_face"], "build": ["u_kathy_face"], "height": ["u_kathy_face"],
    "voice": ["u_kathy_slip", "u_kathy_face"], "strip": ["u_kathy_cuffs", "u_tim"],
}
FEAT_NAME = {"part": "Пробор по центру", "voice": "Мягкий, слишком правильный голос", "height": "Выше среднего",
             "strip": "Светлая полоса на левом запястье", "build": "Спортивная фигура"}


def known_feats(state):
    return [f for f, ids in FEATS.items() if any(c in state.clues for c in ids)]


def candidate_matches(state, idx):
    """Сколько известных примет совпадает у кандидата idx."""
    t = LINEUP[TRUE_ONE]
    return sum(LINEUP[idx][f] == t[f] for f in known_feats(state))
