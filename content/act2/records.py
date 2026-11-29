# Запросы в картотеку акта II. chapters - в каких главах доступны.
def R(title, requires, days, gives, text, chapters):
    return dict(title=title, requires=requires, days=days, gives=gives, text=text, chapters=chapters)


REQUESTS = {
    "wash": R("Телеграмма в Сиэтл", ["u_file"], 3, ["u_wash"],
              "Сверить приметы и способ с делами в Вашингтоне.", (1,)),
    "plates": R("Реестр светлых «Жуков»", ["u_busboy", "u_access"], 4, ["u_plates", "u_name"],
                "Владельцы по номерам на «DBC» и по описанию.", (1,)),
    "lab_tire": R("Лаборатория: слепок шины", ["u_tire", "u_access"], 3, ["u_lab_tire"],
                  "Определить машину по колее.", (1,)),
    "lab_gauze": R("Лаборатория: гипсовый бинт", ["u_gauze", "u_access"], 3, ["u_lab_gauze"],
                   "Сравнить с находкой у озера Уоллис.", (1,)),
    "card": R("Квитанция «Тексако»", ["u_receipt", "u_access"], 4, ["u_card"],
              "Установить владельца кредитной карточки.", (1,)),
    "lab_key": R("Лаборатория: ключ и наручники", ["u_key", "u_cuffs"], 3, ["u_lab_key"],
                 "Подходит ли найденный ключ к наручникам.", (2,)),
    "lab_badge": R("Лаборатория: самодельный значок", ["u_badge_case"], 3, ["u_lab_badge"],
                   "Откуда картон, фольга и клей.", (2,)),
    "plate_match": R("Сверка номеров", ["u_couple_plate", "u_busboy"], 3, ["u_plate_match"],
                     "Сопоставить показания о номере «Жука».", (2,)),
}
