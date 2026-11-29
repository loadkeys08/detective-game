# Предметы, которые можно осмотреть: условие, награда, текст при отказе.
OBJECTS = {
    "wardrobe": {
        "requires": ["liz_permit"], "gives": "liz_crutches",
        "denied": "Без разрешения хозяйки рыться в шкафу нельзя.",
        "done": "Здесь уже всё осмотрено.",
    },
    "booth": {
        "requires": ["earl_lie"], "gives": "earl_tickets",
        "denied": "Обычная будка. Без причины в ней рыться нечего.",
        "done": "Квитанции уже в блокноте.",
    },
    "tip": {"requires": [], "gives": "scene_tip", "denied": "", "done": "Следы уже осмотрены."},
    "plaster": {"requires": [], "gives": "scene_plaster", "denied": "", "done": "Бак уже осмотрен."},
    "hairpin": {"requires": [], "gives": "scene_hairpin", "denied": "", "done": "Заколка уже у вас."},
    "butts": {"requires": [], "gives": "scene_butts", "denied": "", "done": "Окурки уже осмотрены."},
}
