class Busy(Exception):
    """No write took place. The operator may try again."""


def submit(form, settings, save):
    try:
        receipt = save(form)
    except Busy:
        fields = settings["retry_fields"]
        return {"page": "retry", "fields": {key: form[key] for key in fields}}
    return {"page": "done", "receipt": receipt}


def retry(page, edits, settings, save):
    values = {**page["fields"], **edits}
    return submit(values, settings, save)
