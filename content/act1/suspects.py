# Приметы преступника и подозреваемые.
# truth - как на самом деле. reveal - какие улики открывают этот признак игроку.
# ted/vw/injury: True - подходит, False - нет, "fake" - подходит, но травма мнимая.
FEATURES = {
    "ted": "Называет себя «Тед»",
    "vw": "Светлый «Фольксваген-жук»",
    "injury": "Перевязь, гипс или костыли",
    "young": "Лет 25-30, приятная внешность",
}
FEATURE_ORDER = ["ted", "vw", "injury", "young"]

SUSPECTS = {
    "mitchell": dict(
        name="Артур Митчелл", age=27, bio="Студент-юрист, волонтёр на кризисной линии.",
        appear=["records_ted", "records_vw", "ann_name"],
        truth=dict(ted=True, vw=True, injury="fake", free=True),
        reveal=dict(ted=["records_ted", "ann_name"], vw=["records_vw", "ann_name"],
                    injury=["records_med", "liz_crutches", "tail_sling"], free=["ann_shift", "liz_day", "shift_log"]),
        cleared=[]),
    "barrow": dict(
        name="Теодор Бэрроу", age=41, bio="Повар кофейни «Бин».",
        appear=["records_ted"],
        truth=dict(ted=True, vw=False, injury=False, free=False),
        reveal=dict(ted=["records_ted"], vw=["barrow_truck", "records_vw"], injury=["records_med"],
                    free=["barrow_cleared"]),
        cleared=["barrow_cleared"]),
    "franks": dict(
        name="Эдвард «Тедди» Фрэнкс", age=24, bio="Клерк в университетской библиотеке.",
        appear=["records_ted"],
        truth=dict(ted=True, vw=False, injury=False, free=True),
        reveal=dict(ted=["records_ted"], vw=["records_vw"], injury=["records_med"],
                    free=["franks_cleared"]),
        cleared=["franks_cleared"]),
    "crow": dict(
        name="Рик Кроу", age=22, bio="Студент-физик, белый «Жук».",
        appear=["records_vw", "crow_witness"],
        truth=dict(ted=False, vw=True, injury=False, free=False),
        reveal=dict(ted=["records_ted"], vw=["records_vw"], injury=["records_med", "crow_witness"],
                    free=["crow_cleared"]),
        cleared=["crow_cleared"]),
    "holz": dict(
        name="Дейл Хольц", age=33, bio="Механик, тёмно-коричневый «Жук».",
        appear=["records_vw"],
        truth=dict(ted=False, vw=False, injury=False, free=True),
        reveal=dict(ted=["records_ted"], vw=["records_vw"], injury=["records_med"], free=[]),
        cleared=[]),
    "gann": dict(
        name="Уолтер Гэнн", age=38, bio="Рабочий, сломал руку в июне.",
        appear=["records_med", "gann_said"],
        truth=dict(ted=False, vw=False, injury=True, free=False),
        reveal=dict(ted=["records_ted"], vw=["records_vw"], injury=["records_med"],
                    free=["gann_cleared"]),
        cleared=["gann_cleared"]),
}
SUSPECT_ORDER = ["mitchell", "barrow", "franks", "crow", "holz", "gann"]
