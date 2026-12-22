import pytest
from tickets import list_tickets


def test_defaults():
    row = {"id": 11, "status": "open", "updated_at": "2026-12-10T10:10:00Z"}
    assert list_tickets([row]) == {"items": [row], "total": 1, "page": 1, "size": 20}


def test_empty():
    assert list_tickets([], page=3)["items"] == []


@pytest.mark.parametrize("page,size", [(0, 5), (-1, 1), (1, 0), (3, -4)])
def test_validation(page, size):
    with pytest.raises(ValueError):
        list_tickets([], page, size)
