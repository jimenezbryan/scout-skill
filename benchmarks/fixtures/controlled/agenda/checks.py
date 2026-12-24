import json
from pathlib import Path
from agenda import guide, print_choice

talks = [{"id": 7, "hall": "Sun"}, {"id": 9, "hall": "Moon"}]


def test_full_schedule():
    settings = json.loads(Path("settings.json").read_text())
    pages = []
    print_choice("Full schedule", settings, talks, {9}, pages.append)
    assert pages == [talks]


def test_guide():
    assert guide(talks, {7}) == [talks[0]]
