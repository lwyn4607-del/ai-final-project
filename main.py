# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv

import config



def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들



def 시간변환(원값):
    원값 = 원값.strip()

    if "~" in 원값:
        시작, 끝 = 원값.split("~")

        h1, m1 = map(int, 시작.split(":"))
        h2, m2 = map(int, 끝.split(":"))

        시작분 = h1 * 60 + m1
        끝분 = h2 * 60 + m2

        if 끝분 < 시작분:
            끝분 += 24 * 60

        return (끝분 - 시작분) / 60

    return float(원값)

def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = 시간변환(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림

def 묶기(남김):
    """분류별로 합계, 건수, 최댓값을 구한다."""
    결과 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]

        결과[분류][0] += 값
        결과[분류][1] += 1

        if 값 > 결과[분류][2]:
            결과[분류][2] = 값

    return 결과


def 내보내기(합계, 경로="결과.csv"):
    """분류별 합계를 새 CSV 파일로 저장한다."""
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["분류", "합계"])

        for 분류, 값 in sorted(
            합계.items(), key=lambda x: -x[1]
        ):
            쓰기.writerow([분류, 값])


def 표_찍기(제목, 표, 단위):
    """분류별 결과를 출력한다."""
    print()
    print("[%s]" % 제목)

    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (
            분류,
            format(표[분류], ","),
            단위
        ))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계, 건수, 최댓값과 전체 평균을 출력한다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)

    합계 = {k: v[0] for k, v in 묶음.items()}
    건수 = {k: v[1] for k, v in 묶음.items()}
    최대 = {k: v[2] for k, v in 묶음.items()}

    표_찍기("분류별 합계", 합계, 단위)
    표_찍기("분류별 건수", 건수, "건")
    표_찍기("분류별 최댓값", 최대, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값

        print("전체 평균: %.1f %s" % (
            전체합 / len(남김), 단위
        ))
    else:
        print("전체 평균: 분석할 행이 없습니다")
    내보내기(합계)


def 찾기(남김, 검색어):
    """입력한 분류에 해당하는 수면 기록을 검색한다."""
    검색어 = 검색어.strip()

    결과 = [
        행 for 행 in 남김
        if 검색어 in 행[1]
    ]

    print()
    print("[검색 결과]")

    if not 검색어:
        print("검색어를 입력하세요.")
        return []

    if not 결과:
        print("검색 결과가 없습니다.")
        return []

    for 날짜, 분류, 값 in 결과:
        print("%s | %s | %s" % (날짜, 분류, 값))

    return 결과


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)

    검색어 = input("검색할 분류를 입력하세요 (밤잠/낮잠): ")
    찾기(남김, 검색어)


if __name__ == "__main__":
    main()
