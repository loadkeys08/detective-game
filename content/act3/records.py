# Запросы картотеки акта III.
def R(title, requires, days, gives, text, chapters):
    return dict(title=title, requires=requires, days=days, gives=gives, text=text, chapters=chapters)


REQUESTS = {
    "ledger": R("Выписка по кредитной карточке", ["u3_access"], 3, ["u3_ledger"],
                "Запросить у банка все платежи А. Т. Митчелла за январь 1975 года.", (1,)),
    "lab_hair": R("Лаборатория: волос из салона", ["u3_hair", "u3_access"], 4, ["u3_lab_hair"],
                  "Сличить волос из «Жука» с образцами Кэрол Эндрюс.", (1,)),
    "lab_tire3": R("Лаборатория: колея у обочины", ["u3_tire3", "u3_access"], 3, ["u3_lab_tire"],
                   "Сравнить слепок с покрышками машины, изъятой в Юте.", (1,)),
    "utah_file": R("Запрос в Юту: опись вещдоков", ["u3_access"], 2, ["u3_hair"],
                   "Поднять опись по машине: что лежало в салоне.", (1,)),
}
