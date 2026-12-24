def proofs(checked, settings):
    """Yield the print jobs for a work order, in the order selected."""
    limit = settings["labels_per_job"]
    for start in range(0, len(checked), limit):
        yield checked[start:start + limit]


def print_checked(checked, settings, approve, printer):
    printed = []
    for proof in proofs(checked, settings):
        if not approve(proof):
            break
        printer(proof)
        printed.extend(proof)
    return printed
