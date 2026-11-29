# Куда можно поехать в акте III. chapters - в каких главах место доступно.
PLACES = {
    "hq3": dict(name="Управление шерифа округа", blurb="Уоллис, Кирби, картотека.", requires=[],
                kind="place", chapters=(1, 2, 3)),
    "lodge": dict(name="Гостиница «Сильвер-Лодж»", blurb="Холл, бар, стойка регистрации.",
                  requires=["u3_case"], kind="place", chapters=(1,)),
    "lodge_night": dict(name="Ночью: служебный двор гостиницы", blurb="Осмотр с фонарём. Батарея на 75 секунд.",
                        requires=["u3_man_hall"], kind="dark", level="lodge_night", chapters=(1,)),
    "pass": dict(name="Дорога на перевал", blurb="Где нашли Кэрол Эндрюс в марте.",
                 requires=["u3_road"], kind="place", chapters=(1,)),
    "court": dict(name="Окружной суд", blurb="Зал заседаний и библиотека.", requires=["u3_selfdef"],
                  kind="place", chapters=(2,)),
    "library": dict(name="Библиотека суда", blurb="Там, где подсудимый работает без наручников.",
                    requires=["u3_library"], kind="place", chapters=(2,)),
    "jail3": dict(name="Окружная тюрьма", blurb="Камера и комната для свиданий.", requires=["u3_selfdef"],
                  kind="place", chapters=(2,)),
    "ridge": dict(name="Хребет над городом", blurb="Поиск по секторам.", requires=["u3_escape"],
                  kind="place", chapters=(3,)),
}
ORDER = ["hq3", "lodge", "lodge_night", "pass", "court", "library", "jail3", "ridge"]
