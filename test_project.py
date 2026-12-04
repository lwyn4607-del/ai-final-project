import pytest
import config
from main import 읽기, 정제, 시간변환

설정 = config.설정()
최댓값 = 설정["최댓값"]

def 행(분류, 값):
    """테스트용 행 하나"""
    return {
        설정["날짜열"]: "2026-03-01",
        설정["분류열"]: 분류,
        설정["수치열"]: 값
    }

def test_정상_행은_남는다():
    남김, 버림 = 정제([행("밤잠", "8")], 설정)
    assert 남김 == [("2026-03-01", "밤잠", 8)]

def test_빈_칸은_버린다():
    남김, 버림 = 정제([행("밤잠", "")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1

def test_없는_파일은_오류를_낸다():
    with pytest.raises(FileNotFoundError):
        읽기("data/없는파일.csv")

@pytest.mark.parametrize("값, 남는가", [
    (최댓값 - 1, True),
    (최댓값, True),
    (최댓값 + 1, False),
])
def test_최댓값까지는_남는다(값, 남는가):
    남김, 버림 = 정제([행("밤잠", str(값))], 설정)
    assert (len(남김) == 1) == 남는가

def test_자정을_넘는_수면시간을_계산한다():
    결과 = 시간변환("23:30~05:30")
    assert 결과 == 6.0


