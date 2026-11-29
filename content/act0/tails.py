# Слежка учебного дела: Кевин идёт к кинотеатру на встречу с Лорой.
from content.act0.data import GIRL, KEVIN
from engine import audio
from systems.tail import ROUTES

TAILS = {
    "kevin": dict(
        level="street_night", route=ROUTES["franks"], speed=95, look=KEVIN,
        intro="Кевин вышел из дома и свернул к площади. Идите за ним, но держитесь подальше.",
        watch={"meet": "Вы видите: у тротуара его ждёт девушка. Он целует её в щёку."},
        extra=[(GIRL, (47, 16))], end_on_done=("meet", "meet_seen", "meet_missed")),
}


def on_tail(game, case, result, observed):
    """Итог слежки за Кевином."""
    import content
    st = game.state
    if result == "meet_seen":
        st.add_clue("t_laura")
        st.flag("kevin_done")
        game.toast("Новая запись: " + content.act.CLUES["t_laura"]["name"], 4)
        audio.play("pickup")
    else:
        texts = {"detected": "Кевин обернулся и заметил вас. Попробуйте ещё раз, держитесь дальше.",
                 "lost": "Вы потеряли его из виду. Попробуйте ещё раз.",
                 "meet_missed": "Вы не увидели, с кем он встретился. Подойдите ближе, но за укрытием.",
                 "abort": "Вы бросили слежку."}
        game.toast(texts.get(result, "Не вышло. Попробуйте ещё раз."), 4)
    st.save()
    game.back_street()
