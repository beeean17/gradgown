<!-- 새 보고서 초안 (2026-11-28 시작). 한국어로 쓰고 다 쓴 뒤 영어로 옮긴다. 형식은 과제 슬라이드 "1. Project Introduction" 4~14쪽을 따른다. 기존 보고서(report.md)와 docs/의 문서를 재료로 쓴다. -->

<!--
## 이어서 쓰는 방법 (새 세션용 인계, 2026-12-01)

진행 방식: 슬라이드의 블럭을 하나씩 쓴다. 블럭마다 사용자에게 필요한 내용을 질문하고, 답을 받아 쓴 뒤 다음 블럭으로 넘어간다.
블럭 순서: 서론 ①~⑥ → 2 배경과 동기 → 3 설계와 구현 (1) 전체 구조 (2) 설계 (3) 구현 (4) 단점·안정성·견고성 → 4 평가 (1) 결과와 이유 (2) 수치 분석 (3) 기존 방식과 비교 → 5 결론 → 초록(마지막).

진행 상황 (2026-12-01 갱신): 제목, 초록, 서론, 2~5절, 참고문헌(1~3으로 다시 매김), 부록 A(전체 ER, 표 A1~A4), B(화면), C(실행 방법)를 씀. 남은 것: 5절에서 Claude가 덧붙인 두 곳의 사용자 확인, 작성자 이름과 학번, 영어 번역과 PDF 빌드.
채점 기준으로 삼는 것(사용자, 2026-12-01): 4번 슬라이드 General Advice. 실제 문제, ER 모델(본문에), DB와 상호작용하는 코드(Java 코드째로), 실행 결과(실제 출력), 발견과 더 잘할 수 있었던 점(5절, 그때 사용자에게 다시 묻는다). 프로그래밍 모델과 DB 종류는 점수와 무관하므로 서버 구조 설명은 줄인다. 본문 6쪽, 부록은 보충(예시 2가 ER을 부록에 둔 전례). 쪽 배분: 서론 0.8, 2절 0.5, 3.1 0.5, 3.2 1.3, 3.3 1.0, 3.4 0.3, 4절 1.1, 5절 0.5.

실제 운영 규모(사용자 제공, 2026-12-01): 가입자 306명. 학위복 대여 신청 2월 50, 3월 8, 4월 1, 5월 8, 8월 6, 9월 2, 10월 7, 11월 8건(합계 90). St:talk 1학기 58명, 2학기 37명. 평가의 합성 데이터(회차당 예약 1,000건, 신청 300건)는 이보다 10배 이상 크다.
이름: grad42는 저장소 이름일 뿐 정식 이름이 없다. 서울과학기술대학교 제42대 총졸업준비위원회 홈페이지를 겸한다.
reCAPTCHA, App Check 같은 DB와 무관한 내용은 쓰지 않는다.

실제 규모에서는 성능·비용 논지가 약하다(P1의 페이지 한계는 지금 규모에서 일어나지 않고, 청구액은 약 300원). 사용자는 "실제 운영 경험"을 보고서의 강점으로 삼고 싶어 한다. 사용자가 알려 준 운영 경험(2026-12-01):
- E1 구조: 여러 사람이 한 문서에 동시에 쓸 수 없어서, 신청을 users/{uid}/gown_reservations/{id}, users/{uid}/mentoring_registrations/{id}처럼 사용자 아래로 억지로 나눴다. RDBMS였다면 users, gown, mentoring 테이블로 바로 됐을 것이다.
- E2 탐색: uid나 사용자를 찾으려면 사용자 문서를 전부 읽어야 해서 탐색 한 번에 약 300 읽기다. 개발하다가 하루 무료 읽기 한도(5만)를 넘길 뻔했다. (코드 예: firebase/functions/reservation-archive.js가 users를 listDocuments로 전부 훑는다)
- E3 권한: 조회 전용 관리자(viewer) 등급을 구현하는 데 꽤 오래 걸렸다. (코드: firestore.rules의 isRegisteredAdmin + settings_private/console_members + functions/admin-policy.js, 규칙과 함수를 손으로 맞춰야 한다)
- 청구액: 약 300원.
- E4 공지와 FAQ는 각각 문서 하나에 map으로 몰아넣었다. 하루 무료 읽기 한도 안에 들어오기 위한 어쩔 수 없는 선택이었다. 숨긴 공지가 모두에게 내려가는 것은 그 결과다.
- E1의 이유로 한 문서의 쓰기 한도도 사용자가 알고 있었다. 인용 [8]은 Best practices 페이지로 채웠다(고정 수치는 없다).
- 평가는 실제 규모로 다시 쟀다(2026-12-01, eval/results/real.md, 브랜치 feat/eval-real-scale, 커밋 안 함). 6번 질문(사용자 전체에 걸친 보관 작업)을 새로 넣었다. 감사 로그 수는 몰라 500으로 어림했고, 숨긴 공지 수도 몰라 18건 중 3건으로 잡았다.
서론 ①~⑤를 이 경험 중심으로 다시 썼다(2026-12-01). 남은 확인: P2의 300 읽기가 어떤 작업이었는지, 실제 규모로 다시 측정할지, ③ 둘째 문단의 논리.

사용자가 정한 것:
- 새 파일(이 파일)에 한국어로 쓰고 나중에 영어로 옮긴다. 기존 재료는 써도 된다.
- 주제는 BaaS(Firebase) 서비스를 MySQL + Spring Boot로 옮기는 이전(migration)이다. 연구가 아니다. DB는 MySQL로 쓴다.
- (2026-12-01 바꿈) 논지: Firestore는 문서 단위로 저장, 요금, 권한을 정하므로 구조를 데이터 모양이 아니라 요금과 한도에 맞춰 비틀게 된다. 그 대가가 찾기, 규칙, 권한에서 나온다. 문제는 P1 구조(요금·한도에 맞춘 구조), P2 찾기(전부 읽음), P3 규칙(코드에만), P4 권한(여러 곳에 흩어짐) 넷이다. 이전의 "성능·비용·전송 효율·정합성 네 축" 프레임은 버렸다.
- 비용은 "문서 단위 읽기 요금이 붙던 구조가 없어진다"까지만 주장한다. MySQL 쪽 운영비는 재지 않았고, MySQL도 행을 읽는다(학생 찾기에서 1,004행).
- 웹은 "그대로" 가져온 것이 아니다. Firebase 호출을 API 호출로 바꿨고 관리자 웹은 범위 밖 화면을 덜어 냈다.
- 테스트는 다시 돌리지 않는다. 2026-11-23 기준 수(257개)와 그 구성(report.md 표 2)을 날짜와 함께 쓴다. 테스트를 언급하면 무슨 테스트인지도 적는다.
- Contribution은 넷: 분석 / 설계와 구현 / 평가 / 한계(간단히). "개인정보"는 축으로 쓰지 않는다. MySQL 쪽 학생 계정이 예약 전체를 SELECT할 수 있어 개인정보 면에서는 오히려 약하다(한계로 적는다).
- 성능은 구조(요청 수, 읽은 양, 응답 크기)만 주장한다. 시간 개선은 주장하지 않는다.
- 첫 화면이 무거웠던 일은 2절 배경에만 쓴다. 문제(P)로 세우지 않는다.
- ③은 "기존 방식 = 운영 중인 Firebase 버전"과 비교한다. "매뉴얼과 교재로 뒷받침한다"는 쓰지 않는다(사용자가 읽지 않았다). 교재 인용은 하지 않는다. Firebase 공식 문서 [2][3][7]은 사용자가 읽었고, 그 내용을 본문에서 언급한다.
- 운영용 이전 브랜치(Spring Boot + PostgreSQL)는 언급하지 않는다.
- Google OAuth는 붙이지 않는다(2026-12-01 재확인). 테스트 로그인을 유지하고, 인증은 두 방식 공통이라 한계가 아니라 범위 밖으로 한 줄만 쓴다.
- 학생끼리의 경계: MySQL에 행 단위 권한이 없어 서버가 세션의 ID로 WHERE user_id = ?를 붙여 지킨다. Firebase는 브라우저가 DB에 직접 붙어서 규칙이 막았던 것이고, 서버가 사이에 들어오며 경계의 자리가 옮겨 간 것으로 설명한다(일반적인 웹 서비스 방식). 등급 사이의 경계만 DB 계정이 이중으로 막는다.
- ④: 서버를 나눈 이유는 admin-server-split.md의 이유 그대로. 등급별 DB 계정은 ④에서 한 줄만, 자세한 것은 3절.

확인이 남은 것: ③ 둘째 문단(Firebase 안에서 고치는 방법)은 Claude가 세운 논리다. 실제 이유와 맞는지, "Firestore는 부분 문자열 검색을 지원하지 않는다"의 근거를 확인해야 한다.
-->

# Firestore 문서에서 관계형 스키마로: 졸업 준비 서비스의 데이터, 규칙, 권한을 스키마에 담기
<!-- 영어 제목(번역 때): From Firestore Documents to a Relational Schema: Data, Rules, and Roles of a Graduation Service. 2026-12-01 사용자 선택. grad42는 정식 이름이 아니라 제목에 넣지 않는다. 보고서의 중심은 이전이 아니라 스키마다. -->

(작성자 이름, 학번)

> **초록.** `grad42`는 내가 Firebase 위에서 운영해 온 졸업 준비 서비스로, 학위복 대여와 졸업생 멘토링 신청을 처리한다. 운영하면서 Firestore의 문서 단위 요금과 쓰기 한도에 맞춰 데이터를 사용자 아래로 흩고 한 문서에 몰아넣었고, 그 대가로 사용자 전체를 훑어야 하는 작업, 함수 코드에만 있는 규칙, 세 곳에 흩어진 권한이 생겼다. 이 프로젝트는 두 업무의 데이터를 그 모양대로 MySQL 8.4의 테이블 열한 개로 다시 설계하고, 함수 코드에만 있던 규칙은 `UNIQUE`, 외래 키, `CHECK` 제약으로, 세 등급은 권한이 다른 MySQL 계정 셋으로 스키마에 담았다. 실제 MySQL에서 돌린 자동 테스트 257개로 제약과 권한이 동시 요청에서도 지켜지는 것을 확인했다. 실제 운영 규모의 합성 데이터에서 모든 예약을 사용자와 함께 모으는 작업은 Firestore 요청 615번에서 SQL 한 번이 되었고, 숨긴 공지는 더 이상 브라우저로 가지 않는다. 다만 이득은 데이터베이스가 덜 읽는 데 있지 않고 구조와 정합성에 있으며, 그 대가로 실시간 반영을 잃고 학생끼리의 경계를 서버 코드가 지키게 되었다.

## 1. 서론

<!-- ① 왜 이 주제가 중요한가 -->
<!-- 2026-12-01 다시 씀: 논지를 "규모가 커지면 느려진다"에서 "저장소의 요금과 한도에 맞춰 비튼 구조의 대가"로 옮겼다. 이전 판은 git에 없고 세션의 임시 파일에만 있다. -->
Firebase 같은 BaaS(Backend-as-a-Service)는 서버를 운영하지 않고도 인증과 데이터 저장소를 쓸 수 있게 해 주고, 브라우저가 Cloud Firestore에 직접 질의하게 한다. 그래서 운영 인력이 적은 서비스가 빠르게 시작하기에 알맞다. 그러나 Firestore는 데이터를 문서 단위로 저장하고, 문서 단위로 요금을 매기고, 문서 단위로 권한을 준다. 읽기 요금은 쿼리가 돌려준 문서마다 붙고[1], 읽기 권한은 문서 전체에 한 번에 주어지며[2], 한 문서에 너무 자주 쓰면 경합, 지연, 오류가 생긴다[3]. 다루는 데이터가 서로를 참조하는 관계형 데이터라면, 이 단위들은 구조를 데이터의 모양이 아니라 요금과 한도에 맞춰 정하게 만든다. 그렇게 정한 구조의 대가는 데이터를 찾을 때, 규칙을 지킬 때, 권한을 나눌 때 나온다. 이 보고서는 실제로 운영 중인 서비스 하나를 관계형 데이터베이스로 옮기면서, 저장소에 맞춰 비틀었던 구조를 데이터의 모양대로 되돌리면 무엇이 달라지고 무엇을 잃는지 살펴본다.

<!-- ② 문제 정의 -->
<!-- P2: "무료 한도를 넘길 뻔함"은 사용자의 경험이다. 보관 함수의 예는 grad42 firebase/functions/reservation-archive.js(사용자마다 get 한 번과 하위 컬렉션 쿼리 한 번). "300 읽기"는 사용자가 든 예일 뿐이라 쓰지 않는다. 시간이 느리다는 주장은 재지 않았으므로 하지 않는다. -->
`grad42`는 졸업준비위원회의 학위복 대여 예약과 졸업생 멘토링(St:talk) 신청을 처리하는 웹 서비스로, 내가 만들고 Firebase 위에서 운영해 왔다. 운영하면서 이 대가를 직접 겪었다.

- **P1 구조가 요금과 한도에 맞춰졌다.** 공지와 FAQ는 화면을 열 때 읽기 한 번으로 끝나도록 각각 문서 하나에 map으로 몰아넣었다. 하루 무료 읽기 한도 안에 머물기 위한 선택이었다. 반대로 예약과 St:talk 신청은 여러 학생이 동시에 써야 하므로 한 문서에 모을 수 없어서, 사용자 문서 아래의 하위 컬렉션(`users/{uid}/gown_reservations/{id}`)으로 나눴다. 사용자, 회차, 신청이라는 데이터의 모양과는 관계없는 기준이다.
- **P2 찾으려면 전부 읽는다(성능, 비용).** 신청이 사용자마다 흩어져 있으므로, 사용자에 걸친 작업은 사용자 문서를 하나씩 따라가야 한다. 예를 들어 회차의 예약을 보관하는 함수는 사용자 문서 목록을 받은 뒤, 사용자마다 문서 하나와 그 아래 예약 컬렉션을 차례로 읽는다. 가입자 306명이면 요청이 600번을 넘고, 예약이 없는 사용자의 빈 쿼리에도 읽기 요금이 붙는다[1]. 개발하면서 하루 무료 읽기 한도인 5만 번을 넘길 뻔한 적도 있다. 관리자의 예약 검색은 받은 페이지(51건) 안에서만 되므로, 신청이 한 페이지를 넘으면 페이지 밖의 학생은 찾을 수 없다.
- **P3 규칙이 코드에만 있다(정합성).** "회차당 학생 한 명에 유효 예약 하나", "슬롯은 그 회차의 것", "두 세션의 멘토는 서로 다르다" 같은 규칙을 Cloud Functions만 검사한다. Firestore에는 여러 문서에 걸친 유일성이나 참조를 제약으로 선언할 방법이 없으므로, 함수에 결함이 있으면 잘못된 데이터를 막는 것이 없다.
- **P4 권한이 여러 곳에 흩어져 있다.** 조회만 하는 관리자 등급 하나를 더하는 데, 보안 규칙의 판별 함수, 등록된 관리자 목록 문서, Cloud Functions의 권한 표를 함께 고치고 손으로 맞춰야 했고 구현에 꽤 오래 걸렸다. 읽기 권한이 문서 전체에 주어지므로[2], P1에서 한 문서에 모은 공지 가운데 숨긴 공지까지 로그인하지 않은 방문자의 브라우저로 내려가고, 학생 웹이 받은 뒤에 거른다.

<!-- ③ 기존 방식과 비교 -->
이 작업은 새 기법을 제안하는 연구가 아니라 운영 중인 서비스의 이전이다. 그래서 비교할 대상은 다른 연구가 아니라 같은 서비스의 기존 방식, 곧 Firebase 위에서 운영 중인 `grad42`다. 새 버전은 `grad42`의 두 웹과 업무 규칙을 가져와 백엔드를 바꾸었으므로(관리자 웹은 범위 밖 화면을 덜어 냈다), 같은 데이터에 같은 작업을 시켜 두 방식을 직접 비교할 수 있다(4절).

<!-- 아래 문단의 판단은 Claude가 제안한 것이다. 사용자 확인이 필요하다. -->
Firebase를 떠나지 않고 고치는 방법도 있지만, 대부분은 한 문제를 풀면서 다른 문제를 부른다. 공지를 하나씩 별도 문서로 나누면 숨긴 공지는 내려가지 않지만, 화면을 열 때마다 공지 수만큼 읽기가 늘어 P1에서 피하려던 요금으로 돌아간다. 신청을 회차 문서 하나에 모으면 찾기는 쉬워지지만 한 문서의 쓰기 한도에 걸린다. 여러 문서에 걸친 규칙은 어떻게 나눠도 제약으로 선언할 수 없다. 관계형 데이터베이스에서는 요금과 쓰기 한도가 문서 단위로 걸리지 않으므로 구조를 데이터의 모양대로 둘 수 있다. 사용자, 회차, 신청을 각자의 테이블로 두고 외래 키로 이으면, 찾기와 모으기는 SQL이, 규칙은 제약이, 권한은 계정과 뷰가 맡는다.

<!-- ④ 제안 -->
이 보고서에서는 `grad42`의 React 웹 두 개(학생용, 관리자용)를 가져와 Firebase를 부르던 코드를 새 서버의 API 호출로 바꾸고(관리자 웹은 범위 밖 화면을 덜어 냈다), Firebase 백엔드를 MySQL 8.4와 Spring Boot 서버 두 개로 바꾼다. 네 문제에는 각각 데이터베이스의 기능으로 대응한다. P1에는 사용자, 회차, 시간대, 신청을 각자의 테이블로 두고 외래 키로 잇는 테이블 11개의 스키마를 설계한다. P2에는 검색, 페이지 나누기, 집계를 서버의 SQL로 옮겨 찾은 행만 돌려준다. P3에는 DDL로 표현할 수 있는 규칙을 `UNIQUE`, 외래 키, `CHECK` 제약으로 옮겨, 서버 코드에 결함이 있어도 잘못된 행이 저장되지 않게 한다. P4에는 학생, 관리자, 마스터 세 등급을 테이블과 컬럼 단위 권한이 다른 MySQL 계정 셋으로 나누고, 학생은 숨긴 공지를 거른 뷰만 읽게 한다. MySQL 권한은 접속 계정 단위로 주어지므로 서버도 학생용과 관리자용으로 나눴다. 학생용 서버는 학생 계정으로만 접속하므로, 그 서버에 결함이 있어도 예약을 지우거나 회차 설정을 바꾸는 요청은 MySQL이 거부한다.

<!-- ⑤ 평가 요약 + Contribution 3개 이상: 분석, 설계와 구현, 평가 -->
<!-- 테스트 수와 구성은 2026-11-23 실행 기준(report.md 표 2). 다시 돌리지 않았다. 측정 수치는 eval/results/real.md(2026-12-01, 실제 규모). 과금 읽기 918은 사용자 목록 요청을 돌려받은 문서마다 한 번으로 센 값이고, 그것이 실제 과금과 같은지는 확인하지 않았다(eval/README.md). -->
평가는 두 가지를 본다. 첫째, 제약과 권한이 실제로 지켜지는지 자동 테스트 257개로 확인했고 모두 통과했다(2026-11-23 기준). 데이터베이스를 쓰는 테스트는 모두 실제 MySQL 8.4에서 돌린다. 금지된 행과 허용된 행을 모두 넣어 보는 스키마 제약 테스트 42개, 각 계정으로 직접 접속해 허용과 거부를 확인하는 권한 테스트 124개, 한 학생이 동시에 보낸 예약 요청 8개 중 하나만 성공하는지 보는 동시성 테스트 4개, 두 서버의 HTTP 테스트 58개 등이다. 둘째, 실제 운영 규모(가입자 306명, 회차의 예약 50건, St:talk 신청 58건, 공지 18건)로 만든 합성 데이터에 원래의 Firestore 쿼리(로컬 에뮬레이터)와 새 SQL을 실행해 구조를 비교했다. 모든 예약을 사용자와 함께 모으는 보관 작업은 Firestore에서 요청 615번과 과금 읽기 918번이 들었고, MySQL에서는 조인 쿼리 한 번이었다. 관리자가 학생 한 명을 찾는 일은 지금 규모에서는 Firestore도 첫 페이지에서 찾지만, 그 회차의 예약 50건(50.2 KB)을 모두 받아야 한다. MySQL은 찾은 1건(454 B)만 돌려준다. 숨긴 공지는 더 이상 브라우저로 내려가지 않는다. 다만 MySQL이 덜 읽는 것은 아니다. 같은 검색에서 MySQL도 55행을 읽는다. 줄어든 것은 오가는 요청과 데이터이고, 문서 단위로 붙던 읽기 요금의 구조가 없어진다.

이 작업의 기여는 다음과 같다.

1. *분석.* `grad42`의 구조가 Firestore의 요금과 쓰기 한도에 맞춰 정해진 지점을 짚고, 두 웹이 Firebase에 닿는 지점과 Cloud Functions 코드에만 있던 규칙을 조사해, 테이블 제약으로 옮길 수 있는 것과 서버 코드에 남아야 하는 것으로 나눴다.
2. *설계와 구현.* `UNIQUE`, 외래 키, `CHECK` 제약을 쓴 테이블 11개의 스키마, 권한이 다른 DB 계정 셋과 뷰 하나, Spring Boot 서버 둘을 만들어 원래의 웹에 연결했다.
3. *평가.* 제약과 권한이 정상, 동시, 잘못된 요청에서 지켜지는지 테스트하고, 같은 데이터에서 요청 수, 읽은 양, 응답 크기를 두 방식으로 비교했다.
4. *한계.* Firebase를 떠나며 잃은 것을 적었다. 변경이 화면에 바로 반영되지 않고(30초마다 다시 읽는다), 학생끼리의 읽기 경계를 데이터베이스가 아니라 서버 코드가 지킨다.

<!-- ⑥ 나머지 구성 -->
2절은 `grad42`가 Firebase 위에서 어떻게 돌아가는지와 이전의 동기를 설명한다. 3절은 스키마, 계정 권한, 서버의 설계와 구현을 보인다. 4절은 테스트와 비교 측정의 결과를 보이고 그렇게 나온 이유를 분석한다. 5절은 결론을 맺는다.

## 2. 배경과 동기

<!-- 2026-12-01 서론에 맞춰 다시 씀. 2절은 구조를 사실대로 보이고, 왜 그렇게 됐는지와 그 대가는 1절이 말한다. 규모 수치는 사용자가 2026-12-01에 알려 준 운영 값이다. 대여 신청의 연도(2026년으로 적음)는 확인이 필요하다. 근거 코드: grad42 firebase/firestore.rules, firebase/functions/admin-policy.js. -->
**서비스.** `grad42`는 서울과학기술대학교 제42대 총졸업준비위원회의 홈페이지를 겸하는 웹 서비스로, 내가 혼자 만들고 운영했다. 정식 이름은 없고, 이 보고서에서는 저장소 이름을 따 `grad42`라고 부른다. 졸업 예정자를 위한 업무 두 가지를 처리한다. *학위복 대여*에서는 학생이 그 회차의 수령 시간대, 반납 시간대, 학위복 크기를 고른다. *St:talk*는 졸업생 멘토링 행사로, 학생이 두 세션에서 멘토를 한 명씩 고른다. 두 업무는 같은 모양이다. *회차*(또는 행사)가 있고, 고를 수 있는 *선택지*(시간대 또는 멘토)가 있고, 학생의 *신청*이 있다. 사용하는 등급은 학생, 조회만 하는 관리자, 모든 것을 바꿀 수 있는 마스터 셋이다. 가입자는 306명이다. 2026년 2월부터 11월까지 학위복 대여 신청은 모두 90건이었고 2월에 50건으로 가장 많았다. St:talk 신청은 1학기 58명, 2학기 37명이었다.

**Firebase에서의 구조.** 모든 상태는 Firestore에 있다. 학생의 신청은 사용자 문서 `users/{uid}` 아래의 하위 컬렉션 `gown_reservations`와 `mentoring_registrations`에 신청마다 문서 하나로 들어 있다. 업무마다 현재 회차의 설정 문서가 하나씩 있어서, 시간대는 중첩 map으로, 멘토는 배열로 저장한다. 공지와 FAQ는 각각 문서 하나(`information/announcements`, `information/faq`)에 항목마다 map 하나로 들어 있다. 운영 명령마다 감사 로그 문서가 하나씩 쌓인다. 이 구조가 왜 이렇게 나뉘었는지는 1절의 P1에서 설명했다.

쓰기와 읽기는 다른 곳에서 통제한다. 브라우저는 자기 프로필을 빼고는 Firestore에 직접 쓰지 않는다. 쓰기는 Cloud Functions의 호출형 함수 셋(학생의 예약, 학생의 St:talk, 운영진의 명령)이 검사한 뒤 트랜잭션으로 한다. 읽기는 Firestore 보안 규칙이 정한다. 학생은 자기 하위 컬렉션만 읽고, 설정과 공지는 로그인하지 않아도 누구나 읽는다. 운영진의 등급은 세 곳에 나뉘어 있다. 마스터 계정은 보안 규칙과 함수 코드에 각각 적혀 있고, 조회만 하는 관리자는 등록된 관리자 목록 문서(`settings_private/console_members`)에 있다. 그 목록을 보안 규칙은 읽기 권한을 줄 때, 함수 코드의 권한 표는 쓰기를 막을 때 따로 확인한다.

**동기.** 내년에도 이 서비스를 운영할 예정이고, 그때는 백엔드를 관계형 데이터베이스로 옮기려 한다. 이 과제에서는 그 이전의 데이터베이스 부분을 로컬에서 만들고 시험했다. 과제용 시제품이므로 합성 데이터만 쓰고, 데이터베이스와 관계없는 운영 기능(Google 로그인, 암호화, 메일, 요청 수 제한)은 뺐다. 로그인은 미리 만든 테스트 계정을 고르는 것으로 대신했다. 인증은 두 방식에 공통이고 데이터베이스의 문제가 아니며, 실제 로그인(OAuth)을 붙여도 서버가 세션에서 사용자 ID를 꺼내 쓰는 구조는 바뀌지 않는다.

<!-- 첫 화면: 시간 수치는 쓰지 않는다(10.85초는 Lighthouse 모바일 시뮬레이션 값이라 체감과 다르다). reCAPTCHA, App Check도 쓰지 않는다. 평가에는 첫 화면 JS 1,155 KB → 598 KB만 보조로 싣는다(eval/results/bundle.md). -->
**첫 화면.** 운영하면서 첫 화면이 무겁다고 느꼈다. 학생 웹은 Firestore SDK가 든 JavaScript를 받아 실행한 뒤에야 데이터를 요청할 수 있었다. 데이터베이스를 서버 뒤로 옮기면 브라우저는 SDK 없이 HTTP 요청만 보내면 된다.

## 3. 설계와 구현

<!-- 구성(2026-12-01 사용자 확인): 3.1 전체 구조(목표, 설계 방향, 그림 1) / 3.2 설계: 데이터 모델과 ER(P1), 제약(P3), 권한(P4) / 3.3 구현: 실제 코드. 예약 INSERT와 오류 1062 처리, 검색 SQL(P2), 관리자 서버의 계정 고르기 / 3.4 단점과 안정성: 실시간 반영이 없어짐, 학생 간 경계가 서버 코드에 있음과 그 테스트 -->

### 3.1 전체 구조

이 설계의 목표는 Firestore의 요금과 한도에 맞춰 비틀었던 구조를 데이터의 모양대로 되돌리고, 지금까지 코드가 지키던 규칙과 권한을 데이터베이스가 지키게 하는 것이다. 이를 위해 네 가지 방향을 정했다.

첫째, 화면과 업무 규칙은 바꾸지 않는다. 바꾸는 것은 데이터가 놓이는 곳과 그것을 지키는 주체뿐이어야 기존 방식과 직접 비교할 수 있다. 둘째, DDL로 표현할 수 있는 규칙은 데이터베이스에 둔다. "회차당 유효 예약 하나"처럼 행의 값만으로 판단할 수 있는 규칙은 제약이 되고, 신청 기간처럼 지금 시각에 따라 답이 달라지는 검사는 서버에 남는다. 셋째, 경계를 두 겹으로 나눈다. 등급 사이의 경계(학생, 관리자, 마스터)는 권한이 다른 데이터베이스 계정이 지킨다. 같은 등급 안에서 학생끼리의 경계는 서버가 세션에서 꺼낸 사용자 ID로 모든 쿼리를 걸러 지킨다. Firestore에서는 브라우저가 데이터베이스에 직접 붙었으므로 사용자별 규칙을 데이터베이스가 가져야 했지만, 서버가 그 사이에 들어오면 이 경계는 일반적인 웹 서비스처럼 서버로 옮겨 간다. 넷째, DDL은 손으로 쓰고 주요 쿼리는 SQL 그대로 코드에 드러나게 한다. 프레임워크가 스키마를 만들게 하면 제약이 어디에 있는지 보이지 않기 때문이다.

그림 1은 그 결과다. 두 웹은 각자의 서버에 REST로 요청하고, 학생용 서버는 학생 계정으로만, 관리자용 서버는 로그인한 사람의 등급에 맞는 계정으로 MySQL에 접속한다.

![그림 1. 전체 구조. 등급 사이의 경계는 DB 계정이 지킨다. 학생용 서버는 gradgown_student로만 접속하고, 관리자용 서버는 로그인한 사람의 등급에 따라 요청마다 gradgown_admin이나 gradgown_master를 고른다.](figures/architecture.png)

### 3.2 설계

<!-- 근거: docs/report/tables.md 표 1~3, docs/decisions/data-model.md, db/init/01-schema.sql, 02-views.sql, 03-accounts.sql. 전체 ER 그림(figures/er-full.png)과 표 1~3의 전체판은 부록에 싣는다. -->

#### 3.2.1 데이터 모델 (P1)

Firestore에서 사용자 문서 아래에 흩어져 있던 신청을 독립된 테이블로 꺼내고, 문서 안에 중첩 map이나 배열로 들어 있던 것은 한 항목에 한 행이 되게 나눴다. 사용자는 `users` 테이블 하나가 되고, 등급은 `role` 컬럼 하나가 된다. 회차마다 하나뿐이던 설정 문서는 `gown_periods`의 행이 되어 지난 회차의 설정도 남는다. 설정 문서 안의 중첩 map이던 시간대는 `gown_slots`의 행이 되고, 예약은 `gown_reservations`의 행으로서 사용자, 회차, 수령과 반납 시간대를 외래 키로 가리킨다. 원본의 예약은 시간대의 표시 문자열을 복사해 들고 있었지만, 여기서는 참조만 한다. St:talk도 같은 방식으로 행사, 세션, 멘토, 신청의 네 테이블이 되고, 공지와 FAQ는 문서 하나 안의 map에서 한 항목에 한 행인 `announcements`와 `faqs`가 된다. 감사 로그는 요청 ID를 기본 키로 하는 `audit_logs`가 된다. 그래서 모두 열한 개 테이블과 뷰 하나다. 그림 2는 그 가운데 학위복 대여의 다섯 테이블이다.

![그림 2. 학위복 대여의 핵심 테이블과 키, 제약 컬럼. 실선은 외래 키이고, 점선은 외래 키가 없는 ID 참조다(대상이 지워져도 감사 기록이 남도록). 열한 테이블 전체는 부록의 그림 A1에 있다.](figures/er-gown-compact.png)

이 구조에서는 Firestore에서 구조를 정하던 기준이 사라진다. 읽기 요금이 문서 단위로 붙지 않으므로 공지를 한 문서에 몰아넣을 이유가 없고, 여러 학생이 동시에 신청해도 서로 다른 행에 쓰므로 신청을 사용자마다 나눠 둘 이유도 없다. 사용자 전체에 걸친 작업은 `gown_reservations`와 `users`의 조인 한 번이 된다.

#### 3.2.2 제약 (P3)

함수 코드가 검사하던 규칙 가운데 행의 값만으로 판단할 수 있는 것은 모두 스키마로 옮겼다. 표 1은 그 대표다.

**표 1.** 코드에서 스키마로 옮긴 규칙(대표). 전체 12개는 부록의 표 A2에 있다.

| 규칙 | 원본에서 검사하던 곳 | MySQL에서 지키는 것 | 위반하면 |
|---|---|---|---|
| 학생 한 명은 한 회차에 유효 예약 하나 | 함수의 트랜잭션 안 쿼리 | `UNIQUE (user_id, period_id, reserved_marker)` | 오류 1062 |
| 예약의 두 시간대는 그 예약의 회차 것 | 함수 코드 | 복합 외래 키 `(rent_slot_id, period_id)`, `(return_slot_id, period_id)` | 1452 |
| 두 세션에서 같은 멘토를 고를 수 없다 | 함수 코드 | `CHECK (first_option_no <> second_option_no)` | 3819 |
| 대리 수령이면 대리인의 이름과 연락처가 있다 | 함수 코드 | `is_proxy`, `proxy_name`, `proxy_phone`에 걸친 `CHECK` | 3819 |
| 같은 요청은 한 번만 처리한다 | 감사 로그 문서가 있는지 | `audit_logs`의 `PRIMARY KEY (operation_id)` | 1062 |
| 무언가가 가리키는 시간대, 회차, 사용자는 지울 수 없다 | 필요 없었다(예약이 시간을 복사해 들고 있었다) | 기본값 `RESTRICT`인 외래 키 | 1451 |

두 가지는 MySQL의 기능에 맞춰 만들었다. 첫째, "유효 예약 하나"는 취소된 예약은 빼고 세야 하는데, MySQL에는 조건을 단 부분 인덱스가 없다. 그래서 `status`가 `reserved`일 때만 1이고 아니면 `NULL`인 생성 컬럼 `reserved_marker`를 두고, 그것을 `UNIQUE`에 넣었다. `UNIQUE`는 `NULL`끼리 겹치는 것을 허용하므로, 취소된 예약은 몇 개든 남을 수 있고 유효한 예약만 둘이 될 수 없다. 둘째, "시간대는 그 회차의 것"을 지키려고 `gown_slots`에 `(id, period_id)`의 유일 키를 두고, 예약이 그 두 컬럼을 함께 가리키게 했다. 그러면 다른 회차의 시간대를 고른 예약은 참조할 행이 없어 거부된다.

시간에 따라 답이 달라지는 규칙은 서버에 남았다. 신청 기간 안인지, 반납 시각이 수령 시각보다 늦은지(다른 두 행의 비교), 고른 시간대가 막혀 있지 않은지(참조하는 행의 컬럼) 같은 것이다. 동시에 같은 예약을 고치는 것은 스키마가 `version` 컬럼만 제공하고, 서버가 `UPDATE`의 `WHERE`에 `version = ?`를 넣어 막는다.

#### 3.2.3 권한 (P4)

원본에서 세 곳에 나뉘어 있던 등급은 MySQL 계정 셋과 그 `GRANT`로 모였다(표 2). 조회만 하는 관리자는 모든 테이블에 `SELECT`만 가진 계정 하나로 끝난다. 학생 계정은 예약을 지울 수 없고(취소는 상태를 바꾸는 것이다), 컬럼 단위 권한 때문에 예약의 주인이나 회차를 바꿀 수 없다. 공지 테이블은 읽을 수 없고, 숨긴 공지를 거른 뷰 `visible_announcements`만 읽는다. 세 계정 모두 테이블의 구조는 바꿀 수 없다.

**표 2.** 계정마다 할 수 있는 것. "모두"는 `SELECT`, `INSERT`, `UPDATE`, `DELETE`다.

| 테이블 | `gradgown_student` | `gradgown_admin` | `gradgown_master` |
|---|---|---|---|
| `users` | `SELECT`, 마지막 로그인 시각만 `UPDATE` | `SELECT` | 모두 |
| 회차, 시간대, 행사, 세션, 멘토 | `SELECT` | `SELECT` | 모두 |
| 예약, St:talk 신청 | `SELECT`, `INSERT`, 학생이 바꾸는 컬럼만 `UPDATE` | `SELECT` | 모두 |
| `audit_logs` | `SELECT`, `INSERT`, 결과 컬럼만 `UPDATE` | `SELECT` | 모두 |
| `announcements` | 없음(뷰 `visible_announcements`만 `SELECT`) | `SELECT` | 모두 |
| `faqs` | 없음 | `SELECT` | 모두 |
| `CREATE`, `ALTER`, `DROP` | 없음 | 없음 | 없음 |

이 표는 등급을 나누지만 학생 한 명과 다른 학생을 나누지는 못한다. 모든 학생이 같은 계정으로 접속하기 때문이다. 그 경계는 3.1에서 말한 대로 서버가 지키고, 3.4에서 다시 다룬다.

### 3.3 구현

<!-- 근거: student-server ReservationRepository.insert, ReservationService.create, admin-server GownAdminRepository.findReservations, Page.java(검색어 이스케이프), core MySqlError. 코드는 줄였다(파라미터 일부를 …로). -->

두 서버는 Spring의 `JdbcClient`로 MySQL에 접속하고, SQL은 저장소 클래스 안에 문자열 그대로 있다. 학생용 서버는 `gradgown_student` 계정 하나로, 관리자용 서버는 `gradgown_admin`과 `gradgown_master` 두 계정의 연결 풀로 접속한다. 여기서는 데이터베이스와 주고받는 코드 가운데 서론의 문제에 직접 답하는 둘을 보인다.

#### 3.3.1 예약 신청: 먼저 확인하지 않고 넣는다 (P3)

원본의 함수는 예약을 쓰기 전에 트랜잭션 안에서 "이 학생에게 유효 예약이 있는가"를 조회했다. 이 구현은 조회하지 않고 바로 `INSERT`한다(코드 1). 이미 유효 예약이 있으면 3.2.2의 `UNIQUE` 키가 그 행을 오류 1062로 거부하고, 서비스는 그 오류를 "이미 예약이 있다"는 응답으로 바꾼다. 규칙을 지키는 것은 데이터베이스이고, 서버는 그 결과를 사용자에게 전할 뿐이다. 같은 학생이 동시에 여러 번 신청해도 `UNIQUE` 키는 하나만 받아들이므로, 조회와 쓰기 사이에 다른 요청이 끼어드는 경우를 서버가 따로 막을 필요가 없다(4.1).

**코드 1.** 예약 넣기와 오류 1062의 처리(`ReservationRepository.insert`, `ReservationService.create`에서 줄임).

```java
// ReservationRepository: 규칙을 확인하지 않고 넣는다.
jdbc.sql("""
    INSERT INTO gown_reservations
      (user_id, period_id, rent_slot_id, return_slot_id, status, name, ..., created_by)
    VALUES (:userId, :periodId, :rentSlotId, :returnSlotId, 'reserved', :name, ..., :userId)
    """)
    .param("userId", userId)          // 세션에서 꺼낸 ID. 요청 본문의 값이 아니다
    .param("periodId", periodId)
    ...
    .update(key);

// ReservationService: 데이터베이스가 거부한 것을 응답으로 바꾼다.
try {
  long id = reservations.insert(user.id(), period.id(), rentSlot.id(), returnSlot.id(), valid);
  return new Done(id, "reserved");
} catch (DataAccessException failure) {
  if (MySqlError.is(failure, MySqlError.DUPLICATE_KEY)) {   // 1062: uq_gown_reservations_active
    throw new ApiException(ErrorCode.ALREADY_EXISTS, "현재 회차에 이미 예약이 있습니다.", null, failure);
  }
  throw failure;
}
```

`MySqlError.is`는 스프링이 감싼 예외를 거슬러 올라가 JDBC의 `SQLException`이 가진 MySQL 오류 번호를 꺼낸다. 신청 기간 같은 시간 의존 검사는 `INSERT` 앞에서 서버가 하고, 예약의 수정과 취소는 `UPDATE ... WHERE id = ? AND user_id = ? AND version = ?`로 한다. 바뀐 행이 없으면 남의 예약이거나 그 사이에 다른 요청이 고친 것이다.

#### 3.3.2 관리자 검색: 회차 전체에서 찾고 찾은 행만 돌려준다 (P2)

원본의 관리자 화면은 51건을 받아 그 안에서 검색했다. 이 구현은 검색어를 SQL의 `WHERE`에 넣어 회차 전체에서 찾고, 찾은 행만 돌려준다(코드 2). 페이지는 `OFFSET` 대신 마지막으로 본 예약 ID(`r.id < :cursor`)로 넘기고, 다음 페이지가 있는지 알려고 한 건을 더 읽는다(`size + 1`). 검색어에 든 `%`와 `_`는 이스케이프해서 와일드카드로 해석되지 않게 한다.

**코드 2.** 회차 안의 예약 검색(`GownAdminRepository.findReservations`에서 줄임).

```java
jdbc.sql("""
    SELECT r.id, r.user_id, u.email, r.status, r.name, r.student_id, r.phone, ...,
           rent_slot.starts_at AS rent_at, return_slot.starts_at AS return_at
    FROM gown_reservations AS r
    JOIN users AS u ON u.id = r.user_id
    JOIN gown_slots AS rent_slot ON rent_slot.id = r.rent_slot_id
    JOIN gown_slots AS return_slot ON return_slot.id = r.return_slot_id
    WHERE r.period_id = :periodId
      AND (:status IS NULL OR r.status = :status)
      AND (:search IS NULL
           OR r.name LIKE :search OR r.student_id LIKE :search OR r.phone LIKE :search)
      AND (:cursor IS NULL OR r.id < :cursor)
    ORDER BY r.id DESC
    LIMIT :limit
    """)
    .param("periodId", periodId).param("status", status)
    .param("search", search)            // "%검색어%", % 와 _ 는 이스케이프됨
    .param("cursor", cursor).param("limit", size + 1)
    .query(GownAdminRepository::reservation)
    .list();
```

부분 문자열 검색(`LIKE '%…%'`)은 이름이나 전화번호의 인덱스를 쓸 수 없으므로, MySQL은 예약을 하나씩 보며 검색어를 비교한다. 실제 규모의 실행 계획에서는 기본 키를 역순으로 훑으며 회차와 검색어를 함께 걸렀다. 그래서 읽는 양은 예약 수만큼이고(4.2), 줄어드는 것은 브라우저로 보내는 양이다.

### 3.4 단점과 안정성

<!-- 근거: docs/decisions/evaluation.md "한계로 적을 것"(30초 폴링), report.md 4.4(is_open 경쟁), student-server UserBoundaryTest(남의 예약·신청을 고치거나 취소하지 못함, 내 목록에는 내 것만), ReservationService.create(접수 여부와 기간을 서버가 다시 검사). -->

이 설계에는 Firebase에 없던 단점이 둘 있다. 첫째, 변경이 화면에 바로 반영되지 않는다. Firestore는 바뀐 문서를 열린 화면에 밀어 주었지만, 학생 웹은 이제 30초마다 다시 읽는다. 관리자가 접수를 닫아도 열려 있는 화면에는 최대 30초 늦게 반영된다. 그래도 신청 기간은 날 단위로 열리고 닫히며, 화면이 늦더라도 닫힌 뒤의 신청은 서버가 `INSERT` 전에 접수 여부와 기간을 다시 확인해 거부하므로 잘못된 예약이 남지는 않는다. 둘째, 학생끼리의 경계를 데이터베이스가 아니라 서버 코드가 지킨다. 예약과 신청을 다루는 쿼리 하나에서 `user_id` 조건을 빠뜨리면 다른 학생의 행이 보인다. 이 위험은 두 가지로 줄였다. 예약의 주인 컬럼은 컬럼 단위 권한 때문에 서버도 바꿀 수 없고, 다른 학생의 예약을 고치거나 취소하려는 요청이 실패하는지와 "내 예약" 목록에 자기 것만 나오는지를 서버 테스트로 확인했다(4.1).

안정성은 데이터베이스가 받친다. 같은 학생이 동시에 신청해도 `UNIQUE` 키가 하나만 받아들이고, 네트워크 문제로 같은 요청이 다시 와도 요청 ID가 감사 로그의 기본 키이므로 한 번만 처리된다. 서버 코드에 결함이 있어도 등급을 넘는 쓰기(학생의 삭제, 관리자의 수정)는 계정 권한 때문에 MySQL이 거부한다. 다만 접수를 닫는 순간과 거의 같은 때에 들어온 신청은, 서버가 접수 여부를 잠금 없이 읽기 때문에 닫힌 직후에 저장될 수 있다.

## 4. 평가

<!-- 근거: 4.1 테스트 수는 2026-11-23 실행(report.md 표 2), mysql 출력은 시드 데이터에서 실행한 것(outline.md "코드 4의 출처"). 4.2는 eval/results/real.md(2026-12-01). 4.3은 eval/results/actual.md, x100.md(2026-11-19). 번들은 eval/results/bundle.md. 화면 갈무리는 부록 B. -->

평가는 두 가지를 묻는다. 데이터베이스로 옮긴 규칙과 권한이 실제로 지켜지는가(4.1), 그리고 같은 일을 할 때 기존 방식과 무엇이 달라지는가(4.2, 4.3). 두 서버와 두 웹을 띄워 실제로 동작하는 화면은 부록 B에 있다.

### 4.1 제약과 권한이 지켜지는가 (P3, P4)

자동 테스트 257개가 모두 통과했다(2026-11-23 실행, 표 3). 데이터베이스를 쓰는 테스트는 모두 `db/init`의 스크립트로 초기화한 실제 MySQL 8.4.13 컨테이너에서 돌리고, 다른 데이터베이스로 대신하지 않는다. 스키마 테스트는 금지된 행이 거부되는 것과 허용된 행이 들어가는 것을 함께 확인하고, 권한 테스트는 각 계정으로 직접 접속해 허용과 거부를 확인한다.

**표 3.** 자동 테스트의 구성.

| 종류 | 수 | 대표로 확인하는 것 |
|---|---|---|
| 스키마 제약 | 42 | 두 번째 유효 예약은 1062로 거부되고, 취소한 뒤의 새 예약은 들어간다 |
| 계정 권한 | 124 | 학생의 `DELETE`(1142), 학생의 `user_id` 수정(1143), 관리자의 모든 쓰기가 거부된다 |
| 업무 규칙(DB 없음) | 19 | 신청 기간의 경계 시각 바깥이나 정확히 경계인 요청이 거부된다 |
| 학생용 서버 HTTP | 35 | 다른 학생의 예약 ID로 고치면 `not-found`이고 그 행은 그대로다 |
| 동시 요청 | 4 | 한 학생이 동시에 보낸 신청 8개 가운데 하나만 성공한다 |
| 관리자용 서버 HTTP | 23 | 관리자가 접수를 닫으면 MySQL의 1142가 HTTP 403이 되고, 마스터는 성공한다 |
| API 계약과 설정 | 10 | 응답의 JSON 필드가 웹의 타입과 맞는다 |

코드 3은 시드 데이터에서 `mysql` 클라이언트로 직접 실행한 결과다. 1번 학생은 이미 2027-02 회차에 예약이 있다. 마스터 계정으로 같은 회차에 예약을 하나 더 넣으면 `UNIQUE` 키가 거부하고, 관리자 계정으로 접수를 닫으려 하면 권한이 거부한다. 둘 다 서버 코드를 거치지 않은 데이터베이스 자체의 응답이다.

**코드 3.** 시드 데이터에서의 실행 결과(`gradgown_master`, `gradgown_admin`).

```text
mysql> INSERT INTO gown_reservations (user_id, period_id, /* ... */) VALUES (1, '2027-02', /* ... */);
ERROR 1062 (23000) at line 1: Duplicate entry '1-2027-02-1' for key 'gown_reservations.uq_gown_reservations_active'
mysql> UPDATE gown_periods SET is_open = FALSE WHERE id = '2027-02';
ERROR 1142 (42000) at line 1: UPDATE command denied to user 'gradgown_admin'@'127.0.0.1' for table 'gown_periods'
```

동시 요청 테스트는 3.3.1의 설계를 직접 확인한다. 원본은 쓰기 전에 조회해서 중복을 막았지만, 여기서는 서버가 조회하지 않은 채 8개의 신청이 동시에 경쟁하고, `UNIQUE` 키가 그중 하나만 받아들인다.

### 4.2 실제 규모에서 기존 방식과 비교 (P1, P2)

**방법.** 실제 운영 규모(가입자 306명, 회차의 예약 50건, St:talk 신청 58건, 공지 18건)의 합성 데이터를 MySQL 8.4와 로컬 Firestore 에뮬레이터에 똑같이 넣고, `grad42`의 쿼리와 이 프로젝트의 SQL을 각각 실행했다. Firestore 쪽은 돌려받은 문서 수를, MySQL 쪽은 스토리지 엔진이 읽은 행 수를 쟀다. 에뮬레이터는 실제 Firestore가 아니므로 시간은 비교하지 않고 구조만 비교한다.

**표 4.** 실제 규모에서 같은 일을 할 때 드는 것. 응답 크기는 어림값이다.

| 작업 | `grad42` (Firestore 에뮬레이터) | 이 프로젝트 (MySQL 8.4) |
|---|---|---|
| 모든 예약을 사용자와 함께 모으기(보관) | 요청 615번, 문서 662개(과금 읽기 918번), 291.4 KB | SQL 1번, 50행(19.0 KB), 102행 읽음 |
| 회차에서 학생 한 명 찾기 | 요청 1번, 문서 50개(50.2 KB)를 받아 브라우저에서 찾음 | SQL 1번, 1행(454 B), 55행 읽음 |
| St:talk 멘토와 세션별 인원 세기 | 문서 58개(45.6 KB)를 받아 브라우저에서 셈 | SQL 1번, 8행(443 B), 344행 읽음 |
| 학생에게 보내는 공지 | 문서 1개(20.2 KB), 숨긴 공지 3건 포함 | 15행(13.3 KB), 숨긴 공지 0건 |

**왜 이렇게 나오는가.** 차이는 어디서 거르느냐에서 나온다. 보관 작업에서 `grad42`는 신청이 사용자마다 흩어져 있으므로, 사용자 문서 306개를 하나씩 따라가며 문서 읽기와 하위 컬렉션 쿼리를 차례로 보낸다. 예약이 있는 사용자는 50명뿐이지만 나머지 256명의 빈 쿼리에도 한 번씩 요금이 붙는다. MySQL에서는 예약이 한 테이블에 있으므로 조인 한 번으로 끝난다. 학생 찾기와 인원 세기에서 `grad42`는 회차의 문서를 모두 브라우저로 받아 JavaScript로 거르거나 세고, MySQL은 서버에서 걸러 답만 돌려준다. 공지에서는 읽기 권한이 문서 단위라서 숨긴 공지까지 내려가고, MySQL에서는 뷰가 거른다.

표 4가 MySQL이 덜 읽는다는 뜻은 아니다. 부분 문자열 검색은 인덱스를 쓸 수 없어 회차의 예약을 모두 훑고(55행), 인원 세기는 신청을 두 번 읽고 임시 테이블을 다시 읽는다(344행). 줄어든 것은 데이터베이스 안에서 읽는 양이 아니라 브라우저와 오가는 요청과 데이터, 그리고 문서 단위로 붙던 읽기 요금이다. 실제 규모에서는 `grad42`도 한 회차의 예약이 한 페이지에 다 들어오므로 학생을 찾지 못하는 일은 없었고, 인원 수도 맞았다. 덧붙여 Firebase SDK를 뺀 학생 웹은 첫 화면의 JavaScript가 1,155 KB에서 598 KB로 줄었다.

### 4.3 규모가 커지면

같은 측정을 실제보다 크게 잡은 두 규모에서도 했다(회차의 예약 1,000건과 100,000건). 이 규모는 이 서비스가 겪을 크기가 아니지만, 구조의 차이가 어디서 드러나는지 보여 준다. 예약이 한 페이지(50건)를 넘으면 `grad42`의 검색은 받은 페이지 안에서만 찾으므로, 가운데에 있는 학생을 찾으려면 1,000건에서 페이지 요청 10번(문서 510개), 100,000건에서 1,000번(문서 51,000개, 50.2 MB)이 든다. MySQL은 두 규모 모두 SQL 한 번에 1행을 돌려준다. St:talk 신청이 1,000건을 넘으면 `grad42`의 관리자 화면은 읽기를 멈추고 오류를 보인다.

MySQL 쪽에서는 실행 계획을 보고 인덱스를 더했다. 감사 로그 500,000건에서 거부된 요청의 첫 페이지를 찾을 때, 보조 인덱스가 없으면 500,054행을 읽었다(103 ms). `(created_at, operation_id)` 인덱스를 더하자 303행(0.7 ms)으로 줄었지만, 한 건도 없는 결과를 찾을 때는 이 인덱스를 끝까지 훑어 500,002행(389 ms)을 읽었다. `(outcome, created_at, operation_id)` 인덱스를 더하자 이 경우도 1행(0.3 ms)이 됐다. 시간은 개발 머신의 컨테이너에서 잰 참고값이다.

## 5. 결론

<!-- 발견 1~4는 Claude가 후보 가운데 골랐다(사용자가 고르지 않음). 4의 근거: docs/testing/dynamic.md "테스트를 쓴 사람이 아닌 쪽의 검증", report.md 4.1. 더 잘할 수 있었던 점은 사용자의 답(2026-12-01)이고, "백업, 모니터링, 스키마 변경"은 사용자가 말한 "여러 가지 인프라 관리 도구"의 예로 Claude가 붙였다. 발견 2의 "규모를 확인하기 전에 측정을 설계한 것이 실수였다"도 Claude가 쓴 평가라 사용자 확인이 필요하다. -->

이 프로젝트는 Firebase 위에서 운영 중인 `grad42`의 학위복 대여와 St:talk 신청을 MySQL 8.4로 옮겼다. Firestore의 요금과 한도에 맞춰 사용자 아래로 흩고 한 문서에 몰아넣었던 데이터를 테이블 열한 개로 되돌렸고, 함수 코드에만 있던 규칙은 `UNIQUE`, 외래 키, `CHECK` 제약이 되었으며, 세 곳에 흩어져 있던 등급은 MySQL 계정 셋의 `GRANT`로 모였다. 자동 테스트 257개로 제약과 권한이 동시 요청에서도 지켜지는 것을 확인했고, 실제 규모에서 사용자 전체에 걸친 작업은 요청 615번에서 SQL 한 번이 되었다. 그 대가로 변경이 화면에 바로 반영되지 않게 되었고, 학생끼리의 경계는 서버 코드가 지키게 되었다.

**발견.** 첫째, 데이터의 구조를 정한 것은 데이터의 모양이 아니라 저장소의 요금과 한도였다. 운영할 때는 무료 읽기 한도 안에 머무는 선택이었지만, 그 선택이 찾기, 규칙, 권한에서 비용을 만들었다. 둘째, 처음에는 예약을 회차당 1,000건으로 추정했는데 실제로는 가장 많은 달에도 50건이었다. 실제 규모에서는 성능의 차이가 작았고, 이전의 이득은 구조와 정합성에 있었다. 규모를 확인하기 전에 측정을 설계한 것이 실수였다. 셋째, 서버에서 검색하면 인덱스로 빨리 찾으리라 생각했지만, 실행 계획을 보니 부분 문자열 검색은 인덱스를 쓰지 못하고 회차의 예약을 모두 훑었다. 줄어든 것은 데이터베이스가 읽는 양이 아니라 브라우저로 보내는 양이었다. 넷째, 직접 쓴 테스트가 모두 통과한 뒤에도, 테스트를 쓰지 않은 쪽의 검증이 결함을 더 찾았다. 그 결함은 모두 데이터베이스가 아니라 Java 코드에 있었다. 데이터베이스에 선언한 규칙은 우회되지 않았다.

**더 잘할 수 있었던 점.** 처음부터 관계형 데이터베이스로 시작했을 것이다. Firestore 대신 관계형 데이터베이스를 쓸 수 있는 클라우드 서버를 택했다면, 데이터가 처음부터 관계형이었으므로 구조를 저장소에 맞춰 비틀 일이 없었고, 백업, 모니터링, 스키마 변경처럼 관계형 데이터베이스에 갖춰진 여러 인프라 관리 도구도 쓸 수 있었다. Firebase는 빨리 시작하기에 알맞았지만, 이 서비스의 데이터에는 처음부터 맞지 않았다.

## 참고문헌

<!-- 본문에 처음 나오는 순서로 매겼다(2026-12-01). 웹 문서의 접속일은 최종본에서 적는다. 쓰지 않게 된 "Securely query data"(규칙은 필터가 아니다)는 뺐다. -->
1. Google. *Understand Cloud Firestore billing.* firebase.google.com/docs/firestore/pricing
2. Google. *Control access to specific fields.* firebase.google.com/docs/firestore/security/rules-fields
3. Google. *Best practices for Cloud Firestore.* "Updates to a single document". firebase.google.com/docs/firestore/best-practices <!-- 고정된 문서당 쓰기 한도(초당 1회)는 Firestore Native 문서에 없다(2026-12-01 확인). 이 페이지는 "최대 속도는 작업량에 달렸고, 쓰기가 충분히 잦으면 경합, 지연, 오류가 생긴다"고만 한다. -->

## 부록 A. 전체 스키마

<!-- 근거: docs/report/tables.md 표 1, 표 2, report.md 부록 A 표 A2(컬럼 목록), db/init/01-schema.sql. 컬럼 목록은 2026-11-23 보고서의 것을 옮겼다. -->

![그림 A1. 열한 테이블 전체의 ER 다이어그램. 기본 키와 외래 키 15개를 모두 보이고, 키가 아닌 컬럼은 줄였다. 관계선은 테이블 상자에 붙고, 선의 이름이 참조하는 컬럼이다.](figures/er-full.png)

**표 A1.** Firestore 문서에서 MySQL 테이블로.

| Firestore (`grad42`) | MySQL 테이블 | 바뀐 것 |
|---|---|---|
| `users/{uid}`와 관리자 목록 문서 | `users` | 등급(학생, 관리자, 마스터)이 `role` 컬럼 하나가 된다 |
| `settings/reservation`, 현재 회차의 문서 하나 | `gown_periods` | 회차마다 한 행이라 지난 회차의 설정이 남는다 |
| 그 문서 안의 중첩 map `slotsByDate` | `gown_slots` | 시간대마다 한 행 |
| `users/{uid}/gown_reservations/*` | `gown_reservations` | 수령과 반납 시간대를 외래 키로 가리키고, 시간의 표시 문자열은 더 이상 복사하지 않는다 |
| `settings/mentoring`과 그 안의 `sessions[]`, `options[]` 배열 | `mentoring_events`, `mentoring_sessions`, `mentoring_options` | 세션과 멘토마다 한 행 |
| `users/{uid}/mentoring_registrations/*` | `mentoring_registrations` | 고른 멘토를 복합 외래 키로 가리키고, "선택 안 함"(0)은 `NULL`이 되며, 복사해 두던 이메일은 뺀다 |
| `information/announcements`, 모든 공지가 든 문서 하나 | `announcements`, 뷰 `visible_announcements` | 공지마다 한 행. 학생은 뷰만 읽는다 |
| `information/faq`, 마찬가지 | `faqs` | FAQ마다 한 행 |
| `adminAuditLogs/{operationId}` | `audit_logs` | 요청 ID가 기본 키다 |

**표 A2.** 코드에서 스키마로 옮긴 규칙 전체. 오류 번호는 MySQL의 것이다.

| 규칙 | 원본에서 검사하던 곳 | MySQL에서 지키는 것 | 위반하면 |
|---|---|---|---|
| 학생 한 명은 한 회차에 유효 예약 하나 | 함수의 트랜잭션 안 쿼리 | `UNIQUE (user_id, period_id, reserved_marker)`. `reserved_marker`는 `status = 'reserved'`이면 1, 아니면 `NULL`인 생성 컬럼 | 1062 |
| 학생 한 명은 한 행사에 유효 신청 하나 | 같음 | `mentoring_registrations`에 같은 구성 | 1062 |
| 예약의 두 시간대는 그 예약의 회차 것 | 함수 코드 | 복합 외래 키 `(rent_slot_id, period_id)`, `(return_slot_id, period_id)` → `gown_slots (id, period_id)` | 1452 |
| 고른 멘토는 그 신청의 행사 것 | 함수 코드 | 복합 외래 키 `(event_id, option_no)`. `NULL`은 검사하지 않는다 | 1452 |
| 두 세션에서 같은 멘토를 고를 수 없다 | 함수 코드 | `CHECK (first_option_no <> second_option_no)` | 3819 |
| 두 세션이 모두 "선택 안 함"일 수 없다 | 함수 코드 | `CHECK (first_option_no IS NOT NULL OR second_option_no IS NOT NULL)` | 3819 |
| 대리 수령이면 대리인의 이름과 연락처가 있다 | 함수 코드 | `is_proxy`, `proxy_name`, `proxy_phone`에 걸친 `CHECK` | 3819 |
| 학년은 1~4, 멘토 번호는 1~7 | 함수 코드 | `CHECK ... BETWEEN` | 3819. 범위 밖의 멘토를 가리키는 신청은 외래 키에서 먼저 거부된다(1452) |
| 크기는 s, m, l 가운데 하나 | 함수 코드 | `ENUM` | 1265 |
| 같은 요청은 한 번만 처리한다 | 감사 로그 문서가 있는지 | `audit_logs`의 `PRIMARY KEY (operation_id)` | 1062 |
| 현재 회차와 현재 행사는 하나씩 | 설정 문서가 하나뿐이었다 | `UNIQUE (current_marker)`. `is_current`이면 1, 아니면 `NULL`인 생성 컬럼 | 1062 |
| 무언가가 가리키는 시간대, 회차, 사용자는 지울 수 없다 | 필요 없었다(예약이 시간을 복사해 들고 있었다) | 기본값 `RESTRICT`인 외래 키 | 1451 |

마지막 줄은 복사 대신 참조를 쓰면서 이 설계가 새로 만든 규칙이다.

**표 A3.** 서버 코드에 남은 규칙과 그 이유.

| 규칙 | 스키마가 담지 못하는 이유 |
|---|---|
| 신청, 변경, 취소는 접수가 열려 있고 기간 안일 때만 된다 | 지금 시각에 따라 답이 달라진다 |
| 반납 시각은 수령 시각보다 앞설 수 없다 | 다른 두 행(시간대)의 값을 비교한다 |
| 막아 둔 시간대는 고를 수 없다 | 참조하는 행의 컬럼에 달렸다 |
| 현재 회차의 유효 예약만 바꿀 수 있다 | 어느 회차가 현재인지에 달렸다 |
| 멘토 일곱 명의 이름이 모두 있어야 접수를 열 수 있다 | 다른 테이블의 일곱 행에 걸친 조건이다 |
| 그 사이에 바뀐 예약은 고치지 않는다 | 스키마는 `version` 컬럼만 주고, 서버가 `UPDATE`의 `WHERE`에 `version = ?`를 넣는다 |

**표 A4.** 열한 테이블의 모든 컬럼(`db/init/01-schema.sql`의 순서). 따로 적지 않은 컬럼은 `NOT NULL`이다.

| 테이블 | 컬럼 |
|---|---|
| `users` | `id` BIGINT (PK), `email` VARCHAR(254), `role` ENUM, `created_at` TIMESTAMP, `last_login_at` TIMESTAMP (null) |
| `gown_periods` | `id` CHAR(7) (PK), `is_open` BOOLEAN, `apply_starts_at` TIMESTAMP, `apply_ends_at` TIMESTAMP, `edit_starts_at` TIMESTAMP, `edit_ends_at` TIMESTAMP, `is_current` BOOLEAN, `current_marker` TINYINT (생성, null) |
| `gown_slots` | `id` BIGINT (PK), `period_id` CHAR(7) (FK), `starts_at` TIMESTAMP, `ends_at` TIMESTAMP, `enabled` BOOLEAN |
| `gown_reservations` | `id` BIGINT (PK), `user_id` BIGINT (FK), `period_id` CHAR(7) (FK), `rent_slot_id` BIGINT (FK), `return_slot_id` BIGINT (FK), `status` ENUM, `name` VARCHAR(60), `student_id` VARCHAR(30), `department` VARCHAR(60), `phone` VARCHAR(30), `size` ENUM, `is_proxy` BOOLEAN, `proxy_name` VARCHAR(60) (null), `proxy_phone` VARCHAR(30) (null), `created_by` BIGINT (FK), `version` INT, `created_at` TIMESTAMP, `updated_at` TIMESTAMP, `reserved_marker` TINYINT (생성, null) |
| `mentoring_events` | `id` CHAR(7) (PK), `is_open` BOOLEAN, `apply_starts_at` TIMESTAMP, `apply_ends_at` TIMESTAMP, `event_date` DATE, `location` VARCHAR(200), `intro` VARCHAR(3000), `notes` JSON, `epic_folio_url` VARCHAR(500), `is_epic_folio_link_open` BOOLEAN, `is_current` BOOLEAN, `current_marker` TINYINT (생성, null) |
| `mentoring_sessions` | `event_id` CHAR(7) (PK, FK), `session_no` TINYINT (PK), `label` VARCHAR(30), `starts_at` TIMESTAMP, `ends_at` TIMESTAMP |
| `mentoring_options` | `event_id` CHAR(7) (PK, FK), `option_no` TINYINT (PK), `name` VARCHAR(200) |
| `mentoring_registrations` | `id` BIGINT (PK), `user_id` BIGINT (FK), `event_id` CHAR(7) (FK), `first_option_no` TINYINT (FK, null), `second_option_no` TINYINT (FK, null), `status` ENUM, `name` VARCHAR(60), `department` VARCHAR(60), `student_id` VARCHAR(30), `grade` TINYINT, `phone` VARCHAR(30), `created_by` BIGINT (FK), `version` INT, `created_at` TIMESTAMP, `updated_at` TIMESTAMP, `reserved_marker` TINYINT (생성, null) |
| `announcements` | `id` BIGINT (PK), `title` VARCHAR(200), `content` TEXT, `category` VARCHAR(30), `is_pinned` BOOLEAN, `is_visible` BOOLEAN, `is_popup` BOOLEAN, `popup_order` INT (null), `show_on_home` BOOLEAN, `author_id` BIGINT (FK), `created_at` TIMESTAMP, `updated_at` TIMESTAMP |
| `faqs` | `id` BIGINT (PK), `question` VARCHAR(500), `answer` TEXT, `category` VARCHAR(30), `tags` JSON, `display_order` INT, `is_visible` BOOLEAN, `created_at` TIMESTAMP, `updated_at` TIMESTAMP |
| `audit_logs` | `operation_id` VARCHAR(128) (PK), `domain` VARCHAR(20), `action` VARCHAR(40), `actor_id` BIGINT (FK), `target_id` BIGINT (null), `outcome` ENUM, `failure_kind` ENUM (null), `error_code` VARCHAR(40) (null), `created_at` TIMESTAMP(3), `completed_at` TIMESTAMP(3) (null) |

## 부록 B. 실행 화면

두 서버와 두 웹을 로컬에서 띄워 헤드리스 Chrome으로 찍은 화면이다. 화면의 이름, 학번, 전화번호는 모두 시드 데이터의 가짜 값이다.

![화면 B1. 학생 웹(모바일). 유효한 학위복 예약 하나와 변경, 취소 버튼.](figures/screen-student-me.png)

![화면 B2. 관리자 웹. 조회만 하는 관리자(admin01@example.com)로 로그인해 회차 전체에서 예약을 검색한 결과(3.3.2의 코드 2).](figures/screen-admin-search.png)

![화면 B3. 관리자 웹. St:talk 멘토와 세션별 신청 인원. SQL의 GROUP BY 한 번으로 센다.](figures/screen-admin-counts.png)

## 부록 C. 로컬에서 실행하기

<!-- 저장소 README.md의 명령과 같다(2026-12-01 확인). 테스트 수 257은 2026-11-23 실행 기준. -->

Docker, JDK 21, Node.js 22가 필요하다.

```sh
docker compose up -d --wait               # MySQL 8.4, 127.0.0.1:3306. 처음 뜰 때 db/init/*.sql이 실행된다
./gradlew :student-server:bootRun         # 학생용 서버, http://127.0.0.1:8080
./gradlew :admin-server:bootRun           # 관리자용 서버, http://127.0.0.1:8081
(cd web && npm ci && npm run dev)         # 학생 웹, http://127.0.0.1:5173
(cd admin-web && npm ci && npm run dev)   # 관리자 웹, http://127.0.0.1:5174
./gradlew test                            # 테스트 전체. 테스트용 MySQL 컨테이너를 따로 띄운다
```

테스트 로그인 화면에서 시드 계정을 고른다. 학생 웹은 `student01@example.com`~`student05@example.com`, 관리자 웹은 `admin01@example.com`(조회만)과 `master01@example.com`이다. 4절의 측정 결과와 실행 계획 전체는 저장소의 `eval/results/`에 있고, 측정 방법은 `eval/README.md`에 있다.

