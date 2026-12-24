import json
from pathlib import Path
from stock import Busy, submit


def unavailable(values):
    raise Busy()


def test_busy():
    settings = json.loads(Path("settings.json").read_text())
    entry = {"bin": "A", "quantity": 3, "note": ""}
    page = submit(entry, settings, unavailable)
    assert page["page"] == "retry"
    assert page["fields"]["quantity"] == 3
