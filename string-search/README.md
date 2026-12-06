# 문자열 검색 알고리즘 성능 비교

단순 비교, KMP, 라빈–카프가 대소문자를 구분해 패턴이 처음 등장하는 위치를 찾는다. 빈 패턴이면 0, 없으면 -1을 반환한다. Python 3.10 이상, 표준 라이브러리만 사용한다. 보고서 측정 환경은 results/environment.txt에 기록했다.

## 실행

기존 저장소의 루트에서 아래 명령을 실행한다. 이미 이 폴더에 들어와 있다면 첫 줄을 생략한다.

```sh
cd string-search
python3 -m unittest -v
python3 benchmark.py --quick --out demo
python3 benchmark.py --out run
python3 summarize.py run
```

마지막 두 명령이 전체 실험과 그래프 재생성이다. 제출에 사용한 원본 결과는 results/에 있고 재실행 결과는 run/에 저장된다. 입력은 benchmark.py의 make_case가 시드와 조건으로 생성한다.

## 실험 구성

- 본문 길이 1,000 / 10,000 / 100,000, 패턴 길이 4 / 16 / 64 / 256.
- 무작위 본문은 대문자 26종. 각 길이 조합마다 시드 0~4로 본문과 패턴을 만들고 같은 쌍을 미삽입, 중간 덮어쓰기, 끝 덮어쓰기로 비교한다. 실제 첫 위치는 str.find로 검증한다.
- 반복 본문은 A × n, 패턴은 A × (m−1) 뒤에 B. 시드에 무관하여 길이 조합당 한 번 사용한다.
- 정답/계수 검증 뒤 3회 예열, 10회 측정. 한 회마다 알고리즘 순서를 별도 고정 시드(718)로 섞는다. 호출 전체를 재므로 패턴 전처리가 포함된다. 문자 비교 계측은 별도 호출에서 한다.
- cases.csv의 median_ms는 입력별 10회의 중앙값이다. summary.csv의 median_ms, min_ms, max_ms는 입력별 중앙값을 같은 조건의 시드끼리 모아 얻는다.
- 표본의 시간은 시스템 부하와 Python 버전에 따라 달라진다. 같은 버전과 입력에서는 반환값과 연산 횟수를 재현할 수 있다.

| 파일 | 내용 |
|---|---|
| search.py | 세 검색 함수와 KMP 접두사 표 |
| benchmark.py | 입력 생성, 문자 비교 계측, 시간 측정 |
| test_search.py | 경계 입력, 이진 문자열 전수 검사, 해시 충돌, 손계산 검증 |
| summarize.py | 시드 집계 및 SVG 그래프 생성 |
| results/trials.csv | 각 실행의 순서와 원시 시간(ns) |
| results/cases.csv | 시드별 첫 위치, 문자 비교·해시 비교·충돌 횟수와 시간 |
| results/summary.csv | 조건별 중앙값과 시드 범위 |
| results/*.svg | 무작위 입력 시간, 반복 입력 시간·문자 비교 횟수 |
| results/benchmark.log | 전체 실행 출력 |

원리 참고: Sedgewick & Wayne, [Substring Search](https://algs4.cs.princeton.edu/53substring/). 시간 측정: [Python time.perf_counter_ns](https://docs.python.org/3/library/time.html#time.perf_counter_ns). 구현·실험 실행·문서화에는 ChatGPT를 사용했다. HW1의 정렬 코드는 이번 검색 실험에 사용하지 않았다.
