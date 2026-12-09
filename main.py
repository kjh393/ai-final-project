# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""

# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.
 
실행
    python3 main.py
 
주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import argparse
import csv
 
import config
 
 
def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들
 
 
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
            값 = int(원값.replace(",", ""))   # 천 단위 쉼표는 지우고 읽는다
        except ValueError:
            버림["숫자가 아님"] += 1
            continue
 
        if 값 < 0 or 값 > 설정["최댓값"]:     # 최댓값 "이하" 는 유효
            버림["범위 밖"] += 1
            continue
 
        남김.append((행[설정["날짜열"]], 분류, 값))
 
    return 남김, 버림
 
 
def 묶기(남김, 처음값, 합치기):
    """분류별로 값을 하나씩 모아 {분류: 결과} 사전을 만든다.
 
    처음값(값)  : 분류가 처음 나왔을 때 시작할 값을 돌려주는 함수
    합치기(지금, 값): 지금까지의 결과에 새 값을 합치는 함수
    """
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = 처음값(값)
        결과[분류] = 합치기(결과[분류], 값)
    return 결과
 
 
def 표_찍기(제목, 표, 단위):
    """{분류: 수} 사전을 큰 수부터 한 줄씩 찍는다."""
    print()
    print(제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))
 
 
def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
 
    합계 = 묶기(남김, lambda 값: 0, lambda 지금, 값: 지금 + 값)
    건수 = 묶기(남김, lambda 값: 0, lambda 지금, 값: 지금 + 1)
    최대 = 묶기(남김, lambda 값: 값, max)
 
    표_찍기("[분류별 합계]", 합계, 단위)
    표_찍기("[분류별 건수]", 건수, "건")
    표_찍기("[분류별 최댓값]", 최대, 단위)
 
    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")
 
    return 합계
 
 
def 찾기(남김, 검색어):
    """분류 이름이 검색어와 똑같은 행만 남긴다."""
    return [행 for 행 in 남김 if 행[1] == 검색어]
 
 
def 내보내기(합계, 경로):
    """분류별 합계를 새 CSV 파일로 저장한다 (엑셀에서 한글이 깨지지 않게 utf-8-sig)."""
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["분류", "합계"])
        for 분류, 값 in sorted(합계.items(), key=lambda x: -x[1]):
            쓰기.writerow([분류, 값])
 
 
def 인자_읽기():
    """명령줄에 적은 옵션을 읽는다."""
    파서 = argparse.ArgumentParser(description="기록 CSV 를 분류별로 묶어 본다")
    파서.add_argument("--찾기", metavar="분류",
                      help="이 분류만 요약한다 (예: --찾기 식비)")
    파서.add_argument("--내보내기", metavar="파일",
                      help="분류별 합계를 CSV 로 저장한다 (예: --내보내기 결과.csv)")
    return 파서.parse_args()
 
 
def main():
    인자 = 인자_읽기()
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])
 
    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))
 
    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))
 
    대상 = 남김
    if 인자.찾기:
        대상 = 찾기(남김, 인자.찾기)
        if not 대상:
            있는_분류 = sorted(set(분류 for 날짜, 분류, 값 in 남김))
            print()
            print("'%s' 분류가 없습니다. 있는 분류: %s" % (인자.찾기, ", ".join(있는_분류)))
            return
        print()
        print("=== '%s' 분류만 요약 ===" % 인자.찾기)
 
    합계 = 분석하고_출력하기(대상, 설정)
 
    if 인자.내보내기:
        내보내기(합계, 인자.내보내기)
        print()
        print("저장했습니다: %s" % 인자.내보내기)
 
 
if __name__ == "__main__":
    main()