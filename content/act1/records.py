# Запросы в картотеку: стоят дней, ответ приходит позже. requires - нужные улики.
REQUESTS = {
    "ted": dict(title="Наводки на имя «Тед»", requires=["nora"], days=4, gives=["records_ted"],
                text="Выбрать из журнала звонков всех, кто назван Тедом или похожим именем."),
    "vw": dict(title="Реестр светлых «Жуков»", requires=["earl"], days=4, gives=["records_vw"],
               text="Список владельцев светлых «Фольксвагенов-жуков» в округе."),
    "med": dict(title="Больницы: травмы рук и ног", requires=["nora"], days=4, gives=["records_med"],
                text="Все обращения с переломами и растяжениями за июнь и июль."),
    "shift": dict(title="Табель кризисной линии", requires=["ann_name"], days=3, gives=["shift_log"],
                  text="Кто выходил на ночные смены 14 июля."),
}
