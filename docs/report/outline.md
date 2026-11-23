# 보고서 개요

- 상태: 초안 (2026-11-19). 언어, 분량 계획, 자세히 쓸 서비스, 쓰는 도구(2026-11-23)는 확정이다. 섹션별 내용과 쪽 배분은 확인받지 않은 제안이었고, 2026-11-23에 "추천하는 대로 끝까지 진행"하라는 말을 듣고 그 제안대로 본문을 썼다(아래 "쓴 보고서"). 그때 정한 것은 잠정이다
- 보고서: [report.md](./report.md), [report.pdf](./report.pdf) (2026-11-23, 본문 6쪽과 부록 3쪽)
- 그림과 표: [figures.md](./figures.md), [tables.md](./tables.md) (2026-11-20, 영어). 그림은 2026-11-23에 이미지로 뽑아 확인했다: [figures/](./figures/)
- 관련: [보고서 요구사항](../requirements/report-requirements.md), [과제 요구사항](../requirements/course-requirements.md), [evaluation.md](../decisions/evaluation.md), [scope.md](../decisions/scope.md)

보고서를 쓰기 전에 무엇을 어디에 얼마나 쓸지 정한 문서다. 본문은 [report.md](./report.md)에 있다.

## 쓴 보고서 (2026-11-23)

사용자가 남은 결정을 맡겨서("알아서 추천하는 대로 끝까지 진행") 아래를 제안대로 정하고 본문을 썼다. 사용자가 하나씩 고른 것이 아니므로 **잠정**이다.

| 정한 것 | 내용 | 이유 |
|---|---|---|
| 본문의 그림 2 | 줄인 판 `er-gown-compact`. 3.2절 글 옆에 폭 57%로 띄운다(글자 약 6pt) | 컬럼을 다 적은 판은 한 쪽의 3분의 2다. 코드 1이 `gown_reservations`의 DDL을 싣는다. `er-gown`은 보고서에 쓰지 않는다 |
| 조판 | Markdown(`report.md`) → markdown-it → HTML → 헤드리스 Chrome으로 PDF. 수식은 KaTeX(`$…$`) | 이 컴퓨터에 pandoc과 TeX가 없다. Markdown 파일은 GitHub나 다른 Markdown 도구에서도 그대로 읽힌다 |
| 쪽 양식 | A4, 한 단, 본문 9.8pt, 표 8pt, 코드 7.3pt, 여백 15~16mm. `report.css` | 양식이 지정돼 있는지 모른다. 지정돼 있으면 `report.css`만 고친다. 10pt로 시작했다가 검토 뒤에 코드 3과 단서 문장들을 넣으면서 9.8pt로 줄였다 |
| 문제의 수 | 셋(P1~P3). 첫 화면 로딩(P4)은 문제로 세우지 않는다 | 검토에서 그 사슬은 grad42가 이미 스스로 끊은 것으로 드러났다([evaluation.md](../decisions/evaluation.md) "이 측정을 검증한 일"). 4.3절은 번들 크기만 적고 로딩 시간의 개선은 주장하지 않는다 |
| 코드 3과 4 | 코드 4는 `mysql` 클라이언트의 실제 출력 둘(1062, 1142)이다(2026-11-24). 코드 3은 SQL만이 아니라 Java를 싣는다: 저장소의 `INSERT`와, 1062를 받아 `already-exists`로 바꾸는 서비스 코드 | 검토가 "DB와 상호작용하는 실제 코드"(RPT-45)가 SQL뿐이라고 지적했다. 이 개요의 "코드는 SQL만 싣는다"를 뒤집은 것이다 |
| AI 사용 표기 | 참고 문헌 아래에 한 문장으로 적는다: AI 코딩 에이전트로 만들었고, 4.1절의 검증도 그 에이전트의 다른 인스턴스가 했다 | 저장소에 `AGENTS.md`가 있어서 링크를 따라오면 보인다. 4.1절만 AI를 언급하면 반쯤 밝힌 것이 된다. 문구는 사용자가 과목 규정에 맞게 고친다 |
| 본문의 표 | 넷. 매핑 표와 권한 표는 부록으로 보냈다 | 이 개요가 넘치면 먼저 보내기로 한 둘이다 |
| 초안의 위치 | 저장소의 `docs/report/`에 둔다. 커밋은 로컬에만 있고 push하지 않았다 | push하면 공개 저장소에 보고서가 올라간다. 제출 전에 공개할지는 사용자가 push할 때 정한다 |

표 번호는 [tables.md](./tables.md)와 다르다.

| tables.md | 보고서 |
|---|---|
| 표 1 (매핑) | Table A1 (부록) |
| 표 2 (규칙과 제약) | Table 1. 서버 코드에 남은 규칙은 Table B1 (부록) |
| 표 3 (권한) | Table B2 (부록) |
| 표 4 (테스트) | Table 2 |
| 표 5 (조회 구조) | Table 3 |
| 표 6 (인덱스) | Table 4 |

보고서의 표는 6쪽에 맞추느라 칸의 글을 줄였다. 수치는 tables.md와 같아야 하고, 한쪽을 고치면 다른 쪽도 고친다.

### 빌드

```sh
cd docs/report
npm install              # markdown-it, KaTeX. 처음 한 번
node build-report.mjs    # report.html과 report.pdf를 만든다. Chrome이 필요하다
pdfinfo report.pdf       # 쪽수. 본문은 6쪽에서 끝나야 한다
```

- 그림만 있는 문단은 그림이 되고 대체 글이 캡션이 된다. `**Table N.**`이나 `**Listing N.**`으로 시작하는 문단은 뒤따르는 표나 코드의 캡션이 된다. 다른 Markdown 도구에서도 그대로 읽히는 규칙이다.
- **본문은 6쪽에 여유 없이 맞춰져 있다.** 한 문장을 더하면 참고 문헌이 7쪽으로 넘어간다. 고친 뒤에는 다시 빌드해서 부록이 7쪽에서 시작하는지 본다.
- 부록 D의 화면 셋은 로컬의 `artifacts/browser-check/`에서 `figures/screen-*.png`로 복사한 것이다. 시드 데이터의 지어낸 이름만 나온다.

### 코드 4의 출처 (2026-11-24)

4.1절의 Listing 4는 실제로 실행한 출력이다. `db/init`으로 초기화한 `mysql:8.4`(8.4.13) 컨테이너를 따로 띄우고, 그 안의 `mysql` 클라이언트에 계정별로 문장을 하나씩 넘겼다(`mysql -u<계정> -p… gradgown -e "<문장>"`). 컨테이너는 끝나고 지웠다. 보고서에 실은 것은 첫째와 마지막이고, 보고서의 `INSERT`는 컬럼 목록을 `/* ... */`로 줄였다. `mysql>`은 읽기 쉽게 붙인 것이고 실제로는 `-e`로 넘겼다(그래서 오류에 "at line 1"이 붙는다).

```text
[gradgown_master] INSERT INTO gown_reservations (user_id, period_id, rent_slot_id, return_slot_id, name, student_id, department, phone, size, created_by) VALUES (1, '2027-02', 6, 14, 'Test', '99990001', 'Test', '010-0000-0001', 'm', 1);
ERROR 1062 (23000) at line 1: Duplicate entry '1-2027-02-1' for key 'gown_reservations.uq_gown_reservations_active'
[gradgown_master] INSERT INTO gown_reservations (...) VALUES (4, '2027-02', 1, 14, ...);   -- 슬롯 1은 2026-08 회차의 것
ERROR 1452 (23000) at line 1: Cannot add or update a child row: a foreign key constraint fails (`gradgown`.`gown_reservations`, CONSTRAINT `fk_gown_reservations_rent_slot` FOREIGN KEY (`rent_slot_id`, `period_id`) REFERENCES `gown_slots` (`id`, `period_id`))
[gradgown_student] DELETE FROM gown_reservations WHERE id = 2;
ERROR 1142 (42000) at line 1: DELETE command denied to user 'gradgown_student'@'127.0.0.1' for table 'gown_reservations'
[gradgown_student] UPDATE gown_reservations SET user_id = 2 WHERE id = 2;
ERROR 1143 (42000) at line 1: UPDATE command denied to user 'gradgown_student'@'127.0.0.1' for column 'user_id' in table 'gown_reservations'
[gradgown_student] SELECT COUNT(*) FROM announcements;
ERROR 1142 (42000) at line 1: SELECT command denied to user 'gradgown_student'@'127.0.0.1' for table 'announcements'
[gradgown_student] SELECT COUNT(*) AS visible FROM visible_announcements;   -- 2 (마스터로 세면 전체 3, 노출 2)
[gradgown_admin] UPDATE gown_periods SET is_open = FALSE WHERE id = '2027-02';
ERROR 1142 (42000) at line 1: UPDATE command denied to user 'gradgown_admin'@'127.0.0.1' for table 'gown_periods'
```

거부된 뒤에 `gown_reservations`의 다섯 행은 그대로였다. 같은 날 `./gradlew test`도 다시 돌렸고 257개가 모두 통과했다(admin-server 23, core 19, db 167, student-server 48).

### 제출 전에 사람이 해야 하는 것

| 할 일 | 비고 |
|---|---|
| 제목 아래의 `(author name, student ID)`를 채운다 | 공개 저장소라 실제 이름과 학번을 넣지 않았다. 넣은 PDF를 저장소에 올릴지는 따로 정한다 |
| 강의 공지 확인 | 제출 기한, 형식, 부록 허용 여부, 양식. 부록이 안 되면 `report.md`의 `<div class="page"></div>` 아래를 지운다 |
| AI 사용 표기 확인 | 참고 문헌 아래의 문장("built with an AI coding agent (Claude Code) under the author's direction")과 4.1절의 "AI agents". 과목의 AI 사용 규정에 맞게 고치거나 자세히 쓴다 |
| grad42와의 관계 밝히기 | 보고서는 grad42의 소스, 성능 기록, 두 웹을 쓴다. 저자가 grad42를 운영하거나 만든 사람인지, 두 웹을 누가 썼는지는 내가 알 수 없어서 적지 않았다. 2절 "Motivation"에 한 구절로 넣으면 된다(본문은 한 줄도 여유가 없으니 다른 곳에서 그만큼 줄인다) |
| St:talk의 운영 여부 | 보고서는 "2026-11-11 기준으로 배포되지 않았다"고 적는다. 그 뒤에 배포했으면 2절의 문장을 고친다 |
| 실제 건수 | 측정의 "실제 규모"는 여전히 추정이고, 보고서도 그렇게 적었다 |

### 검토 (2026-11-23)

본문을 쓴 뒤 쓰지 않은 쪽(AI 에이전트 둘, 보고서와 저장소만 받음)에게 맡겼다. 하나는 보고서의 문장을 이 저장소와 grad42 저장소의 원본 파일에 대조했고, 하나는 PDF를 슬라이드의 요구사항(RPT)에 대조했다.

| 검토 | 나온 것 | 한 일 |
|---|---|---|
| 사실 대조 (두 번) | 원본 서비스에 대한 서술 여덟(P4의 사슬, App Check의 범위, 브라우저의 직접 쓰기, 읽기 권한이 Rules에 있는 것, St:talk이 배포되지 않은 것, 서버 로그의 24시간, 학과 검색, Spring 브랜치의 평가)과 이 프로젝트에 대한 서술 일곱(257개가 모두 MySQL 테스트는 아님, 결함을 다 고친 것은 아님 등)이 틀리거나 지나쳤다. 수치, 오류 번호, 표, 목록은 맞았다 | 모두 고쳤다. 원본에 대한 정정은 [evaluation.md](../decisions/evaluation.md)에도 적었다. 고친 본문을 같은 쪽에 다시 대조하게 했고, 남은 열하나("each constraint"가 지나침, 생성 컬럼이 `NULL`일 수 있음, 브라우저 확인의 범위 등)도 고쳤다. 그 뒤로는 다시 대조하지 않았다 |
| 요구사항 대조 | 안 된 항목은 없고 아홉이 일부였다: 실제 애플리케이션 코드가 없음(RPT-45, 44), 날 것의 실행 결과가 없음(RPT-50), 그림 2가 본문에서 인용되지 않고 스키마 전체가 9쪽 어디에도 없음(RPT-42, 43), 평가 요약에 결과가 없음(RPT-24), 문헌이 얇음(RPT-22), 저자 표기가 비어 있음(RPT-1) | 코드 3을 Java로 바꾸고, 접속 주소를 3.1절에 넣고, 부록에 모든 컬럼의 표(Table A2)를 더하고, 그림 2와 화면을 본문에서 인용하고, 서론의 평가 문단에 결과를 넣었다. 문장 스무 곳쯤의 영어를 고쳤다 |

고치지 못했거나 일부러 두지 않은 것:

- (2026-11-24에 채웠다) **실제 실행 출력**(RPT-50). 처음에는 Docker가 꺼져 있어서 넣지 못했다. 아래 "코드 4의 출처"를 본다.
- **그림의 글자 크기.** 그림 1과 2의 글자가 인쇄하면 6pt쯤이다(본문 9.8pt, 표 8pt). 그림을 키우면 6쪽에 들어가지 않는다. Mermaid는 글자만 키울 수 없다([figures.md](./figures.md)).
- **이런 이전을 다룬 연구 논문의 인용**(RPT-22). 찾아서 확인하지 않은 문헌을 넣지 않았다. 본문은 "이 규모의 Firestore→MySQL 이전을 다룬 연구는 찾지 못했다"고 적는다. 실제로 체계적으로 검색한 것은 아니므로, 논문 하나를 찾아 인용하면 이 문장을 바꿀 수 있다.
- **부록 화면의 글자.** 한국어 화면이고 인쇄하면 4pt쯤이다. 무엇을 보이는 화면인지는 캡션이 말한다.

## 확정한 것 (2026-11-19, 도구는 2026-11-23)

| 항목 | 결정 |
|---|---|
| 언어 | 영어. 슬라이드의 예시 보고서 세 개가 모두 영어다. 이 개요는 한국어로 둔다 |
| 분량 | 본문 6쪽과 부록. 부록이 허용되지 않아도 부록만 떼면 되도록, 본문이 혼자서 읽히게 쓴다 |
| 자세히 쓸 서비스 | 학위복 대여. St:talk은 다른 점만 덧붙인다 |
| 쓰는 도구 | Markdown 파일로 쓰고, LaTeX와 확장 Markdown 라이브러리를 쓴다(2026-11-23). 어느 라이브러리인지, LaTeX를 수식에만 쓰는지 PDF 조판까지 맡기는지는 아직 듣지 못했다 |

제출 기한, 제출 형식(코드를 함께 내는지), 부록이 실제로 허용되는지는 여전히 강의 공지를 확인해야 한다.

## 보고서가 하려는 말

한 문장으로 줄이면 이렇다.

> 운영 중인 Firebase 서비스를 MySQL로 옮기면서, **코드가 검사하던 규칙을 스키마의 제약으로, 등급별 접근 제어를 DB 계정의 권한으로, 브라우저가 하던 검색과 집계를 SQL로** 옮겼고, 각각이 실제로 동작하는 것을 테스트와 측정으로 보였다.

하지 않는 말도 정해 둔다. [evaluation.md](../decisions/evaluation.md)의 검증에서 틀렸던 주장들이다.

- "MySQL이 Firestore보다 빠르다"고 하지 않는다. 시간은 비교하지 않았다.
- "원본이 틀린 값을 보인다"고 하지 않는다. 원본은 상한을 화면에 밝히고, 넘으면 오류를 낸다.
- "MySQL이 덜 읽는다"고 하지 않는다. 줄어든 것은 내려오는 양과 왕복 횟수다.
- 이전의 효과가 아닌 것(grad42가 스스로 한 개선)을 이전의 효과로 세지 않는다. 첫 화면 로딩 시간이 그렇다(2026-11-23). grad42가 10.85초를 5.66초로 줄여 두었다.
- "운영 중인 서비스를 옮겼다"고 하지 않는다. 운영 데이터를 옮기지 않았고 운영에 쓰지 않는다. "다시 만들었다(rebuilt)"고 쓴다. St:talk의 지금 코드는 운영에 나가지 않았다는 것도 적는다.

### Contribution (RPT-25)

슬라이드는 분석, 설계와 구현, 평가의 세 가지 이상을 요구한다.

1. **분석.** 운영 중인 서비스가 Firestore에 닿는 지점을 모두 찾고, 코드(Cloud Functions, 브라우저)가 지키던 규칙을 하나씩 뽑아 "스키마가 지킬 수 있는 것"과 "서버 코드에 남아야 하는 것"으로 나눴다.
2. **설계와 구현.** 테이블 11개의 스키마. 유효 예약 하나, 슬롯과 회차의 일치, 차시 선택 규칙을 생성 컬럼의 UNIQUE, 복합 FK, `CHECK`로 표현했다. 학생·관리자·마스터의 세 DB 계정과 뷰로 등급 간 경계를 DB가 지키게 했고, 관리자용 서버는 로그인한 사람의 등급으로 DB 계정을 고른다. 원본의 두 웹을 가져와 데이터 계층만 바꿔 끝까지 동작하게 했다.
3. **평가.** 제약과 권한이 거부해야 할 것을 거부하는지를 실제 MySQL에서 테스트 257개로 확인했다. 같은 합성 데이터를 MySQL과 Firestore 에뮬레이터에 넣고 원본의 쿼리와 이 프로젝트의 SQL이 읽는 양을 비교했고, 측정이 알려 준 대로 인덱스를 더했다.
4. **한계의 정리.** 이전으로 잃은 것(실시간 구독, 사용자 단위의 읽기 규칙)과 측정이 말해 주지 않는 것을 적었다. 측정의 해석을 독립적으로 검증해 틀린 주장 셋을 고친 경위도 함께 적는다.

## 섹션별 계획

쪽 배분은 한 단 11pt 기준의 어림이다. 양식이 정해져 있으면 다시 잡는다.

| 섹션 | 쪽 | 요구사항 |
|---|---|---|
| Abstract | 0.2 | RPT-10 |
| 1. Introduction | 0.8 | RPT-20~26 |
| 2. Background and Motivation | 0.8 | RPT-30, 31 |
| 3. Design and Implementation | 2.4 | RPT-3, 40~47 |
| 4. Evaluation | 1.4 | RPT-50~54 |
| 5. Conclusion and Lessons Learned | 0.4 | RPT-60, 70 |
| References | 본문에 포함 | RPT-22 |
| 합계 | 6.0 | |
| Appendix | 분량 밖 | |

### Abstract (0.2쪽)

5~6문장. ① 대상: 졸업 준비 위원회의 학위복 대여와 멘토링 신청 서비스, Firebase로 운영 중. ② 문제: 규칙과 권한이 애플리케이션 코드에 있고, 검색과 집계를 브라우저가 한다. ③ 한 일: MySQL 스키마로 옮기고 규칙을 제약으로, 권한을 DB 계정으로. ④ 구현: Spring 서버 둘과 기존 웹 둘. ⑤ 평가: 테스트 257개, 에뮬레이터와의 조회 구조 비교. ⑥ 결과 한 줄: 한 사람을 찾는 데 원본은 10번 요청에 510문서, 이 프로젝트는 SQL 한 번에 한 행.

### 1. Introduction (0.8쪽)

슬라이드의 여섯 단계 순서대로 쓴다.

| 단계 | 내용 | 재료 |
|---|---|---|
| 왜 중요한가 (RPT-20) | 작은 서비스는 서버 없이 BaaS로 시작한다. 데이터가 쌓이고 규칙이 늘면 문서 저장소가 주지 않는 것(조인, 제약, 집계)을 애플리케이션 코드가 대신하게 된다 | **아직 없다.** 일반적인 맥락을 한 문단으로 정리해야 한다 |
| 문제 (RPT-21) | 아래 "문제와 해결" 표의 P1~P4 | [evaluation.md](../decisions/evaluation.md), [data-model.md](../decisions/data-model.md) |
| 기존 방식 (RPT-22) | 현재의 Firebase 구조. 직접 다룬 연구가 없으면 그렇게 밝히고 비슷한 자료를 든다(예시 3의 방식) | **참고 문헌이 없다** |
| 제안 (RPT-23) | 규칙은 제약으로, 등급은 DB 계정으로, 검색은 SQL로 | 결정 문서들 |
| 평가 요약 (RPT-24) | 테스트 257개. 조회 구조 비교의 대표 수치 하나 | [evaluation.md](../decisions/evaluation.md) |
| Contribution (RPT-25) | 위의 넷 | 이 문서 |
| 구성 안내 (RPT-26) | 한 문단 | — |

### 2. Background and Motivation (0.8쪽)

- **대상 시스템 (RPT-30).** 두 서비스가 무엇인지 두세 문장씩. 공통 뼈대 "회차 → 선택 단위 → 신청". 화면 한 장(학생 웹의 내 신청).
- **현재 구조.** Firestore의 문서 구조(사용자 아래의 하위 컬렉션, 설정 문서 하나, 공지 전체가 든 문서 하나), 읽기는 브라우저가 직접, 쓰기는 Cloud Functions의 명령 셋, 접근 제어는 Security Rules와 함수 코드.
- **동기 (RPT-31).** 내년에도 운영할 서비스이고 이전을 계획하고 있다. 과제는 그 가운데 DB에 해당하는 부분을 다룬다.
- **문제 넷.** 아래 표의 P1~P4를 여기서 정의하고, 3절과 4절이 같은 번호로 받는다.

재료: [topic.md](../decisions/topic.md), [scope.md](../decisions/scope.md), [web-api.md](../contracts/web-api.md)의 "Firebase에 닿는 지점", [data-model.md](../decisions/data-model.md)의 매핑 표. 현재 구조를 한곳에 정리한 글은 없어서 이 절을 쓰면서 만든다.

### 3. Design and Implementation (2.4쪽)

| 절 | 쪽 | 내용 | 그림·표·코드 |
|---|---|---|---|
| 3.1 Overview (RPT-40) | 0.4 | 목표와 설계 방향 세 가지. 구성 요소: 웹 둘, 서버 둘, DB 계정 셋, MySQL 하나 | 그림 1: 전체 구조 |
| 3.2 Data model (RPT-42, 43) | 0.6 | Firestore 구조가 테이블 11개로 바뀐 방식. 일부러 정규화하지 않은 것(JSON 컬럼)과 없앤 중복(신청의 이메일) | 그림 2: ER 다이어그램(본문에는 학위복 쪽 다섯 테이블, 전체는 부록). 표 1: Firestore → 테이블 매핑 |
| 3.3 Rules as constraints (RPT-41, 45) | 0.5 | 코드가 검사하던 규칙이 어떤 제약이 됐는지. 생성 컬럼과 UNIQUE로 "유효 예약 하나". 복합 FK로 "슬롯은 그 회차의 것". 서버 코드에 남은 규칙과 그 이유 | 표 2: 규칙 → 제약 → 위반 시 오류 번호. 코드 1: `gown_reservations`의 DDL 발췌 |
| 3.4 Access control (RPT-41, 44) | 0.4 | 등급 간 경계는 DB 권한, 사용자 간 경계는 서버 코드. 학생 계정의 컬럼 단위 `UPDATE`와 공지 뷰. 관리자용 서버가 등급으로 연결 풀을 고르고, 관리자의 쓰기를 MySQL이 거부하는 흐름 | 표 3: 계정별 권한(줄인 것). 코드 2: `GRANT` 발췌 |
| 3.5 A reservation, end to end (RPT-45) | 0.4 | 신청 한 건이 지나는 길: 감사 로그 `INSERT`(PK가 중복 요청을 막음) → 예약 `INSERT`(1062면 `already-exists`) → 같은 트랜잭션에서 로그 갱신. 변경은 `version`을 `WHERE`에 넣은 `UPDATE` | 코드 3: 저장소의 `INSERT`와 `UPDATE` |
| 3.6 Reproducing it (RPT-46) | 0.1 | 저장소 주소, `docker compose up`, `./gradlew test`. 자세한 것은 부록 | — |

St:talk은 3.3에서 두 줄로 덧붙인다: 두 차시의 선택 규칙이 `CHECK` 둘이 되고, "선택 안함"을 `NULL`로 두어 복합 FK가 실제 선택에만 적용된다.

단점과 견고성(RPT-47)은 4.4와 5절에서 다룬다. 3절이 길어지지 않게 한다.

### 4. Evaluation (1.4쪽)

| 절 | 쪽 | 내용 | 표 |
|---|---|---|---|
| 4.1 Do the constraints and grants hold? (RPT-50) | 0.4 | 실제 MySQL에서 돌린 테스트. 규칙마다 거부되는 경우와 허용되는 경우. 동시 요청 8개 가운데 하나만 성공. 테스트를 쓰지 않은 쪽의 검증에서 나온 결함이 모두 서버 코드의 입력 경계에 있었고 스키마가 지키는 규칙에는 없었다는 점 | 표 4: 층별 테스트 수와 대표 결과 |
| 4.2 Where is the filtering done? (RPT-51~53) | 0.6 | 방법(같은 데이터, 에뮬레이터, 구조만 비교). 한 사람 찾기, 집계, 감사 로그. 왜 그렇게 나왔는지. 인덱스 둘을 더한 경위와 커서 조건을 고친 일 | 표 5: 조회 구조 비교(요약 표에서 일곱 줄. 본문에서 더 줄인다). 표 6: 인덱스별 읽은 행 수 |
| 4.3 Front end | 0.15 | 번들 크기. 첫 화면이 기다리던 사슬이 없어진 것 | 본문 한 문단, 표는 부록 |
| 4.4 Limitations (RPT-47, 54) | 0.25 | 실시간 구독이 없어짐(30초마다 다시 읽음). 사용자 간 경계는 서버 코드의 책임. 인증과 배포를 생략. 측정의 한계(에뮬레이터, 추정한 규모, 고른 시나리오) | — |

### 5. Conclusion and Lessons Learned (0.4쪽)

- 결론 세 문장: 무엇을 옮겼고, 무엇이 확인됐고, 무엇을 잃었나.
- 얻은 것 (RPT-70). 아래에서 서넛을 고른다.
  - 스키마가 지키는 규칙에서는 결함이 나오지 않았고, 결함은 서버가 입력을 받는 경계에서 나왔다.
  - 초기화 스크립트의 시간대 문제를 "같은 시작 시각의 슬롯 둘" 테스트가 잡았다. 통과해야 할 것이 아니라 거부돼야 할 것이 통과해서 드러났다.
  - 실시간 구독을 없애자 "언제 다시 읽을지"가 웹의 일이 됐고, 그 판단이 빠진 곳마다 화면이 낡은 값을 보였다.
  - 측정을 직접 설계한 쪽의 해석은 유리한 쪽으로 기울었다. 독립된 검증이 틀린 주장 셋을 찾았다.
  - MySQL 권한은 행 단위가 아니라서, Firestore Rules가 해 주던 "본인 것만 읽는다"는 서버 코드로 넘어왔다.
- 더 잘할 수 있었던 것: **아직 정리하지 않았다.** 후보는 검색 조건(`LIKE '%…%'`)이 인덱스를 못 쓰는 것, 신청 현황 화면이 명단 전체를 받는 것, 접수를 닫는 순간의 경쟁.

### Appendix

| 부록 | 내용 | 있는 곳 |
|---|---|---|
| A | 전체 ER 다이어그램과 테이블 11개의 스키마 | 그림 A1은 `figures/er-full.png`, 원본은 [figures.md](./figures.md). DDL은 `db/init/01-schema.sql` |
| B | 계정별 권한 표 전체와 `GRANT` | [db-privileges.md](../decisions/db-privileges.md), `db/init/03-accounts.sql` |
| C | 측정 결과 전체와 실행 계획 | `eval/results/` |
| D | 화면: 학생 웹의 신청 흐름, 관리자 앱의 검색과 집계 | 로컬의 `artifacts/browser-check/` |
| E | 실행과 재현 방법 | 루트 `README.md`, `eval/README.md` |

## 문제와 해결의 대응

예시 보고서 3이 한 방식이다. 2절에서 문제를 정의하고, 3절이 해결을, 4절이 증거를 같은 번호로 받는다.

| | 문제 (2절) | 해결 (3절) | 증거 (4절) |
|---|---|---|---|
| P1 | 검색과 집계를 브라우저가 한다. 받은 페이지 밖은 찾을 수 없고, 상한을 넘으면 볼 수 없다 | `WHERE`, 키 기반 페이지 나누기, `GROUP BY` | 표 5, 표 6 |
| P2 | 규칙이 함수 코드에만 있다. 코드가 틀리면 어긋난 데이터가 들어간다 | UNIQUE, 복합 FK, `CHECK`, PK | 스키마 테스트 42개, 동시성 테스트 |
| P3 | 숨긴 공지가 누구에게나 내려간다. 등급별 권한이 함수 코드의 표에 있다 | DB 계정 셋, 뷰, 컬럼 단위 권한 | 권한 테스트 124개, 관리자의 쓰기를 MySQL이 거부한 로그 |
| P4 | 첫 화면이 reCAPTCHA, App Check, Firestore 응답을 차례로 기다린다 | REST와 같은 출처의 요청 | 번들 크기, 첫 화면 요청 |

P4는 2026-11-23에 뺐다. 표의 P4 줄은 처음 계획이다. 원본이 그 사슬을 이미 스스로 끊었기 때문에 이전이 푼 문제가 아니다([evaluation.md](../decisions/evaluation.md)). 보고서의 문제는 P1~P3 셋이고, P3는 "쓰기 권한의 표가 함수 코드에 있고, 문서 일부만 읽게 할 수 없다"로 좁혔다(읽기 권한은 원본도 Security Rules가 등급으로 나눈다). 다시 대조받고 "코드에만"이라는 말도 뺐다.

## 그림, 표, 코드

본문에는 그림 둘, 표 여섯, 코드 셋을 싣는 것으로 잡는다. 넘치면 표 1과 표 3을 부록으로 보낸다.

| 번호 | 내용 | 상태 |
|---|---|---|
| 그림 1 | 전체 구조: 학생 웹 → 학생용 서버 → 학생 계정, 관리자 앱 → 관리자용 서버 → 조회·마스터 계정, 모두 MySQL 하나로 | `figures/architecture.png`. 뽑아서 확인했다(2026-11-23). 6.5인치 폭이면 글자가 6.6pt, 높이가 2.5인치다 (RPT-40) |
| 그림 2 | ER 다이어그램. 본문에는 학위복 쪽 다섯 테이블, 부록(그림 A1)에 전체 | 뽑아서 확인했다(2026-11-23). 겹치는 글자는 없지만 **본문에 넣기에는 크다**: 컬럼을 다 적은 `er-gown`은 6pt 글자로 5.1×6.3인치, 키와 제약이 걸린 컬럼만 남긴 `er-gown-compact`는 3.9×4.7인치다. 어느 쪽을 실을지 정하지 않았다. 부록의 그림 A1(`er-full`)은 6.5인치 폭에서 6pt, 높이 5.4인치다 (RPT-42) |
| 표 1 | Firestore → 테이블 매핑 | [tables.md](./tables.md)에 있다 |
| 표 2 | 규칙 → 제약 → 오류 번호. 서버 코드에 남은 규칙과 그 이유 | [tables.md](./tables.md)에 있다 |
| 표 3 | 계정별 권한 | [tables.md](./tables.md)에 있다 |
| 표 4 | 층별 테스트 수와 대표 결과 | [tables.md](./tables.md)에 있다 |
| 표 5 | 조회 구조 비교 | [tables.md](./tables.md)에 있다 |
| 표 6 | 인덱스별 읽은 행 수 | [tables.md](./tables.md)에 있다 |
| 코드 1 | `gown_reservations` DDL 발췌 (생성 컬럼, UNIQUE, 복합 FK) | `db/init/01-schema.sql` |
| 코드 2 | 학생 계정의 `GRANT` 발췌와 뷰 | `db/init/02-views.sql`, `03-accounts.sql` |
| 코드 3 | 예약 `INSERT`와 `version`을 넣은 `UPDATE` | `student-server`의 `ReservationRepository` |

표 여섯은 6쪽에 그대로 넣기에는 길다. 본문을 쓰면서 줄을 고르고, 남는 줄은 부록으로 보낸다. 표의 수치는 2026-11-19의 것이라, 테스트 수나 측정이 바뀌면 표도 고쳐야 한다.

코드는 SQL만 싣는다. Java는 "1062를 받아 `already-exists`로 바꾼다"처럼 글로 설명한다.

## 아직 없는 재료

2026-11-23에 본문을 쓰면서 채운 것과 남은 것이다.

| 할 일 | 해결되는 항목 | 상태 |
|---|---|---|
| 본문의 그림 2를 어느 판으로 할지 고르기 | RPT-42 | 줄인 판으로 썼다(잠정) |
| 참고 문헌 찾기 | RPT-22 | 여덟을 실었다. Firebase 문서 다섯과 MySQL 8.4 매뉴얼의 일곱 절은 2026-11-23에 페이지를 열어 인용한 문장이 실제로 있는지 확인했다. 책 둘(Kleppmann, Sadalage·Fowler)은 서지 사항만 확인했고 **본문을 펴서 대조하지는 않았다** |
| 주제의 일반적인 중요성 한 문단 | RPT-20 | 1절 첫 문단 |
| 현재 Firebase 구조를 2절 분량으로 정리 | RPT-30 | 2절 "How it runs today" |
| "더 잘할 수 있었던 점" 정리 | RPT-70 | 5절 끝 문단 |
| 실제 건수 확인 | 4.2 | **남았다.** 측정의 "실제 규모"가 추정이고 보고서도 그렇게 적었다 |
| 강의 공지 확인 | RPT-1 | **남았다.** 제출 기한, 형식, 부록 허용 여부, 양식 |

참고 문헌을 확인하면서 고친 문장이 있다. 처음 쓴 문장이 문헌보다 셌던 곳이다.

| 처음 쓴 것 | 문헌이 실제로 말하는 것 |
|---|---|
| Firestore는 쿼리가 돌려준 문서 수로 과금한다 | "쿼리를 만족시키려고 읽은 문서와 인덱스 항목"으로 과금한다. 보고서는 "읽은 문서"라고 적는다 |
| 규칙이 문서 일부를 가릴 수 없다는 것을 "Securely query data"로 인용 | 그 문장은 다른 페이지("Control access to specific fields")에 있다. 그 페이지를 따로 인용한다 |
| MySQL 8.4는 FK가 유일 키만 참조하게 한다(FK 절 인용) | FK 절에서 확인하지 못했다. 인용 없이 "MySQL 8.4가 거부했다"고 관찰로 적는다([data-model.md](../decisions/data-model.md)의 오류 6125) |
| `NULL`이 낀 FK는 검사하지 않는다(FK 절 인용) | 그 문장은 `CREATE TABLE` 절에 있다 |
| MySQL에 행 단위 권한이 없다(`GRANT` 절 인용) | 절이 드는 단계가 전역·DB·테이블·컬럼에서 끝난다는 것만 인용하고, "행은 없다"는 추론으로 적는다 |
| MySQL은 행 비교를 인덱스 범위로 바꾸지 못한다(매뉴얼 인용) | 매뉴얼은 "풀어 쓰면 인덱스를 더 온전히 쓸 수 있다"고만 한다. 바꾸지 못한 것은 이 프로젝트의 측정이고, 매뉴얼은 풀어 쓰라는 권고로만 인용한다 |
| Firestore는 전문 검색을 지원하지 않는다 | 그 페이지는 없어졌고 지금은 Enterprise 판의 텍스트 검색을 설명한다. 이 주장은 보고서에 쓰지 않았다 |

## 쓰는 순서

2026-11-23에 3절과 4절, 2절, 1절과 Abstract, 5절과 부록의 순서로 쓰고 6쪽에 맞춰 줄였다. 처음 쓴 본문은 7.4쪽이었다. 줄인 것은 권한 표와 매핑 표(부록으로), 코드 1의 `CHECK`와 제약 이름, 코드 2의 뷰 컬럼 목록, MySQL 매뉴얼 인용 일곱을 한 항목으로 묶은 것, 그리고 문장들이다.

## 미정

- 위 "쓴 보고서"의 잠정 항목 다섯. 사용자가 고치라고 하면 고친다.
- 쪽 양식이 지정돼 있는지. 지정돼 있으면 그림의 글자 크기와 6쪽 맞춤을 다시 본다.
- 보고서를 공개 저장소에 올릴지(push), 올린다면 제출 전인지 후인지.
