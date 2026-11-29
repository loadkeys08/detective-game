# Доказательства и концовки акта II.
PROOFS = {
    "states": dict(name="Один человек в двух штатах", sets=[["u_wash", "u_donna_man"], ["u_wash", "u_lab_gauze"],
                                                            ["link_gypsum"]]),
    "alias": dict(name="Фальшивый офицер «Роузленд»", sets=[["u_kathy_story", "u_lowell_alias"]]),
    "badge": dict(name="Самодельный значок", sets=[
        ["u_badge_case", "u_paul_badge"], ["u_badge_case", "u_tail_badge"],
        ["u_lab_badge", "u_tail_badge"], ["u_lab_badge", "u_paul_badge"]]),
    "key": dict(name="Ключ подходит к наручникам", sets=[["u_lab_key"]]),
    "car": dict(name="Его машина",
                any_n=(3, ["u_busboy", "u_couple_plate", "u_plate_match", "u_plates", "u_lou_light", "u_kathy_car",
                           "u_grange_car", "link_lamp", "link_plate"])),
    "places": dict(name="Он был там, где пропадали", any_n=(2, ["u_card", "u_gas_log", "u_receipts", "link_time"])),
    "alibi": dict(name="Алиби разрушено", sets=[["u_paul_alibi", "u_hours"]]),
    "kit": dict(name="Набор в машине", any_n=(4, [
        "s_mask", "s_pantyhose", "s_crowbar", "s_cuffs", "s_icepick", "s_bags", "s_sheet"])),
    "id": dict(name="Опознание Кэти", sets=[["u_lineup"]]),
    "slip": dict(name="Он знал лишнее", any_n=(1, ["j_slip1", "j_slip2", "j_slip3"])),
}
STRONG = 6
TAINTED = ["u_map", "u_receipts", "u_brochure", "u_second_key"]   # найдено без ордера: суд не примет

ENDINGS = {
    "strong": dict(
        title="Обвинение предъявлено",
        text="Артур Митчелл арестован, и против него не слухи, а вещи, показания и ложь, которую он сам "
             "назвал вслух. Прокурор округа подписал обвинение в похищении Кэти Ландри. Суд назначен на "
             "февраль. Он вежлив с конвоем, просит книги и улыбается. Те, кто хоть раз слышал, как он "
             "говорит, знают: улыбка теперь не страшнее решётки. Пока.",
        tone="win"),
    "weak": dict(
        title="Арест без обвинения",
        text="Митчелл арестован, но дела против него не хватает: его адвокат оспорит обыск, свидетель "
             "станет сомневаться, а судья вспомнит, что у него «безупречная репутация». Обвинение "
             "сведут к орудиям взлома, он выйдет под залог. Осенью суд всё же состоится, но тебе придётся "
             "доказывать то, что можно было доказать сегодня.",
        tone="mid"),
    "escaped": dict(
        title="Серый «Жук» ушёл",
        text="Ты видел его в лицо, но не успел остановить. Осенью он уезжает из Юты, и на ближайшей "
             "заправке никто не вспомнит ни светлую машину, ни вежливого студента. Колорадо ждёт.",
        tone="lose"),
}
