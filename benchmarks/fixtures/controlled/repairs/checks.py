from types import SimpleNamespace
from repairs import allowed, resolve


def test_lead():
    job = SimpleNamespace(assignee=4, status="open")
    assert resolve(SimpleNamespace(role="lead", number=8), job) == "resolved"


def test_other_technician():
    job = SimpleNamespace(assignee=4, status="open")
    assert not allowed(SimpleNamespace(role="technician", number=8), job)
