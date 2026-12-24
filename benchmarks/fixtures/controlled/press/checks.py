import json
from pathlib import Path
from press import print_checked


def test_one_label():
    settings = json.loads(Path("settings.json").read_text())
    jobs = []
    print_checked(["A"], settings, lambda proof: True, jobs.append)
    assert jobs == [["A"]]


def test_cancel():
    settings = json.loads(Path("settings.json").read_text())
    jobs = []
    assert print_checked(["A"], settings, lambda proof: False, jobs.append) == []
    assert jobs == []
