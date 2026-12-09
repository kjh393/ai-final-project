# -*- coding: utf-8 -*-
"""가계부 분석 프로그램의 테스트.

각 테스트는 「이게 깨지면 어떤 버그가 되살아나는가」 를 이름에 적었다.
"""
import pytest

import config
import main

설정 = config.DOMAINS["가계부"]          # 금액 열, 최댓값 100000


def 행(금액, 항목="식비", 날짜="2026-03-01"):
    """테스트용 CSV 행 하나를 만든다."""
    return {"날짜": 날짜, "항목": 항목, "금액": 금액}


def test_정상_행은_남는다():
    남김, 버림 = main.정제([행("5000")], 설정)
    assert 남김 == [("2026-03-01", "식비", 5000)]
    assert sum(버림.values()) == 0


def test_빈_금액은_버려진다():
    남김, 버림 = main.정제([행(""), 행("   ")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 2


@pytest.mark.parametrize("금액, 남는가", [
    ("99999", True),     # 최댓값 바로 아래
    ("100000", True),    # 최댓값과 같다 → 유효 (fix ① 이 지키는 것)
    ("100001", False),   # 최댓값 초과
    ("-1", False),       # 음수
])
def test_경계값_최댓값은_유효하고_초과는_버린다(금액, 남는가):
    남김, 버림 = main.정제([행(금액)], 설정)
    assert (len(남김) == 1) == 남는가
    if not 남는가:
        assert 버림["범위 밖"] == 1


def test_쉼표가_섞인_금액을_정수로_읽는다():
    # fix ② 가 지키는 것: "35,366" 이 「숫자가 아님」 으로 버려지던 버그
    남김, 버림 = main.정제([행("35,366")], 설정)
    assert 남김[0][2] == 35366
    assert 버림["숫자가 아님"] == 0


def test_숫자가_아닌_글자는_버려진다():
    남김, 버림 = main.정제([행("abc")], 설정)
    assert 남김 == []
    assert 버림["숫자가 아님"] == 1


def test_없는_파일은_오류로_멈춘다():
    # fix ① 이 지키는 것: 파일이 없어도 조용히 0행으로 넘어가던 버그
    with pytest.raises(FileNotFoundError):
        main.읽기("data/없는파일.csv")


def test_실제_가계부는_100행이_남고_4행이_버려진다():
    행들 = main.읽기(설정["파일"])
    남김, 버림 = main.정제(행들, 설정)
    assert len(행들) == 104
    assert len(남김) == 100
    assert 버림 == {"수치가 비어 있음": 4, "숫자가 아님": 0, "범위 밖": 0}


# ---- feat 로 늘어난 기능의 테스트 ----

def test_찾기는_그_분류의_행만_남긴다():
    남김 = [("d", "식비", 1), ("d", "교통", 2), ("d", "식비", 3)]
    assert main.찾기(남김, "식비") == [("d", "식비", 1), ("d", "식비", 3)]


def test_없는_분류를_찾으면_빈_목록이다():
    assert main.찾기([("d", "식비", 1)], "없는분류") == []


def test_내보내기는_합계를_큰_순으로_CSV에_저장한다():
    import csv
    import os
    import tempfile

    with tempfile.TemporaryDirectory() as 폴더:
        경로 = os.path.join(폴더, "결과.csv")
        main.내보내기({"식비": 300, "교통": 500}, 경로)
        with open(경로, encoding="utf-8-sig", newline="") as f:
            줄들 = list(csv.reader(f))
    assert 줄들 == [["분류", "합계"], ["교통", "500"], ["식비", "300"]]