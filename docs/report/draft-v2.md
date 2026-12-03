<!-- 새 보고서 초안 (2026-11-28 시작). 한국어로 쓰고 다 쓴 뒤 영어로 옮긴다. 형식은 과제 슬라이드 "1. Project Introduction" 4~14쪽을 따른다. 기존 보고서(report.md)와 docs/의 문서를 재료로 쓴다. -->

<!--
## 이어서 쓰는 방법 (새 세션용 인계, 2026-12-01)

진행 방식: 슬라이드의 블럭을 하나씩 쓴다. 블럭마다 사용자에게 필요한 내용을 질문하고, 답을 받아 쓴 뒤 다음 블럭으로 넘어간다.
블럭 순서: 서론 ①~⑥ → 2 배경과 동기 → 3 설계와 구현 (1) 전체 구조 (2) 설계 (3) 구현 (4) 단점·안정성·견고성 → 4 평가 (1) 결과와 이유 (2) 수치 분석 (3) 기존 방식과 비교 → 5 결론 → 초록(마지막).

진행 상황 (2026-12-03 갱신): 완성. 영어본이 docs/report/report.md(제출본)이고 이 파일은 그 한국어 원본이다. 한국어를 먼저 고치고 report.md를 따라 고친다. 빌드: cd docs/report && node build-report.mjs. 제출용(이름과 학번 포함)은 AUTHOR="이름 학번" node build-report.mjs --out submission/report.pdf (submission/은 커밋하지 않는다). 본문(제목~참고문헌)은 6쪽, 그림 1은 폭 74%. 2026-12-03에 docs/validation/submission-constraints.md 기준의 평가를 받아 한 번 더 고쳤다(고친 것은 outline.md의 "2026-12-03 검증 뒤에 고친 것").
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
- ④: 서버를 나눈 이유는 3.1에서 다룬다(12-02 분량 줄이며 ④에서 뺐다). 등급별 DB 계정은 ④에서 한 줄만.

③ 둘째 문단(Firebase 안에서 고치는 방법)은 2026-12-02에 강의자료 근거의 문장으로 바꿨다. 확인되지 않은 논리는 이제 본문에 없다.
-->

# Firestore 문서에서 관계형 스키마로: 졸업 준비 서비스의 데이터, 규칙, 권한을 스키마에 담기
<!-- 영어 제목(번역 때): From Firestore Documents to a Relational Schema: Data, Rules, and Roles of a Graduation Service. 2026-12-01 사용자 선택. grad42는 정식 이름이 아니라 제목에 넣지 않는다. 보고서의 중심은 이전이 아니라 스키마다. -->

(작성자 이름, 학번)
<!-- 공개 저장소라서 실제 이름과 학번은 커밋하지 않는다(AGENTS.md 규칙 2). 제출용 PDF를 만들 때 build-report.mjs가 AUTHOR 환경 변수로 채운다. -->

> **초록.** `grad42`는 내가 Firebase 위에서 만들어 운영해 온 졸업 준비 서비스로, 학위복 대여와 졸업생 멘토링 신청을 처리한다. Firestore의 문서 단위 요금과 쓰기 한도에 맞춰 데이터의 일부는 사용자 아래로 나누고 나머지는 한 문서에 몰아넣었고, 그 결과 사용자 전체를 훑어야 하는 작업, 함수 코드에만 있는 규칙, 세 곳에서 정하는 권한이 남았다. 두 업무의 데이터를 외래 키로 이은 MySQL 8.4 테이블 열한 개로 다시 설계하고, 규칙은 `UNIQUE`, 외래 키, `CHECK` 제약으로 스키마에 옮기고, 세 등급은 권한이 다른 MySQL 계정 셋에 대응시켰다. 자동 테스트 257개가 모두 통과했고, 그중 데이터베이스를 쓰는 테스트는 실제 MySQL에서 돌려 제약과 권한이 동시 요청에서도 지켜지는 것을 확인했다. 실제 운영 규모의 합성 데이터에서 모든 예약을 사용자와 함께 모으는 데 원본의 보관 루틴은 Firestore 요청 615번이 들었지만 이제 SQL 조인 한 번이 같은 행을 돌려주며, 숨긴 공지는 더 이상 브라우저로 가지 않는다. 이득은 데이터베이스가 읽는 양이 아니라 구조와 정합성에 있고, 그 값으로 실시간 반영을 잃고 학생끼리의 경계는 서버 코드만이 지키게 되었다.

## 1. 서론

<!-- ① 왜 이 주제가 중요한가 -->
<!-- 2026-12-02: 강의자료(13주차 9장)의 NoSQL 장단점으로 틀을 바꿨다. Firestore는 트랜잭션을 지원하므로 "트랜잭션이 없다"고 쓰지 않는다. -->
Cloud Firestore 같은 NoSQL 문서 데이터베이스는 데이터가 아주 크고 빠르게 늘어나는 경우를 위해 만들어졌다. 이런 저장소는 높은 확장성을 얻는 대가로 SQL과 데이터베이스 기능의 일부를 내주고, 질의 처리를 애플리케이션에 맡긴다[1]. Firebase는 여기에 인증과 서버 없는 실행 환경을 더해, 운영 인력이 적은 서비스도 서버 없이 빠르게 시작할 수 있게 한다. 그러나 Firestore는 데이터를 문서 단위로 저장하고, 문서 단위로 요금을 매기고, 문서 단위로 권한을 준다. 읽기 요금은 쿼리를 처리하려고 읽은 문서마다 붙고 결과가 없는 쿼리에도 한 번은 붙으며[2], 읽기 권한은 문서 전체에 한 번에 주어지며[3], 한 문서에 너무 자주 쓰면 경합, 지연, 오류가 생긴다[4]. 다루는 데이터가 작고 서로를 참조하는 관계형 데이터라면, 확장성이라는 이득은 쓰이지 않고 구조만 요금과 한도에 맞춰 정해진다. 그 대가는 데이터를 찾을 때, 규칙을 지킬 때, 권한을 나눌 때 나온다. 이 보고서는 실제로 운영 중인 서비스 하나의 데이터를 관계형 스키마로 다시 설계하면서, 그 구조를 키로 서로를 가리키는 테이블로 바꾸면 무엇이 달라지고 무엇을 잃는지 살펴본다.

<!-- ② 문제 정의 -->
<!-- P2: "무료 한도를 넘길 뻔함"은 사용자의 경험이다. 보관 함수의 예는 grad42 firebase/functions/reservation-archive.js(사용자마다 get 한 번과 하위 컬렉션 쿼리 한 번). "300 읽기"는 사용자가 든 예일 뿐이라 쓰지 않는다. 시간이 느리다는 주장은 재지 않았으므로 하지 않는다. -->
내가 Firebase 위에서 운영해 온 졸업 준비 서비스 `grad42`에서 이 대가를 직접 겪었다.

- **P1 구조가 요금과 한도에 맞춰졌다.** 공지와 FAQ는 화면을 열 때 읽기 한 번으로 끝나도록 각각 문서 하나에 몰아넣었다. 하루 무료 읽기 한도 때문이다. 예약과 St:talk 신청은 여러 학생이 동시에 쓰므로 한 문서에 모으지 못하고 사용자 문서 아래(`users/{uid}/gown_reservations/{id}`)로 나눴다. 둘 다 데이터에서 나온 선택이 아니다. 예약은 사용자의 일부가 아니다.
- **P2 찾으려면 전부 읽는다(성능, 비용).** 신청이 사용자마다 흩어져 있어, 사용자 전체에 걸친 작업은 사용자 문서를 하나씩 따라가야 한다. 예약을 보관하는 함수는 가입자 306명에게 600번 넘게 요청하고, 예약이 없는 사용자의 빈 쿼리에도 요금이 붙는다[2]. 개발 중에는 하루 무료 읽기 한도 5만 번[2]을 넘길 뻔했다. 관리자 검색은 예약 50건인 한 페이지만 본다.
- **P3 규칙이 코드에만 있다(정합성).** "회차당 유효 예약 하나", "시간대는 그 회차의 것" 같은 규칙은 함수가 트랜잭션 안에서 조회해 검사한다. Firestore는 트랜잭션은 지원하지만 문서에 걸친 유일성이나 참조를 제약으로 선언할 수 없어, 함수에 결함이 있으면 막을 것이 없다.
- **P4 권한이 흩어져 있다.** 조회만 하는 관리자 등급 하나를 더하려고 보안 규칙, 관리자 목록 문서, 함수의 권한 표를 함께 고쳐 손으로 맞춰야 했고, 꽤 오래 걸렸다. 또 읽기 권한이 문서 단위라[3], 한 문서에 모은 공지 가운데 숨긴 것까지 모든 방문자에게 내려간다.

<!-- ③ 기존 방식과 비교 -->
이 작업은 운영 중인 서비스의 이전이고 연구가 아니므로, 비교의 기준은 같은 서비스의 기존 방식인 Firebase 위의 `grad42`다(4절). 강의에서 다룬 대로 NoSQL 저장소와 관계형 데이터베이스는 확장성과 데이터베이스 기능을 맞바꾸는데[1], 가입자 306명, 한 해 대여 신청 90건인 이 서비스에는 그 확장성이 필요 없다.

<!-- ④ 제안 -->
이 보고서에서는 `grad42`의 두 웹을 가져와 백엔드를 MySQL 8.4와 Spring Boot 서버 둘로 바꾸고, 네 문제에 데이터베이스의 기능으로 답한다. P1에는 외래 키로 이은 테이블 11개를, P2에는 찾은 행만 돌려주는 서버의 SQL을, P3에는 `UNIQUE`, 외래 키, `CHECK` 제약을, P4에는 권한이 다른 MySQL 계정 셋과 숨긴 공지를 거른 뷰를 둔다.

<!-- ⑤ 평가 요약 + Contribution 3개 이상: 분석, 설계와 구현, 평가 -->
<!-- 테스트 수와 구성은 2026-11-23 실행 기준(report.md 표 2). 다시 돌리지 않았다. 측정 수치는 eval/results/real.md(2026-12-01, 실제 규모). 과금 읽기 918은 사용자 목록 요청을 돌려받은 문서마다 한 번으로 센 값이고, 그것이 실제 과금과 같은지는 확인하지 않았다(eval/README.md). -->
평가에서는 자동 테스트로 제약과 권한이 지켜지는지를 한 학생의 신청 여덟 개가 동시에 경쟁하는 경우까지 확인했고(4.1), 실제 운영 규모의 합성 데이터에 원래의 Firestore 쿼리와 새 SQL을 실행했다(4.2). 학생 한 명을 찾을 때 브라우저로 가는 데이터는 50.2 KB가 아니라 454 B였지만, MySQL은 여전히 회차를 훑었다.

이 작업의 기여는 다음과 같다.

1. *분석.* `grad42`의 구조가 Firestore의 요금과 한도에 맞춰 정해진 지점과, 코드에만 있던 규칙 가운데 스키마로 옮길 수 있는 것을 가려냈다.
2. *설계와 구현.* 제약을 쓴 테이블 11개의 스키마, 권한이 다른 DB 계정 셋과 뷰 하나를 설계하고 원래의 웹에 연결했다.
3. *평가.* 제약과 권한이 지켜지는지 테스트하고, 같은 데이터에서 두 방식이 오가는 요청과 데이터, 읽는 양을 비교했다.
4. *한계.* 실시간 반영이 없어지고 학생끼리의 경계가 서버 코드로 옮겨 간 것을 적었다.

<!-- ⑥ 나머지 구성 -->
2절은 `grad42`가 Firebase 위에서 어떻게 돌아가는지와 이전의 동기를 설명한다. 3절은 스키마, 계정 권한, 서버의 설계와 구현을 보인다. 4절은 테스트와 비교 측정의 결과를 보이고 그렇게 나온 이유를 분석한다. 5절은 결론을 맺는다.

## 2. 배경과 동기

<!-- 2026-12-01 서론에 맞춰 다시 씀. 2절은 구조를 사실대로 보이고, 왜 그렇게 됐는지와 그 대가는 1절이 말한다. 규모 수치는 사용자가 2026-12-01에 알려 준 운영 값이다. 대여 신청의 연도(2026년)는 사용자가 확인했다(2026-12-03). 근거 코드: grad42 firebase/firestore.rules, firebase/functions/admin-policy.js. -->
**서비스.** `grad42`는 서울과학기술대학교 제42대 총졸업준비위원회의 홈페이지를 겸하는 웹 서비스로, 내가 혼자 만들고 운영했다(정식 이름이 없어 저장소 이름으로 부른다). *학위복 대여*에서는 학생이 그 회차의 수령 시간대, 반납 시간대, 크기를 고르고, 졸업생 멘토링 행사인 *St:talk*에서는 두 세션에서 멘토를 한 명씩 고른다. 두 업무 모두 회차, 선택지(시간대나 멘토), 신청으로 이루어지고, 등급은 학생, 조회만 하는 관리자, 마스터 셋이다. 가입자는 306명이고, 2026년 2~11월의 대여 신청은 90건(가장 많은 2월에 50건), St:talk 신청은 두 학기에 58명과 37명이었다.

**Firebase에서의 구조.** 모든 상태는 Firebase의 NoSQL 문서 데이터베이스인 Cloud Firestore에 있다. 신청은 `users/{uid}` 아래의 하위 컬렉션에 하나씩, 회차의 설정은 업무마다 문서 하나(시간대는 중첩 map, 멘토는 배열)에, 공지와 FAQ는 각각 문서 하나에 map으로 들어 있다. 쓰기는 Cloud Functions의 호출형 함수 셋이 검사한 뒤 트랜잭션으로 하고, 읽기는 보안 규칙이 정한다. 학생은 자기 하위 컬렉션만 읽고, 설정과 공지는 누구나 읽는다. 학생 웹은 Firestore SDK가 든 JavaScript를 받아 실행한 뒤에야 데이터를 요청할 수 있어서 첫 화면이 무거웠다.

**동기.** 내년에도 운영할 이 서비스의 백엔드를 관계형 데이터베이스로 옮기려 하며, 이 과제에서 그 데이터베이스 부분을 로컬에서 만들고 시험했다. 합성 데이터만 쓰고, 데이터베이스와 관계없는 기능(Google 로그인, 암호화, 메일, 요청 수 제한)은 뺐다. 로그인은 테스트 계정을 고르는 것으로 대신했다. 인증은 두 방식에 공통이고, 실제 로그인을 붙여도 서버가 세션의 사용자 ID를 쓰는 구조는 그대로다.

<!-- 첫 화면(2026-12-03에 "Firebase에서의 구조" 문단의 끝 문장으로 합쳤다): 시간 수치는 쓰지 않는다(10.85초는 Lighthouse 모바일 시뮬레이션 값이라 체감과 다르다). reCAPTCHA, App Check도 쓰지 않는다. 평가에는 첫 화면 JS 1,155 KB → 598 KB만 보조로 싣는다(eval/results/bundle.md). -->
## 3. 설계와 구현

<!-- 구성(2026-12-01 사용자 확인): 3.1 전체 구조(목표, 설계 방향, 그림 1) / 3.2 설계: 데이터 모델과 ER(P1), 제약(P3), 권한(P4) / 3.3 구현: 실제 코드. 예약 INSERT와 오류 1062 처리, 검색 SQL(P2), 관리자 서버의 계정 고르기 / 3.4 단점과 안정성: 실시간 반영이 없어짐, 학생 간 경계가 서버 코드에 있음과 그 테스트 -->

### 3.1 전체 구조

이 설계의 목표는 요금과 한도가 정했던 구조를 서로를 가리키는 테이블로 바꾸고, 코드가 지키던 규칙과 권한을 데이터베이스가 강제하게 하는 것이다. 설계의 방향은 넷이다. 기존 방식과 직접 비교할 수 있도록 화면과 업무 규칙은 바꾸지 않는다. 행의 값만으로 판단할 수 있는 규칙은 제약으로 두고, 신청 기간처럼 지금 시각에 달린 검사는 서버에 남긴다. 등급은 데이터베이스 계정이 나누고, 학생과 학생은 서버가 세션의 사용자 ID로 쿼리를 걸러 나눈다. Firestore에서는 브라우저가 데이터베이스에 직접 붙어 사용자별 규칙을 데이터베이스가 가져야 했다. 서버가 사이에 들어오면 이 경계는 일반적인 웹 서비스처럼 서버로 옮겨 간다. 끝으로 스키마는 프레임워크가 만들지 않고 손으로 쓴 SQL(`db/init/01-schema.sql`)이며, 주요 쿼리는 코드에 SQL 그대로 드러난다. 그림 1은 그 결과로, 학생용 서버는 학생 계정으로만, 관리자용 서버는 로그인한 사람의 등급에 맞는 계정으로 MySQL에 접속한다.

![그림 1. 전체 구조. 등급 사이의 경계는 DB 계정이 지킨다. 학생용 서버는 gradgown_student로만 접속하고, 관리자용 서버는 로그인한 사람의 등급에 따라 요청마다 gradgown_admin이나 gradgown_master를 고른다.](figures/architecture.png)

### 3.2 설계

<!-- 근거: docs/report/tables.md 표 1~3, docs/decisions/data-model.md, db/init/01-schema.sql, 02-views.sql, 03-accounts.sql. 전체 ER 그림(figures/er-full.png)과 표 1~3의 전체판은 부록에 싣는다. -->

#### 3.2.1 데이터 모델 (P1)

![그림 2. 학위복 대여의 핵심 테이블과 키, 제약 컬럼. 실선은 외래 키이고, 점선은 외래 키가 없는 ID 참조다(대상이 지워져도 감사 기록이 남도록). 열한 테이블 전체는 부록의 그림 A1에 있다.](figures/er-gown-compact.png)

Firestore에서 사용자 문서 아래에 흩어져 있던 신청을 독립된 테이블로 꺼내고, 문서 안에 중첩 map이나 배열로 들어 있던 것은 한 항목에 한 행이 되게 나눴다. 그 결과 학위복 대여의 사용자, 회차, 시간대, 예약, St:talk의 행사, 세션, 멘토, 신청, 그리고 공지, FAQ, 감사 로그의 열한 테이블과 뷰 하나가 된다(문서와 테이블의 대응은 부록 표 A1). 등급은 `users`의 `role` 컬럼 하나가 되고, 회차의 설정은 회차마다 한 행이라 지난 회차의 설정도 남는다. 예약은 사용자, 회차, 수령과 반납 시간대를 외래 키로 가리키며, 원본처럼 시간의 표시 문자열을 복사해 들고 있지 않는다. 그림 2는 학위복 대여의 다섯 테이블이다.

이 구조에서는 Firestore에서 구조를 정하던 기준이 사라진다. 읽기 요금이 문서 단위로 붙지 않고 동시에 들어온 신청은 서로 다른 행에 쓰이므로, 공지를 몰아넣거나 신청을 사용자마다 나눌 이유가 없다. 사용자 전체에 걸친 작업은 조인 한 번이 된다.

#### 3.2.2 제약 (P3)

함수 코드가 검사하던 규칙 가운데 행의 값만으로 판단할 수 있는 것은 모두 스키마로 옮겼다. 표 1은 그 대표다.

**표 1.** 코드에서 스키마로 옮긴 규칙(대표). 전체 12개는 부록의 표 A2에 있다.

| 규칙 | 원본에서 검사하던 곳 | MySQL에서 지키는 것 | MySQL 오류 |
|---|---|---|---|
| 학생 한 명은 한 회차에 유효 예약 하나 | 함수의 트랜잭션 안 쿼리 | `UNIQUE (user_id, period_id, reserved_marker)` | 1062 |
| 예약의 두 시간대는 그 예약의 회차 것 | 함수 코드 | 복합 외래 키 `(rent_slot_id, period_id)`, `(return_slot_id, period_id)` | 1452 |
| 두 세션에서 같은 멘토를 고를 수 없다 | 함수 코드 | `CHECK (first_option_no <> second_option_no)` | 3819 |
| 같은 요청은 한 번만 처리한다 | 감사 로그 문서가 있는지 | `audit_logs`의 `PRIMARY KEY (operation_id)` | 1062 |

두 가지는 MySQL의 기능에 맞춰 만들었다. 첫째, "유효 예약 하나"는 취소된 예약을 빼고 세야 하는데, MySQL에는 조건을 단 부분 인덱스가 없다. 그래서 `status`가 `reserved`일 때만 1이고 아니면 `NULL`인 생성 컬럼 `reserved_marker`를 `UNIQUE`에 넣었다. `UNIQUE`는 `NULL`끼리의 중복을 허용하므로 취소된 예약은 몇 개든 남고, 유효한 예약만 둘이 될 수 없다. 둘째, `gown_slots`에 `(id, period_id)`의 유일 키를 두고 예약이 그 두 컬럼을 함께 가리키게 해, 다른 회차의 시간대를 고른 예약은 참조할 행이 없어 거부된다.

시간에 따라 답이 달라지는 규칙은 서버에 남았다. 신청 기간 안인지, 반납 시각이 수령 시각보다 늦은지(다른 두 행의 비교), 고른 시간대가 막혀 있지 않은지(참조하는 행의 컬럼) 같은 것이다. 동시에 같은 예약을 고치는 것은 스키마가 `version` 컬럼만 제공하고, 서버가 `UPDATE`의 `WHERE`에 `version = ?`를 넣어 막는다.

#### 3.2.3 권한 (P4)

원본에서 세 곳에 나뉘어 있던 등급은 MySQL 계정 셋과 그 `GRANT`로 모였다(표 2). 조회만 하는 관리자는 모든 테이블에 `SELECT`만 가진 계정 하나다. 학생 계정은 예약을 지울 수 없고(취소는 상태를 바꾼다), 컬럼 단위 권한 때문에 예약의 주인이나 회차를 바꿀 수 없으며, 공지는 숨긴 것을 거른 뷰 `visible_announcements`로만 읽는다.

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

이 권한은 등급을 나눌 뿐 학생 한 명 한 명을 나누지 못한다. 학생을 나누는 일은 서버에 남는다(3.4).

### 3.3 구현

<!-- 근거: student-server ReservationRepository.insert, ReservationService.create, admin-server GownAdminRepository.findReservations, Page.java(검색어 이스케이프), core MySqlError. 코드는 줄였다(파라미터 일부를 …로). -->

두 서버는 Java 21로 쓴 Spring Boot 애플리케이션이고, JDBC 위에서 Spring의 `JdbcClient`로 MySQL에 접속하며, SQL은 저장소 클래스 안에 문자열 그대로 있다. 학생용 서버는 `gradgown_student`로 접속하는 연결 풀 하나를 쓴다. 관리자용 서버는 `gradgown_admin`과 `gradgown_master`의 풀을 하나씩 두고, `RoleRoutingDataSource`(Spring의 `AbstractRoutingDataSource`)가 요청마다 로그인한 사람의 등급으로 하나를 고르므로, 관리자의 쓰기는 조회 전용 계정으로 MySQL에 닿아 거기서 거부된다. 전체는 Docker, JDK 21, Node.js 22로 로컬에서 돈다. `docker compose up`이 MySQL을 띄워 `db/init/*.sql`을 적용하고, `./gradlew :student-server:bootRun`과 `:admin-server:bootRun`이 두 서버를 띄운다(부록 C, 소스는 github.com/beeean17/gradgown). 이 절은 데이터베이스와 주고받는 코드 가운데 서론의 문제에 답하는 둘을 보인다.

#### 3.3.1 예약 신청: 먼저 확인하지 않고 넣는다 (P3)

원본의 함수는 예약을 쓰기 전에 트랜잭션 안에서 "이 학생에게 유효 예약이 있는가"를 조회했다. 이 구현은 그 조회를 건너뛰고 바로 `INSERT`한다(코드 1). 이미 유효 예약이 있으면 3.2.2의 `UNIQUE` 키가 그 행을 오류 1062로 거부하고, 서비스는 그 오류를 "이미 예약이 있다"는 응답으로 바꾼다. 규칙은 데이터베이스가 강제하고, 서버는 그 오류를 사용자가 읽을 응답으로 바꿀 뿐이다. 같은 학생이 동시에 여러 번 신청해도 `UNIQUE` 키는 하나만 받아들이므로, 조회와 쓰기 사이에 다른 요청이 끼어드는 경우를 서버가 따로 막을 필요가 없다(4.1).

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

`MySqlError.is`는 스프링이 감싼 예외에서 MySQL 오류 번호를 꺼낸다. 예약의 수정과 취소는 `UPDATE ... WHERE id = ? AND user_id = ? AND version = ?`로 하고, 바뀐 행이 없으면 남의 예약이거나 그 사이에 다른 요청이 고친 것이다.

#### 3.3.2 관리자 검색: 회차 전체에서 찾고 찾은 행만 돌려준다 (P2)

원본의 관리자 화면은 한 페이지(예약 50건)를 받아 그 안에서 검색했다. 이 구현은 검색어를 SQL의 `WHERE`에 넣어 회차 전체에서 찾고, 찾은 행만 돌려준다(코드 2). 페이지는 `OFFSET` 대신 마지막으로 본 예약 ID(`r.id < :cursor`)로 넘기고, 다음 페이지가 있는지 알려고 한 건을 더 읽는다(`size + 1`). 검색어에 든 `%`와 `_`는 이스케이프해서 와일드카드로 해석되지 않게 한다.

**코드 2.** 회차 안의 예약 검색(`GownAdminRepository.findReservations`에서 줄임).

```java
jdbc.sql("""
    SELECT r.id, r.status, r.name, r.student_id, r.phone, ..., u.email, rent_slot.starts_at, ...
    FROM gown_reservations AS r JOIN users AS u ON u.id = r.user_id
    JOIN gown_slots AS rent_slot ON rent_slot.id = r.rent_slot_id    -- 반납 시간대도 같다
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

부분 문자열 검색(`LIKE '%…%'`)은 이름이나 전화번호의 인덱스를 쓸 수 없으므로, MySQL은 예약을 하나씩 보며 검색어를 비교한다. 실제 규모의 실행 계획에서는 기본 키를 역순으로 훑으며 회차와 검색어를 함께 걸렀다. 그래서 읽는 행은 회차의 예약 수에 따라 늘고(4.2), 작아지는 것은 브라우저로 보내는 데이터뿐이다.

### 3.4 단점과 안정성

<!-- 근거: docs/decisions/evaluation.md "한계로 적을 것"(30초 폴링), report.md 4.4(is_open 경쟁), student-server UserBoundaryTest(남의 예약·신청을 고치거나 취소하지 못함, 내 목록에는 내 것만), ReservationService.create(접수 여부와 기간을 서버가 다시 검사). -->

이 설계에는 Firebase 판에 없던 단점이 둘 있다. 하나는 변경이 화면에 바로 반영되지 않는 것이다. Firestore는 바뀐 문서를 열린 화면에 밀어 주었지만, 학생 웹은 이제 30초마다 다시 읽는다. 다만 신청 기간은 날 단위로 열리고 닫히며, 서버가 `INSERT` 전에 기간을 다시 확인하므로 닫힌 뒤에 온 신청은 거부된다. 다른 하나는 학생과 학생을 데이터베이스가 아니라 서버 코드가 나눈다는 것이다. 쿼리 하나에서 `user_id` 조건을 빠뜨리면 다른 학생의 행이 보인다. 컬럼 단위 권한이 지키는 것은 서버도 바꿀 수 없는 예약의 주인 컬럼뿐이고, 나머지는 서버 테스트로 확인했다(4.1).

견고성은 데이터베이스에 기댄다. 같은 요청이 다시 와도 요청 ID가 감사 로그의 기본 키이므로 한 번만 처리되고, 서버 코드에 결함이 있어도 등급을 넘는 쓰기는 MySQL이 거부한다. 빈틈이 하나 남아 있다. 서버가 접수 여부를 잠금 없이 읽기 때문에, 마스터가 접수를 닫는 것과 거의 같은 때에 들어온 신청은 닫힌 직후에 저장될 수 있다.

## 4. 평가

<!-- 근거: 4.1 테스트 수는 2026-11-23 실행(report.md 표 2), mysql 출력은 시드 데이터에서 실행한 것(outline.md "코드 4의 출처"). 4.2는 eval/results/real.md(2026-12-01). 4.3은 eval/results/actual.md, x100.md(2026-11-19). 번들은 eval/results/bundle.md. 화면 갈무리는 부록 B. -->

4.1은 데이터베이스로 옮긴 규칙과 권한이 실제로 지켜지는지 확인하고, 4.2는 같은 일을 기존 방식과 이 프로젝트로 했을 때를 비교한다. 두 웹이 동작하는 화면은 부록 B에 있다.

### 4.1 제약과 권한이 지켜지는가 (P3, P4)

자동 테스트 257개가 모두 통과했다(2026-11-23 실행). 업무 규칙 테스트 19개는 데이터베이스가 필요 없고, 데이터베이스를 쓰는 테스트는 모두 `db/init`의 스크립트로 초기화한 실제 MySQL 8.4.13 컨테이너에서 돈다(종류별 구성은 부록 표 D1). 스키마 테스트는 금지된 행이 거부되는 것과 허용된 행이 들어가는 것을 함께 확인하고, 권한 테스트는 각 계정으로 직접 접속해 허용과 거부를 확인한다. 서버 테스트는 다른 학생의 예약 ID로 고치면 `not-found`가 나고 그 행이 그대로인지도 확인한다.

코드 3은 시드 데이터에서 `mysql` 클라이언트로 직접 실행한 결과다. 1번 학생은 이미 2027-02 회차에 예약이 있다. 마스터 계정으로 같은 회차에 예약을 하나 더 넣으면 `UNIQUE` 키가 거부하고, 관리자 계정으로 접수를 닫으려 하면 권한이 거부한다. 두 거부 모두 서버 코드를 거치지 않았다.

**코드 3.** 시드 데이터에서의 실행 결과(`gradgown_master`, `gradgown_admin`).

```text
mysql> INSERT INTO gown_reservations (user_id, period_id, /* ... */) VALUES (1, '2027-02', /* ... */);
ERROR 1062 (23000) at line 1: Duplicate entry '1-2027-02-1' for key 'gown_reservations.uq_gown_reservations_active'
mysql> UPDATE gown_periods SET is_open = FALSE WHERE id = '2027-02';
ERROR 1142 (42000) at line 1: UPDATE command denied to user 'gradgown_admin'@'127.0.0.1' for table 'gown_periods'
```

동시 요청 테스트는 3.3.1의 설계를 확인한다. 서버가 조회하지 않은 채 한 학생의 신청 8개가 동시에 경쟁해도 `UNIQUE` 키가 하나만 받아들인다.

### 4.2 실제 규모에서 기존 방식과 비교 (P1, P2)

**방법.** 실제 운영 규모(가입자 306명, 회차의 예약 50건, St:talk 신청 58건, 공지 18건)의 같은 합성 데이터를 MySQL 8.4와 로컬 Firestore 에뮬레이터에 넣고, `grad42`의 쿼리와 이 프로젝트의 SQL을 실행했다. Firestore는 돌려받은 문서 수를, MySQL은 스토리지 엔진이 읽은 행 수를 쟀다. 에뮬레이터는 실제 Firestore가 아니므로 시간은 비교하지 않았다. 이 프로젝트에는 보관 기능이 없어서, 첫 줄의 MySQL 쪽은 같은 명단을 모으는 조인을 이 비교를 위해 따로 썼다.

**표 3.** 실제 규모에서 같은 일을 할 때 드는 것. 응답 크기는 어림값이다. *돌려받은 문서마다 한 번, 결과가 없는 쿼리마다 한 번으로 셌다[2]. 사용자 목록 요청을 문서마다 한 번으로 센 것은 요금 문서에 명시되어 있지 않다.

| 작업 | `grad42` (Firestore 에뮬레이터) | 이 프로젝트 (MySQL 8.4) |
|---|---|---|
| 모든 예약을 사용자와 함께 모으기(보관) | 요청 615번, 문서 662개(과금 읽기 918번으로 셈*), 291.4 KB | SQL 1번, 50행(19.0 KB), 102행 읽음 |
| 회차에서 학생 한 명 찾기 | 요청 1번, 문서 50개(50.2 KB)를 받아 브라우저에서 찾음 | SQL 1번, 1행(454 B), 55행 읽음 |
| St:talk 멘토와 세션별 인원 세기 | 문서 58개(45.6 KB)를 받아 브라우저에서 셈 | SQL 1번, 8행(443 B), 344행 읽음 |
| 학생에게 보내는 공지 | 문서 1개(20.2 KB), 숨긴 공지 3건 포함 | 15행(13.3 KB), 숨긴 공지 0건 |

**왜 이렇게 나오는가.** 차이는 어디서 거르느냐에서 나온다. 보관에서 `grad42`는 사용자 문서 306개를 하나씩 따라가고, 예약이 없는 256명의 빈 쿼리에도 요금이 붙는다. MySQL은 한 테이블을 조인 한 번으로 읽는다. 찾기와 세기에서 `grad42`는 회차의 문서를 모두 받아 브라우저에서 거르고, MySQL은 서버에서 걸러 답만 보낸다. 공지는 읽기 권한이 문서 단위라 숨긴 것까지 내려가지만, MySQL에서는 뷰가 거른다.

표 3에서 MySQL이 덜 읽는 것은 아니다. 부분 문자열 검색은 인덱스를 쓸 수 없어 회차의 예약 50건을 모두 훑고(조인의 조회까지 55행), 인원 세기는 신청 58건을 세션마다 한 번씩 훑은 뒤 임시 테이블을 거친다(344행). 줄어든 것은 브라우저와 오가는 요청과 데이터이고, 그와 함께 문서 단위로 붙던 읽기 요금이다. 실제 규모에서는 한 회차의 예약이 한 페이지에 들어와 `grad42`도 학생을 늘 찾았다. Firebase SDK를 뺀 학생 웹은 첫 화면의 JavaScript도 1,155 KB에서 598 KB로 줄었다. 더 큰 규모에서의 측정과, 실행 계획을 보고 더한 인덱스는 부록 D에 있다.

## 5. 결론

<!-- 발견 1~4는 Claude가 후보 가운데 골랐다. 4의 근거: docs/testing/dynamic.md "테스트를 쓴 사람이 아닌 쪽의 검증"(검증한 쪽은 AI 에이전트다. 2026-12-03에 본문에 그대로 밝히도록 고쳤다). "더 잘할 수 있었던 점"의 첫 문장(접수 여부의 잠금 읽기)은 2026-12-03에 더했고 사용자가 확인하지 않았다. 더 잘할 수 있었던 점은 사용자의 답(2026-12-01)이다. "백업, 모니터링, 스키마 변경"이라는 예와 발견 2의 "규모를 확인하기 전에 측정을 설계한 것은 실수였다"는 Claude가 쓰고 사용자가 그대로 쓰기로 했다(2026-12-03). -->

이 프로젝트는 `grad42`의 데이터를 MySQL 8.4의 테이블 열한 개로 다시 설계하고, 함수 코드가 검사하던 규칙은 제약으로 바꾸고, 세 곳에서 정하던 등급은 계정 셋의 `GRANT`로 모았다. 그 대신 변경이 화면에 바로 반영되지 않게 되었고, 학생과 학생을 나누는 것은 서버 코드뿐이다.

**발견.** 첫째, 원래의 구조는 데이터보다 저장소의 요금과 한도가 정했다. 무료 읽기 한도 안에 머물려던 선택이 나중에 검색, 규칙 검사, 권한을 어렵게 만들었다. 둘째, 처음에는 예약을 회차당 1,000건으로 추정했지만 가장 많은 달에도 50건이었다. 그 규모에서는 원본의 관리자 화면도 학생을 늘 찾았으므로(4.2), 서버 검색은 사용자가 느낄 만한 것을 바꾸지 못했고 이득은 구조와 정합성에 있었다. 규모를 확인하기 전에 측정을 설계한 것은 실수였다. 셋째, 서버 검색이 인덱스를 쓰리라 생각했지만, 실행 계획을 보니 부분 문자열 검색은 인덱스를 쓰지 못했다. 넷째, 내가 쓴 테스트가 모두 통과한 뒤에 AI 에이전트에게 서버를 세 번 검증하게 했다. 코드를 읽게 하고 예상하지 못한 요청을 보내게 했으며, 구현이 어떻게 되어 있는지는 알려 주지 않았다. 결함이 더 나왔는데, 예를 들어 학과를 빼고 변경 요청을 보내면 저장된 학과가 지워졌고 내 테스트는 늘 모든 필드를 보냈기 때문에 이를 놓쳤다. 모두 Java 코드에 있었고, 데이터베이스에 선언한 규칙을 지나친 것은 없었다.

**더 잘할 수 있었던 점.** 이번 구현에서는 접수 여부를 `INSERT`와 같은 트랜잭션에서 잠금 읽기로 읽어 3.4의 빈틈을 먼저 막겠다. 서비스 전체로는 관계형 데이터베이스로 시작했을 것이다. 데이터가 처음부터 관계형이었으므로, Firestore 대신 관계형 데이터베이스를 쓸 수 있는 클라우드 서버를 택했다면 구조를 저장소에 맞출 일이 없었고 백업, 모니터링, 스키마 변경을 위한 도구도 쓸 수 있었다. Firebase는 빨리 시작하기에 알맞았지만, 이 서비스의 데이터를 둘 곳은 아니었다.

## 참고문헌

<!-- 본문에 처음 나오는 순서(2026-12-02). 1은 수업 강의자료다. 파일은 공개 저장소에 넣지 않는다(AGENTS.md 규칙 3). 2026년 2학기 강의다(사용자, 2026-12-03). 웹 문서의 접속일은 최종본에서 적는다. -->
1. 서울과학기술대학교 BigData and HPC Lab. 데이터베이스 강의자료(2026년 2학기), 13주차 "Chapter 9. BigData and Distributed Database".
2. Google. *Understand Cloud Firestore billing.* firebase.google.com/docs/firestore/pricing
3. Google. *Control access to specific fields.* firebase.google.com/docs/firestore/security/rules-fields
4. Google. *Best practices for Cloud Firestore*, "Updates to a single document". firebase.google.com/docs/firestore/best-practices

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

**표 A2.** 코드에서 스키마로 옮긴 규칙 전체와, 위반하면 나는 오류.

| 규칙 | 원본에서 검사하던 곳 | MySQL에서 지키는 것 | MySQL 오류 |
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

## 부록 D. 테스트 구성과 규모를 키운 측정

<!-- 2026-12-03 분량 때문에 본문 4.1의 표와 4.3을 옮겼다. -->
**표 D1.** 자동 테스트의 구성(2026-11-23 실행, 모두 통과).

| 종류 | 수 | 대표로 확인하는 것 |
|---|---|---|
| 스키마 제약 | 42 | 두 번째 유효 예약은 1062로 거부되고, 취소한 뒤의 새 예약은 들어간다 |
| 계정 권한 | 124 | 학생의 `DELETE`(1142), 학생의 `user_id` 수정(1143), 관리자의 모든 쓰기가 거부된다 |
| 업무 규칙(DB 없음) | 19 | 신청 기간의 경계 시각 바깥이나 정확히 경계인 요청이 거부된다 |
| 학생용 서버 HTTP | 35 | 다른 학생의 예약 ID로 고치면 `not-found`이고 그 행은 그대로다 |
| 동시 요청 | 4 | 한 학생이 동시에 보낸 신청 8개 가운데 하나만 성공한다 |
| 관리자용 서버 HTTP | 23 | 관리자가 접수를 닫으면 MySQL의 1142가 HTTP 403이 되고, 마스터는 성공한다 |
| API 계약과 설정 | 10 | 응답의 JSON 필드가 웹의 타입과 맞는다 |

같은 측정을 실제보다 크게 잡은 두 규모(회차의 예약 1,000건과 100,000건)에서도 했다. 예약이 한 페이지(50건)를 넘으면 `grad42`의 검색은 받은 페이지 안에서만 찾으므로, 가운데에 있는 학생을 찾으려면 1,000건에서 페이지 요청 10번, 100,000건에서 1,000번(문서 51,000개, 50.2 MB)이 들었다. MySQL은 두 규모 모두 SQL 한 번에 1행을 돌려주었다. MySQL 쪽에서는 실행 계획을 보고 감사 로그에 인덱스를 더했다. 500,000건에서 거부된 요청의 첫 페이지를 찾는 데 보조 인덱스 없이 500,054행을 읽던 것이, `(created_at, operation_id)` 인덱스로 303행, 여기에 `(outcome, created_at, operation_id)` 인덱스를 더해 102행이 되었고, 한 건도 없는 결과를 찾을 때는 500,002행이 1행이 되었다.
