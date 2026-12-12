import pytest

from config import DOMAINS
from main import 읽기, 정제


설정 = DOMAINS["소비기록"]


def 소비행(금액):
    return {"날짜": "2026-03-14", "분류": "여가", "금액": 금액}


def test_정상_금액은_정수로_남는다():
    남김, 버림 = 정제([소비행("12000")], 설정)

    assert 남김 == [("2026-03-14", "여가", 12000)]
    assert sum(버림.values()) == 0


def test_빈칸과_문자는_다른_이유로_버린다():
    남김, 버림 = 정제([소비행(""), 소비행("모름")], 설정)

    assert 남김 == []
    assert 버림 == {"수치가 비어 있음": 1, "숫자가 아님": 1, "범위 밖": 0}


@pytest.mark.parametrize("금액, 남는가", [
    ("-500001", False),
    ("-500000", True),
    ("0", True),
    ("499999", True),
    ("500000", True),
    ("500001", False),
])
def test_오십만원_경계는_포함하고_넘으면_버린다(금액, 남는가):
    남김, 버림 = 정제([소비행(금액)], 설정)

    if 남는가:
        assert 남김 == [("2026-03-14", "여가", int(금액))]
        assert 버림["범위 밖"] == 0
    else:
        assert 남김 == []
        assert 버림["범위 밖"] == 1


def test_없는_파일은_빈_목록으로_숨기지_않는다(tmp_path):
    with pytest.raises(FileNotFoundError):
        읽기(tmp_path / "없는파일.csv")


def test_음수_금액은_차감액으로_부호를_유지한다():
    남김, 버림 = 정제([소비행("-73171")], 설정)

    assert 남김 == [("2026-03-14", "여가", -73171)]
    assert 버림["범위 밖"] == 0