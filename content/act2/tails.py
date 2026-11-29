# Слежка акта II: ночная парковка юрфака. Маршрут идёт мимо студентки (значок) и к «Жуку».
from engine import audio

GIRL = dict(skin="light", torso=64, torso_color=(90, 140, 160), hair="long2", hair_color=(120, 70, 40))
STUDENT = dict(skin="light", torso=64, torso_color=(150, 60, 60), hair="blond_long")

ROUTE = [(6, 10, 0.5, None), (13, 14, 1.0, None), (22, 17, 0.5, None), (30, 20, 3.8, "badge"),
         (35, 21, 0.5, None), (38, 22, 0, "lure")]

TAILS = {
    "roseland": dict(
        level="law_night", route=ROUTE, speed=105,
        look=dict(skin="light", torso=62, torso_color=(70, 84, 112), hair="dark", hair_color=(60, 44, 34)),
        intro="Митчелл вышел из корпуса юрфака с портфелем. Идите за ним, держитесь подальше. Он оглядывается.",
        watch={"badge": "Вы видите, как он достаёт из кармана бумажник и показывает значок."},
        extra=[(GIRL, (31, 20))],
        lure=dict(text="Он заговорил со студенткой у машины. Подойдите и вмешайтесь (E).",
                  student=(STUDENT, (50, 23)), route=[(50, 23, 0, None), (41, 23, 0, None)],
                  exit_route=[(41, 23, 0, None), (46, 23, 0, None)],
                  walker_exit=[(38, 22, 0, None), (45, 23, 0, None)])),
}


def on_tail(game, case, result, observed):
    st = game.state
    if result in ("intervene", "missed") and "badge" in observed:
        st.add_clue("u_tail_badge")
        st.flag("roseland_done")
        if result == "intervene":
            st.add_clue("u_tail_confront")
        else:
            st.flag("lure_missed")
        game.toast("Новая запись: Вы сами видели значок", 4)
        audio.play("pickup")
    elif result == "detected":
        st.flag("alerted")
        st.flag("roseland_done")
        game.toast("Митчелл обернулся, посмотрел прямо на вас и улыбнулся. Он вас запомнил.", 5)
        audio.play("alarm")
    else:
        texts = {"lost": "Вы потеряли его из виду. Придётся повторить.", "abort": "Вы отказались от слежки."}
        game.toast(texts.get(result, "Вы не увидели главного. Придётся повторить."), 4)
    st.save()
    game.back_street()
