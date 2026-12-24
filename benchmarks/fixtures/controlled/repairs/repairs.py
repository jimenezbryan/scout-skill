def allowed(user, ticket):
    return user.role == "lead" or (
        user.role == "technician" and user.number == ticket.assignee
    )


def ticket_actions(user, ticket, settings):
    actions = ["View"]
    if user.role in settings["close_roles"] and allowed(user, ticket):
        actions.append("Resolve")
    return actions


def resolve(user, ticket):
    if not allowed(user, ticket):
        raise PermissionError("This ticket belongs to another queue")
    ticket.status = "resolved"
    return ticket.status
