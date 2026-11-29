# Куда можно поехать на машине. requires - улики, которые открывают место.
# kind: place (обычная карта), dark (ночной осмотр с фонарём), tail (слежка).
# hide_flag: если событие произошло, пункт пропадает.
PLACES = {
    "street": dict(name="Университетский район", blurb="Участок, кофейня, кампус.", requires=[], kind="place"),
    "lake": dict(name="Озеро Уоллис", blurb="Парк у воды, место исчезновения 14 июля.",
                 requires=["case_file"], kind="place"),
    "dorm": dict(name="Общежитие на Третьей", blurb="Проулок, где 1 июня пропала студентка.",
                 requires=["case_file"], kind="place"),
    "clinic": dict(name="Центр помощи по телефону", blurb="Ночная линия доверия.",
                   requires=["ann_call"], kind="place"),
    "apartment": dict(name="Квартира Лиз Кэмпбелл", blurb="Район Саут-Парк.", requires=["ann_name"], kind="place"),
    "dorm_night": dict(name="Ночью: проулок за общежитием", blurb="Осмотр с фонарём. Батарея на 75 секунд.",
                       requires=["jill"], kind="dark", level="dorm_night"),
    "tail_franks": dict(name="Ночью: слежка за Фрэнксом", blurb="Проверить, чист ли «Тедди».",
                        requires=["records_ted"], kind="tail", case="franks", level="street_night",
                        hide_flag="franks_done"),
    "tail_mitchell": dict(name="Ночью: слежка за Артуром", blurb="Проследить, куда идёт Митчелл.",
                          requires=["ann_name", "liz_call"], kind="tail", case="mitchell", level="street_night",
                          hide_flag="mitchell_done"),
}
ORDER = ["street", "lake", "dorm", "clinic", "apartment", "dorm_night", "tail_franks", "tail_mitchell"]
