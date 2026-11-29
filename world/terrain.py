# Мягкие края грунта на траве: переходная плитка подбирается по соседям.
GRASS = (888, 889)
FILL = 973                                  # сплошная земля
EDGE = {"u": 936, "d": 979, "l": 972, "r": 974,          # трава с одной стороны
        "ul": 935, "ur": 937, "dl": 977, "dr": 978,      # внешние углы
        "ud": 981}                                       # узкая полоса: трава сверху и снизу
NICK = {"ul": 976, "ur": 975, "dl": 939, "dr": 938}      # трава заходит одним углом


def _tile(cells, c, r):
    side = "".join(s for s, (dc, dr) in (("u", (0, -1)), ("d", (0, 1)), ("l", (-1, 0)), ("r", (1, 0)))
                   if (c + dc, r + dr) not in cells)
    if side:
        return EDGE.get(side) or EDGE.get(side[:2]) or EDGE.get(side[0], FILL)
    for key, (dc, dr) in (("ul", (-1, -1)), ("ur", (1, -1)), ("dl", (-1, 1)), ("dr", (1, 1))):
        if (c + dc, r + dr) not in cells:
            return NICK[key]
    return FILL


def patch(lv, rects):
    """Грунтовая площадка или дорога с мягкими краями. rects: список (x, y, w, h)."""
    cells = set()
    for x, y, w, h in rects:
        for r in range(y, y + h):
            for c in range(x, x + w):
                if 0 <= c < lv.w and 0 <= r < lv.h:
                    cells.add((c, r))
    for c, r in cells:
        lv.ground[r][c] = _tile(cells, c, r)
    return cells


def grass(lv):
    """Ровная трава по всей карте: основа уличных карт."""
    for r in range(lv.h):
        for c in range(lv.w):
            lv.ground[r][c] = GRASS[(c + r) % 2]
