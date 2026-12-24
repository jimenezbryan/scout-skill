def guide(sessions, saved):
    return [talk for talk in sessions if talk["id"] in saved]


def program(sessions, saved):
    return list(sessions)


def halls(sessions, saved):
    return sorted(sessions, key=lambda talk: talk["hall"])


FORMATS = {"program": program, "pocket": guide, "halls": halls}


def print_menu(settings):
    return {label: FORMATS[key] for label, key in settings["formats"].items()}


def print_choice(label, settings, sessions, saved, printer):
    action = print_menu(settings)[label]
    printer(action(sessions, saved))
