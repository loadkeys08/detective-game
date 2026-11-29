# Предметы акта II: условие осмотра, награда, тексты.
def Obj(gives, requires=None, denied="", done="Здесь уже всё осмотрено."):
    return {"requires": requires or [], "gives": gives, "denied": denied, "done": done}


OBJECTS = {
    "tire": Obj("u_tire", done="Слепок уже снят."),
    "gauze": Obj("u_gauze", done="Бинт уже в пакете."),
    "receipt": Obj("u_receipt", done="Квитанция уже у вас."),
    "scarf": Obj("u_scarf", done="Шарф передан экспертам."),
    "cuffs": Obj("u_cuffs", ["u_nov8"], "Ящик вещдоков опечатан. Без причины его не вскрыть.",
                 "Наручники уже осмотрены."),
    "badge": Obj("u_badge_case", done="Обложка уже в пакете."),
    "matches": Obj("u_matches", done="Спички уже у вас."),
    "key": Obj("u_key", done="Ключ уже в пакете."),
    "oil": Obj("u_oil", done="Пятно уже зарисовано."),
    "ribbon": Obj("u_ribbon", done="Лента уже у вас."),
    "gaslog": Obj("u_gas_log", ["u_card"], "Журнал заправки. Без причины его не листают.", "Талон уже скопирован."),
    "map": Obj("u_map", ["u_entry"], "Комната заперта.", "Карта уже в пакете."),
    "receipts": Obj("u_receipts", ["u_entry"], "Комната заперта.", "Чеки уже в пакете."),
    "brochure": Obj("u_brochure", ["u_entry"], "Комната заперта.", "Брошюра уже в пакете."),
    "second_key": Obj("u_second_key", ["u_entry"], "Комната заперта.", "Ключ уже в пакете."),
    "window": Obj("u_plain", ["u_stop_lie"], "Сначала поговорите с водителем: нужно понять, что он скажет.",
                  "Вы уже заглянули в окно."),
}
