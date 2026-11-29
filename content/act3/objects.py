# Предметы акта III: условие осмотра, награда, тексты.
def Obj(gives, requires=None, denied="", done="Здесь уже всё осмотрено."):
    return {"requires": requires or [], "gives": gives, "denied": denied, "done": done}


OBJECTS = {
    "bucket": Obj("u3_bucket", done="Ведёрко уже в пакете."),
    "tracks3": Obj("u3_tracks", done="Слепок уже снят."),
    "key14": Obj("u3_key14", done="Ключ уже у вас."),
    "cast3": Obj("u3_tire3", ["u3_road"], "Сначала нужно понять, где именно её нашли.", "Слепок уже снят."),
    "window3": Obj("u3_sign_window", ["u3_library"], "Библиотека закрыта для посторонних.",
                   "Вы уже осмотрели окно."),
    "shelf3": Obj("u3_sign_books", ["u3_library"], "Формуляры выдаёт библиотекарь.",
                  "Формуляр уже просмотрен."),
}
