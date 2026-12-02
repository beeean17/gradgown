# 측정 결과: real

`./gradlew :eval:measure`가 쓴 파일이다. 손으로 고치지 않는다. 방법과 읽는 법은 [eval/README.md](../README.md)에 있다.

| 항목 | 값 |
|---|---|
| 사용자 | 306명 |
| 회차의 예약 | 50건 |
| 행사의 신청 | 58건 |
| 감사 로그 | 500건 |
| 공지 | 18건 |
| MySQL | 8.4.13 (Docker, `mysql:8.4`) |
| Firestore | 로컬 에뮬레이터, 문서 915개 |

## 1. 예약 명단의 첫 페이지

회차의 예약을 최신순으로 50건 보인다. 다음 페이지가 있는지 알려고 둘 다 51건을 읽는다.

| 저장소 | 방법 | 요청 | 읽은 것 | 돌려받은 것 | 응답 크기 | 결과 |
|---|---|---|---|---|---|---|
| Firestore | 컬렉션 그룹 쿼리 `limit(51)` | 1 | 50 문서 | 50건 | 50.2 KB |  |
| MySQL | `WHERE period_id = ? ORDER BY id DESC LIMIT 51` | 1 | 190 행 | 50건 | 22.0 KB | 1.3 ms |

## 2. 회차에서 한 사람 찾기

찾는 사람은 회차의 예약을 최신순으로 늘어놓았을 때 한가운데(25번째)에 있다. 원본의 검색 상자는 브라우저가 받은 페이지 안에서만 찾고, 화면에도 "현재 페이지 검색"이라고 적혀 있다.

| 저장소 | 방법 | 요청 | 읽은 것 | 돌려받은 것 | 응답 크기 | 결과 |
|---|---|---|---|---|---|---|
| Firestore | 첫 페이지에서 검색 | 1 | 50 문서 | 50건 | 50.2 KB | 찾음. 회차의 예약이 한 페이지에 다 들어온다 |
| Firestore | 찾을 때까지 "다음 페이지" | 1 | 50 문서 | 50건 | 50.2 KB | 찾음. 몇 번째 페이지에 있는지는 미리 알 수 없다 |
| MySQL | `WHERE … name LIKE ? OR student_id LIKE ? OR phone LIKE ?` | 1 | 55 행 | 1건 | 454 B | 찾음. 0.8 ms |

## 3. St:talk 신청 인원 집계

선택지(1~7과 선택 안함) × 차시의 신청 완료 인원 16칸을 구한다. 실제 인원의 합은 차시마다 53명이다.

| 저장소 | 방법 | 요청 | 읽은 것 | 돌려받은 것 | 응답 크기 | 결과 |
|---|---|---|---|---|---|---|
| Firestore | 행사의 신청을 모두 읽어 브라우저에서 센다 (`limit(1001)`) | 1 | 58 문서 | 58건 | 45.6 KB | 맞음 |
| MySQL | `GROUP BY` 한 번 | 1 | 344 행 | 8건 | 443 B | 맞음. 0.7 ms |

## 4. 감사 로그에서 오래된 거부 요청 찾기

전체 500건 가운데 5분의 1이 거부된 요청이고, 실패(`failed`)는 한 건도 없다. 찾는 것은 오래된 거부 한 건이고, 그보다 새 거부 건이 49건 있다. 시각 인덱스는 `(created_at, operation_id)`, 결과별 인덱스는 `(outcome, created_at, operation_id)`다.

| 저장소 | 방법 | 요청 | 읽은 것 | 돌려받은 것 | 응답 크기 | 결과 |
|---|---|---|---|---|---|---|
| Firestore | 최신 200건을 읽어 브라우저에서 찾는다 | 1 | 200 문서 | 200건 | 273.6 KB | **못 찾음.** 200건 밖이다. 화면은 "최근 200건 안에서 검색"이라고 밝힌다 |
| MySQL | 요청 ID로 찾기 (`operation_id = ?`, PK) | 1 | 2 행 | 1건 | 340 B | 찾음. 0.4 ms |
| MySQL | 거부된 요청의 첫 페이지, 보조 인덱스 없음 | 1 | 553 행 | 51건 | 16.8 KB | 0.6 ms |
| MySQL | 같은 문장, 시각 인덱스 | 1 | 302 행 | 51건 | 16.8 KB | 0.6 ms |
| MySQL | 같은 문장, 결과별 인덱스 추가 | 1 | 101 행 | 51건 | 16.8 KB | 0.5 ms |
| MySQL | 거부된 요청을 페이지로 넘겨 찾는 건까지, 시각 인덱스 | 1 | 302 행 | 50건 | — | 찾음 |
| MySQL | 같은 넘김, 결과별 인덱스 추가 | 1 | 101 행 | 50건 | — | 찾음 |
| MySQL | 한 건도 없는 결과(`failed`)의 첫 페이지, 시각 인덱스 | 1 | 502 행 | 0건 | — | 0.6 ms |
| MySQL | 같은 문장, 결과별 인덱스 추가 | 1 | 1 행 | 0건 | — | 0.3 ms |

## 5. 학생에게 내려가는 공지

공지 18건 가운데 3건이 숨김이다.

| 저장소 | 방법 | 요청 | 읽은 것 | 돌려받은 것 | 응답 크기 | 결과 |
|---|---|---|---|---|---|---|
| Firestore | 문서 하나를 통째로 읽고 브라우저가 숨김 항목을 뺀다 | 1 | 1 문서 | 18건 | 20.2 KB | **숨김 3건이 브라우저까지 내려온다** |
| MySQL | 학생 계정은 뷰 `visible_announcements`만 읽는다 | 1 | 21 행 | 15건 | 13.3 KB | 숨김 0건. 0.4 ms |

## 6. 사용자 전체에 걸친 작업: 예약 보관

모든 예약을 그 사용자와 함께 모은다. 사용자 306명 가운데 예약이 있는 사람은 50명이다. 원본의 보관 함수는 사용자 문서 목록을 받은 뒤 사용자마다 문서 하나와 그 아래 예약 컬렉션을 차례로 읽는다. Firestore의 과금 읽기는 돌려받은 문서 수에, 결과가 없는 쿼리마다 한 번을 더한 것이다. MySQL 쪽 문장은 저장소 클래스에 없다(이 프로젝트에는 보관 기능이 없다).

| 저장소 | 방법 | 요청 | 읽은 것 | 돌려받은 것 | 응답 크기 | 결과 |
|---|---|---|---|---|---|---|
| Firestore | 사용자 목록, 사용자마다 문서 읽기와 하위 컬렉션 쿼리 | 615 | 662 문서 (과금 918 읽기) | 662건 | 291.4 KB | 예약 50건을 모음 |
| MySQL | `gown_reservations JOIN users` 한 번 | 1 | 102 행 | 50건 | 19.0 KB | 예약 50건을 모음. 0.7 ms |

## 실행 계획

`EXPLAIN ANALYZE`의 출력이다. 시간은 이 컨테이너에서의 값이다.

### 예약 명단 첫 페이지

```
-> Limit: 51 row(s)  (cost=57.8 rows=50) (actual time=0.0883..0.282 rows=50 loops=1)
    -> Nested loop inner join  (cost=57.8 rows=50) (actual time=0.067..0.257 rows=50 loops=1)
        -> Nested loop inner join  (cost=40.2 rows=50) (actual time=0.064..0.197 rows=50 loops=1)
            -> Nested loop inner join  (cost=22.8 rows=50) (actual time=0.0623..0.153 rows=50 loops=1)
                -> Filter: (r.period_id = '2027-02')  (cost=5.25 rows=50) (actual time=0.0345..0.0817 rows=50 loops=1)
                    -> Index scan on r using PRIMARY (reverse)  (cost=5.25 rows=50) (actual time=0.0108..0.0474 rows=50 loops=1)
                -> Single-row index lookup on rent_slot using PRIMARY (id=r.rent_slot_id)  (cost=0.252 rows=1) (actual time=715e-6..745e-6 rows=1 loops=50)
            -> Single-row index lookup on return_slot using PRIMARY (id=r.return_slot_id)  (cost=0.252 rows=1) (actual time=664e-6..694e-6 rows=1 loops=50)
        -> Single-row index lookup on u using PRIMARY (id=r.user_id)  (cost=0.252 rows=1) (actual time=989e-6..0.00102 rows=1 loops=50)
```

### 이름으로 한 사람 찾기

```
-> Limit: 51 row(s)  (cost=20.9 rows=14.9) (actual time=0.055..0.0837 rows=1 loops=1)
    -> Nested loop inner join  (cost=20.9 rows=14.9) (actual time=0.0542..0.0829 rows=1 loops=1)
        -> Nested loop inner join  (cost=15.7 rows=14.9) (actual time=0.0512..0.0796 rows=1 loops=1)
            -> Nested loop inner join  (cost=10.5 rows=14.9) (actual time=0.0495..0.0778 rows=1 loops=1)
                -> Filter: ((r.period_id = '2027-02') and ((r.`name` like '%측정대상%') or (r.student_id like '%측정대상%') or (r.phone like '%측정대상%')))  (cost=5.25 rows=14.9) (actual time=0.0453..0.0734 rows=1 loops=1)
                    -> Index scan on r using PRIMARY (reverse)  (cost=5.25 rows=50) (actual time=0.0103..0.049 rows=50 loops=1)
                -> Single-row index lookup on rent_slot using PRIMARY (id=r.rent_slot_id)  (cost=0.257 rows=1) (actual time=0.00287..0.00292 rows=1 loops=1)
            -> Single-row index lookup on return_slot using PRIMARY (id=r.return_slot_id)  (cost=0.257 rows=1) (actual time=0.00137..0.00142 rows=1 loops=1)
        -> Single-row index lookup on u using PRIMARY (id=r.user_id)  (cost=0.257 rows=1) (actual time=0.00275..0.00279 rows=1 loops=1)
```

### 선택지 × 차시 인원 집계

```
-> Table scan on <temporary>  (actual time=0.0523..0.0526 rows=8 loops=1)
    -> Aggregate using temporary table  (actual time=0.0521..0.0521 rows=8 loops=1)
        -> Table scan on choice  (cost=18..21.1 rows=58) (actual time=0.0306..0.0355 rows=106 loops=1)
            -> Union all materialize  (cost=17.9..17.9 rows=58) (actual time=0.0304..0.0304 rows=106 loops=1)
                -> Filter: ((mentoring_registrations.`status` = 'reserved') and (mentoring_registrations.event_id = '2027-01'))  (cost=6.05 rows=29) (actual time=0.00558..0.0129 rows=53 loops=1)
                    -> Table scan on mentoring_registrations  (cost=6.05 rows=58) (actual time=0.00467..0.00662 rows=58 loops=1)
                -> Filter: ((mentoring_registrations.`status` = 'reserved') and (mentoring_registrations.event_id = '2027-01'))  (cost=6.05 rows=29) (actual time=0.00346..0.00996 rows=53 loops=1)
                    -> Table scan on mentoring_registrations  (cost=6.05 rows=58) (actual time=0.00317..0.00479 rows=58 loops=1)
```

### 요청 ID로 한 건 찾기

```
-> Limit: 51 row(s)  (cost=0..0 rows=1) (actual time=541e-6..625e-6 rows=1 loops=1)
    -> Rows fetched before execution  (cost=0..0 rows=1) (actual time=250e-6..250e-6 rows=1 loops=1)
```

### 거부된 요청의 첫 페이지 (보조 인덱스 없음)

```
-> Limit: 51 row(s)  (cost=132 rows=51) (actual time=0.113..0.136 rows=51 loops=1)
    -> Nested loop inner join  (cost=132 rows=500) (actual time=0.113..0.134 rows=51 loops=1)
        -> Sort: a.created_at DESC, a.operation_id DESC  (cost=51.2 rows=500) (actual time=0.112..0.114 rows=51 loops=1)
            -> Filter: (a.outcome = 'rejected')  (cost=51.2 rows=500) (actual time=0.00804..0.098 rows=100 loops=1)
                -> Table scan on a  (cost=51.2 rows=500) (actual time=0.00688..0.0779 rows=500 loops=1)
        -> Single-row index lookup on u using PRIMARY (id=a.actor_id)  (cost=0.251 rows=1) (actual time=314e-6..332e-6 rows=1 loops=51)
```

### 거부된 요청의 첫 페이지 (시각 인덱스)

```
-> Limit: 51 row(s)  (cost=36.6 rows=12.8) (actual time=0.0141..0.17 rows=51 loops=1)
    -> Nested loop inner join  (cost=36.6 rows=12.8) (actual time=0.0137..0.168 rows=51 loops=1)
        -> Filter: (a.outcome = 'rejected')  (cost=4.08 rows=12.8) (actual time=0.0116..0.147 rows=51 loops=1)
            -> Index scan on a using ix_audit_logs_created (reverse)  (cost=4.08 rows=51) (actual time=0.0107..0.137 rows=251 loops=1)
        -> Single-row index lookup on u using PRIMARY (id=a.actor_id)  (cost=0.251 rows=1) (actual time=328e-6..343e-6 rows=1 loops=51)
```

### 한 건도 없는 결과의 첫 페이지 (시각 인덱스)

```
-> Limit: 51 row(s)  (cost=36.6 rows=12.8) (actual time=0.271..0.271 rows=0 loops=1)
    -> Nested loop inner join  (cost=36.6 rows=12.8) (actual time=0.271..0.271 rows=0 loops=1)
        -> Filter: (a.outcome = 'failed')  (cost=4.08 rows=12.8) (actual time=0.27..0.27 rows=0 loops=1)
            -> Index scan on a using ix_audit_logs_created (reverse)  (cost=4.08 rows=51) (actual time=0.00704..0.256 rows=500 loops=1)
        -> Single-row index lookup on u using PRIMARY (id=a.actor_id)  (cost=0.251 rows=1) (never executed)
```

### 거부된 요청의 첫 페이지 (결과별 인덱스 추가)

```
-> Limit: 51 row(s)  (cost=48.8 rows=51) (actual time=0.0145..0.0707 rows=51 loops=1)
    -> Nested loop inner join  (cost=48.8 rows=100) (actual time=0.0143..0.0686 rows=51 loops=1)
        -> Filter: (a.outcome = 'rejected')  (cost=13.8 rows=100) (actual time=0.0127..0.0458 rows=51 loops=1)
            -> Index lookup on a using ix_audit_logs_outcome (outcome='rejected') (reverse)  (cost=13.8 rows=100) (actual time=0.00875..0.0385 rows=51 loops=1)
        -> Single-row index lookup on u using PRIMARY (id=a.actor_id)  (cost=0.251 rows=1) (actual time=340e-6..353e-6 rows=1 loops=51)
```

### 한 건도 없는 결과의 첫 페이지 (결과별 인덱스 추가)

```
-> Limit: 51 row(s)  (cost=0.7 rows=1) (actual time=0.00179..0.00179 rows=0 loops=1)
    -> Nested loop inner join  (cost=0.7 rows=1) (actual time=0.00158..0.00158 rows=0 loops=1)
        -> Filter: (a.outcome = 'failed')  (cost=0.35 rows=1) (actual time=0.00137..0.00137 rows=0 loops=1)
            -> Index lookup on a using ix_audit_logs_outcome (outcome='failed') (reverse)  (cost=0.35 rows=1) (actual time=0.00121..0.00121 rows=0 loops=1)
        -> Single-row index lookup on u using PRIMARY (id=a.actor_id)  (cost=0.35 rows=1) (never executed)
```

### 노출 중인 공지

```
-> Sort: is_pinned DESC, created_at DESC, id DESC  (cost=2.05 rows=18) (actual time=0.0102..0.015 rows=15 loops=1)
    -> Filter: (announcements.is_visible = true)  (cost=2.05 rows=18) (actual time=0.00196..0.00629 rows=15 loops=1)
        -> Table scan on announcements  (cost=2.05 rows=18) (actual time=0.00154..0.00492 rows=18 loops=1)
```

### 모든 예약과 그 사용자

```
-> Nested loop inner join  (cost=22.8 rows=50) (actual time=0.0115..0.0791 rows=50 loops=1)
    -> Index scan on r using PRIMARY  (cost=5.25 rows=50) (actual time=0.0075..0.0321 rows=50 loops=1)
    -> Single-row index lookup on u using PRIMARY (id=r.user_id)  (cost=0.252 rows=1) (actual time=758e-6..783e-6 rows=1 loops=50)
```

