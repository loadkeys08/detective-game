# Слежки акта I: маршруты, внешность, события и итог (улики и флаги).
from engine import audio
from systems.tail import ROUTES, STUDENT_EXIT, STUDENT_ROUTE

STUDENT = dict(skin="light", torso=64, torso_color=(150, 60, 60), hair="blond_long")
GIRL = dict(skin="light", torso=64, torso_color=(90, 140, 160), hair="long2", hair_color=(120, 70, 40))

TAILS = {
    "franks": dict(
        level="street_night", route=ROUTES["franks"], speed=105,
        look=dict(skin="light", torso=62, torso_color=(90, 100, 60), hair="short", hair_color=(100, 70, 40)),
        intro="Эдвард «Тедди» Фрэнкс вышел из библиотеки. Идите за ним, но держитесь подальше.",
        watch={"meet": "Вы видите, с кем он встретился."},
        extra=[(GIRL, (47, 16))], end_on_done=("meet", "meet_seen", "meet_missed")),
    "mitchell": dict(
        level="street_night", route=ROUTES["mitchell"], speed=105,
        look=dict(skin="light", torso=62, torso_color=(70, 84, 112), hair="dark", hair_color=(60, 44, 34)),
        intro="Артур Митчелл вышел из учебного корпуса. Идите за ним. Он оглядывается.",
        watch={"sling": "Вы видите, что он делает."}, extra=[],
        lure=dict(text="Он заговорил со студенткой. Подойдите и вмешайтесь (E).", student=(STUDENT, (53, 26)),
                  route=STUDENT_ROUTE, exit_route=STUDENT_EXIT, walker_exit=[(45, 26, 0, None), (55, 28, 0, None)])),
}


def on_tail(game, case, result, observed):
    """Итог слежки: улики, события и возвращение в светлый район."""
    import content
    CLUES = content.act.CLUES
    st = game.state
    texts = {"detected": "Он заметил вас.", "lost": "Вы потеряли его из виду. Придётся повторить.",
             "abort": "Вы отказались от слежки.", "meet_missed": "Вы не успели увидеть встречу. Придётся повторить."}
    if case == "franks":
        if result == "meet_seen":
            st.add_clue("franks_cleared")
            st.flag("franks_done")
            game.toast("Фрэнкс чист. Запись добавлена.", 4)
        else:
            game.toast(texts.get(result, "Фрэнкс заметил вас. Придётся повторить."), 4)
    else:
        saw_sling = "sling" in observed
        if result in ("intervene", "missed") and saw_sling:
            st.add_clue("tail_sling")
            st.flag("mitchell_done")
            if result == "intervene":
                st.add_clue("tail_confront")
            else:
                st.flag("lure_missed")
            game.toast("Новая запись: " + CLUES["tail_sling"]["name"], 4)
            audio.play("pickup")
        elif result == "detected":
            st.flag("alerted")
            st.flag("mitchell_done")
            game.toast("Артур обернулся и посмотрел прямо на вас. Улыбнулся. Он понял.", 5)
            audio.play("alarm")
        else:
            game.toast(texts.get(result, "Вы не увидели главного. Придётся повторить."), 4)
    st.save()
    game.back_street()
