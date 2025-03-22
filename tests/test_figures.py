import pytest

from scripts import figures as fg


def test_ends_split_episodes_into_four_shares_that_add_up():
    parts = fg.ends({"solve": 0.85, "submitted_solve": 0.84, "submit": 0.97})
    assert parts == pytest.approx([84, 1, 13, 2])
    assert sum(parts) == pytest.approx(100)


def test_multi_turn_tells_single_reply_directories_apart():
    assert not fg.multi_turn({"test_id": {"turns": 1.0}, "mbppplus": {"turns": 1.0}})
    assert fg.multi_turn({"test_id": {"turns": 3.8}})
