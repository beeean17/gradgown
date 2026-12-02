# Rebuilding grad42 on MySQL: Moving Application Rules, Role Boundaries, and Queries into the Database

Database term project report · (author name, student ID)

> **Abstract.** `grad42` is a live web service that I built and operate for our university's graduation committee to handle graduation gown reservations and alumni mentoring (St:talk) registrations. Because it runs on Firebase, Firestore mainly stores documents while Cloud Functions enforce business rules, a policy table in code controls role-based writes, and the admin app filters and counts records in the browser. In this project, I rebuilt both workflows on MySQL 8.4 to move those three responsibilities into the database. Business rules become table constraints, user roles map to three MySQL accounts with table, column, and view privileges, and browser-side filtering and counting become SQL queries. Two Spring Boot servers with hand-written SQL connect `grad42`'s original React front ends to the new schema. All 257 automated tests pass (237 on a real MySQL 8.4 server), confirming that constraints and privileges hold under concurrent requests, and synthetic-data benchmarks show the structural shift: finding one student among 1,000 reservations takes 10 paginated requests (510 documents) with the original Firestore queries, versus one SQL query that scans 1,004 rows and returns one.

## 1. Introduction

**Why it matters.** Small campus services often start on a backend-as-a-service (BaaS) platform because there is no server to run, sign-in is built in, and browsers can query a hosted document store directly. Cloud Firestore follows this model. It stores documents in collections [1], bills queries per document read [2], and evaluates security rules by accepting or rejecting a query as a whole rather than filtering unauthorized rows [3]. As features accumulate, however, a service acquires multi-record rules, staff roles with distinct rights, and operator searches across all data. Document stores leave cross-document integrity and joins largely to application code [4, 5], and since rules are not filters, data must be split by reader [3]. Rules and role checks thus pile up in Cloud Functions, and search and counting in admin web code. A relational database lets much of this be declared and checked in the storage layer.

**Problem.** Operating `grad42` on Firebase exposed three concrete limits. (P1) The admin console searches and counts downloaded pages in the browser, so it cannot find records outside the loaded page or count past a hard-coded cap. (P2) Rules such as "one active reservation per student per round" exist only in Cloud Functions code. (P3) Role write permissions live in a JavaScript lookup table, and hidden announcements are still sent to every browser.

**Existing approach.** The baseline is the live Firebase version of `grad42` (Section 2). For next year's cycle, I had separately started a production migration branch on Spring Boot and PostgreSQL, where reservations existed only as initial schema and entity drafts. Finding no published case study of a Firestore-to-MySQL migration at this scale, I compare the rebuild directly against `grad42`'s Firebase code and cite vendor manuals and textbooks for database behavior.

**Proposal.** I kept `grad42`'s two React front ends and replaced the Firebase back end with MySQL 8.4 and two Spring Boot servers. Every invariant that SQL DDL can express becomes a constraint, the three roles (`student`, `admin`, `master`) map to three MySQL accounts restricted by `GRANT` statements and a view, and searching, paging, and counting run in SQL.

**Evaluation.** All 257 automated tests pass, including 166 schema and privilege tests on MySQL 8.4 checking both allowed actions and expected rejections. Running the original Firestore queries (in an emulator) and the new SQL on identical synthetic data showed that finding one student among 1,000 reservations dropped from 10 requests to one SQL statement.

**Contributions.**

1. *Analysis.* I audited every Firebase touchpoint in both front ends and classified `grad42`'s code-enforced rules into constraints SQL DDL can hold versus time- or cross-row checks that must stay in server code.
2. *Design and implementation.* I built an 11-table MySQL schema using `UNIQUE` keys on virtual generated columns, composite foreign keys, and `CHECK` constraints, paired with three role-scoped DB accounts, a view, and two Spring Boot servers wired to the original front ends.
3. *Evaluation.* I verified constraints and privileges across normal, concurrent, and malformed requests, and measured query structure at estimated scale and 100× scale, using `EXPLAIN ANALYZE` to add two secondary indexes.
4. *Limitations and reflection.* I documented what leaving Firebase cost (real-time listeners and per-user read rules) and four places where my initial reading of the benchmark numbers overstated MySQL's advantage.

Section 2 describes `grad42` and problems P1–P3. Section 3 presents the schema, account privileges, and server design. Section 4 reports the test and benchmark results and limitations, and Section 5 summarizes lessons learned.

## 2. Background and Motivation

**The service.** `grad42` is a live web service that I developed and operated solo for our university's graduation committee. It runs two workflows for graduating students. In *gown rental*, a student picks a pickup slot, a return slot, and a gown size for the current round. In *St:talk*, an alumni mentoring event, a student picks one of seven mentors for each of two sessions. Both share one structure: a *round* (or event), selectable *options* (time slots or mentors), and student *applications*, accessed by three roles (`student`, read-only `admin`, and `master`). Gown rental runs in production, while the St:talk v2 code imported here was on `grad42`'s `main` branch awaiting release as of its 11 November 2026 checklist.

**How it runs on Firebase.** All state sits in Firestore. Each user document `users/{uid}` has subcollections `gown_reservations` and `mentoring_registrations`. Each workflow keeps one settings document for its current round, storing slots as a nested map and mentors as an array. Announcements share one document, and each command writes `adminAuditLogs/{operationId}`. The student web subscribes via `onSnapshot`, while the admin app runs one-off reads. Aside from a student's own profile, browsers never write directly: three callable Cloud Functions validate commands and write in transactions. Security Rules govern reads (students read only their own subcollections; settings and announcements are public), while a table in function code governs staff writes. App Check with reCAPTCHA Enterprise protects those functions [6].

**Motivation.** Because I will run `grad42` again next year and plan to move its back end to a relational database, I used this term project to build and test the database core of that move locally. As a coursework prototype, it uses synthetic seed data and omits non-database production features (Google OAuth, encryption, email, and rate limiting).

**Three problems.** Sections 3 and 4 refer back to these issues by label:

- **P1 Browser-side filtering.** The admin reservation list reads 51 newest documents per page and filters name, student ID, department, and phone within that page only. The St:talk list downloads all registrations and throws an error above 1,000. The audit screen searches only the latest 200 entries.
- **P2 Rules enforced only in code.** One active reservation per student, slot-to-round membership, and distinct mentors are checked only in Cloud Functions. Nothing in Firestore blocks bad data if function code has a bug.
- **P3 Write roles in code and whole-document reads.** Because a Firestore read rule covers an entire document [7], keeping all announcements in one public document sends hidden drafts to every browser, which filters them in UI code.

## 3. Design and Implementation

### 3.1 Overview

My main goal was to make MySQL itself enforce data integrity and role boundaries rather than relying on server checks alone. Three rules guided the build: put every expressible business rule into SQL DDL, enforce role boundaries with MySQL accounts, and write all DDL and SQL by hand without an ORM. Figure 1 shows the architecture. The student web is `grad42`'s React app with its Firebase layer swapped for REST calls, and the admin app is the original console trimmed to in-scope screens. Two Spring Boot servers (Java 21, Spring `JdbcClient`) connect over JDBC to one MySQL 8.4 container (`jdbc:mysql://127.0.0.1:3306/gradgown`) under separate accounts, with a seed-account picker replacing Google sign-in.

![Figure 1. System architecture. Database accounts enforce the role boundary: the student server connects only as gradgown_student, while the admin server routes each request to gradgown_admin or gradgown_master based on the session role.](figures/architecture.png)

### 3.2 Data model

![Figure 2. Core gown-rental tables showing keys and constraint columns. Solid lines represent foreign keys; the dashed line is an unkeyed ID reference so audit rows survive target deletion. Figure A1 shows all 11 tables.](figures/er-gown-compact.png)

I mapped the Firestore documents into 11 tables (Figure 2, Tables A1 and A2). Instead of overwriting one settings document per cycle, `gown_periods` stores one row per round so past settings remain intact, and its nested slot map becomes rows in `gown_slots`. Whereas Firestore reservations copied formatted pickup and return time strings, `gown_reservations` references `gown_slots` by foreign key and joins them on read. St:talk uses the same shape (`mentoring_events`, `mentoring_sessions`, `mentoring_options`, `mentoring_registrations`). `users` and `audit_logs` are shared, and each announcement and FAQ is its own row.

Two departures from full normalization are deliberate. FAQ `tags` and event `notes` remain `JSON` columns unpacked via `JSON_TABLE`, since they are displayed as-is and never searched. Also, `gown_reservations` stores `period_id` even though `rent_slot_id` implies it, because the active-reservation unique key needs `period_id` on the same table; composite foreign keys prevent mismatches. Conversely, I dropped the duplicated applicant email on St:talk registrations and join `users` instead.

### 3.3 Rules as constraints (P2)

Table 1 lists the rules moved into DDL. The central rule allows at most one `reserved` row per student and round without letting `cancelled` rows block re-application. Listing 1 shows how: a virtual generated column [8, §15.1.20.8] (`reserved_marker`) evaluates to `1` when `status = 'reserved'` and `NULL` otherwise inside a composite `UNIQUE` key. Because InnoDB `UNIQUE` indexes allow multiple `NULL`s [8, §15.1.15], canceled rows never collide while a second active row fails with error 1062.

**Table 1.** Business rules enforced by the MySQL schema and violation error codes (1062 duplicate key, 1452 missing parent row, 3819 check violation). All except the last were previously function checks; the original had only one settings document per workflow.

| Rule | Enforced by | Error |
|---|---|---|
| One active reservation/registration per student and round | `UNIQUE (user_id, period_id, reserved_marker)` on a generated column | 1062 |
| Reservation slots belong to the reservation's own round | Composite FKs from `rent_slot_id` and `return_slot_id` with `period_id` | 1452 |
| Chosen mentors belong to the registration's event | Composite FKs pairing `event_id` with each option column | 1452 |
| Two distinct mentors, and not both "no choice" | Two `CHECK` constraints on `mentoring_registrations` | 3819 |
| Proxy pickup includes both proxy name and phone | `CHECK` across `is_proxy`, `proxy_name`, and `proxy_phone` | 3819 |
| Client-generated `operation_id` handled at most once | `PRIMARY KEY (operation_id)` on `audit_logs` | 1062 |
| At most one current round and one current event | `UNIQUE` key on generated column `current_marker` | 1062 |

**Listing 1.** Excerpt of `gown_reservations` (`db/init/01-schema.sql`, constraint names omitted).

```sql
CREATE TABLE gown_reservations (
  id BIGINT NOT NULL AUTO_INCREMENT,   user_id BIGINT NOT NULL,   period_id CHAR(7) NOT NULL,
  rent_slot_id BIGINT NOT NULL,   return_slot_id BIGINT NOT NULL,
  status          ENUM('reserved', 'cancelled') NOT NULL DEFAULT 'reserved',
  -- ... name, student_id, department, phone, size, proxy columns, created_by ...
  version         INT       NOT NULL DEFAULT 1,
  reserved_marker TINYINT GENERATED ALWAYS AS (IF(status = 'reserved', 1, NULL)) VIRTUAL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_gown_reservations_active (user_id, period_id, reserved_marker),
  FOREIGN KEY (rent_slot_id, period_id) REFERENCES gown_slots (id, period_id),
  FOREIGN KEY (return_slot_id, period_id) REFERENCES gown_slots (id, period_id),
  -- ... created_at, updated_at, FKs to users and gown_periods, proxy CHECK constraint ...
) ENGINE = InnoDB;
```

Composite foreign keys block picking a slot from another round and require `UNIQUE (id, period_id)` on `gown_slots` because MySQL 8.4 rejects FKs to non-unique keys. In St:talk, "no choice" (`0` in the API) is stored as `NULL`, which SQL FKs ignore [8, §15.1.20], while two `CHECK` constraints [8, §15.1.20.6] forbid two `NULL`s or two identical mentor numbers.

Rules that inspect the current clock or other rows stay in Java code (Table B1), including application windows, return time not preceding pickup time, and disabled slots. For concurrent edits, the schema provides `version` (Section 3.5).

### 3.4 Access control (P3)

I created one MySQL account per role (Table B2) with plain `GRANT` statements [8, §15.7.1.6] (Listing 2). `gradgown_student` has no `DELETE` anywhere since canceling updates `status`, and its `UPDATE` is granted column by column so even a buggy student server cannot alter `user_id` or `period_id`. It has no privilege on `announcements`, reading only the `SQL SECURITY DEFINER` view `visible_announcements`, so hidden drafts cannot reach the student server. No account can run DDL.

**Listing 2.** Security-definer view and selected account grants (`db/init/02-views.sql`, `03-accounts.sql`).

```sql
CREATE SQL SECURITY DEFINER VIEW visible_announcements AS
  SELECT id, title, content, /* ... seven more columns, excluding is_visible ... */ updated_at
  FROM announcements WHERE is_visible = TRUE;
GRANT SELECT ON gradgown.visible_announcements TO 'gradgown_student'@'%';
GRANT SELECT, INSERT ON gradgown.gown_reservations TO 'gradgown_student'@'%';
GRANT UPDATE (status, rent_slot_id, return_slot_id, name, student_id, department, phone, size,
              is_proxy, proxy_name, proxy_phone, version)
  ON gradgown.gown_reservations TO 'gradgown_student'@'%';
GRANT SELECT ON gradgown.* TO 'gradgown_admin'@'%';
```

In `admin-server`, `RoleRoutingDataSource` (`AbstractRoutingDataSource`) holds two HikariCP pools (`gradgown_admin` and `gradgown_master`) and picks one per request from the session role without any `isMaster` check in Java. If an `admin` tries to close applications, the `UPDATE` runs as `gradgown_admin`, MySQL rejects it with error 1142, and the server returns HTTP 403.

Because MySQL grants stop at the column level [8, §15.7.1.6] with no row-level policy, all students share `gradgown_student` and MySQL cannot separate one student's rows from another's. `student-server` enforces that boundary by filtering every `SELECT` and `UPDATE` with `WHERE user_id = ?` and binding the session `user_id` on `INSERT`. Firestore Rules previously handled this per UID, so this guarantee moved from the database into server code.

### 3.5 Reservation flow end to end

Each write request carries a client-generated `operationId`. First, `student-server` inserts a `received` row into `audit_logs` in its own transaction. If `PRIMARY KEY (operation_id)` fails with 1062, it is a retry: an earlier `succeeded` result is replayed and other states are rejected. Otherwise, one transaction checks time-window rules, runs the `INSERT` in Listing 3, and marks the audit row `succeeded`. The server never queries first to check for an existing reservation—it inserts directly and maps error 1062 from `uq_gown_reservations_active` to `already-exists`. Edits and cancels run `UPDATE ... SET version = version + 1 WHERE id = :id AND user_id = :userId AND version = :version AND status = 'reserved'`, returning `aborted` if zero rows match.

**Listing 3.** Inserting a reservation and translating duplicate-key error 1062 (`ReservationRepository`, `ReservationService`).

```java
jdbc.sql("""                                                    // ReservationRepository.insert
    INSERT INTO gown_reservations
      (user_id, period_id, rent_slot_id, return_slot_id, status, /* ... */ created_by)
    VALUES (:userId, :periodId, :rentSlotId, :returnSlotId, 'reserved', /* ... */ :userId)
    """).param("userId", userId) /* ... remaining parameters ... */ .update(key);
try {                                                          // ReservationService.create
  long id = reservations.insert(user.id(), period.id(), rentSlot.id(), returnSlot.id(), valid);
  return new Done(id, "reserved");
} catch (DataAccessException failure) {
  if (MySqlError.is(failure, MySqlError.DUPLICATE_KEY)) {   // 1062 from uq_gown_reservations_active
    throw new ApiException(ErrorCode.ALREADY_EXISTS, /* message */, null, failure);
  }
  throw failure;
}
```

### 3.6 Reproducing the system

Code and SQL scripts are at `github.com/beeean17/gradgown`. `docker compose up -d --wait` starts MySQL 8.4 and runs `db/init/01`–`04`, and `./gradlew test` starts an isolated MySQL Testcontainer to run all 257 tests (also passing in GitHub Actions CI). Appendix E lists full startup commands.

## 4. Evaluation

### 4.1 Do the constraints and privileges hold? (P2, P3)

Table 2 summarizes the 257 automated tests. Every DB test runs against a real MySQL 8.4.13 container initialized from `db/init`, never H2. Schema tests check both forbidden and valid rows, and privilege tests connect directly as each account. Listing 4 shows live `mysql` client rejections on the seed data.

**Table 2.** Breakdown of the 257 automated tests (all passing).

| Layer | Tests | Representative check |
|---|---|---|
| Schema constraints | 42 | Rejects a second active reservation (1062); accepts a new one after cancellation |
| Account privileges | 124 | Denies student `DELETE` (1142), student `UPDATE` on `user_id` (1143), and any admin write |
| Domain rules (no DB) | 19 | Rejects timestamps outside or exactly on application window boundaries |
| Student server HTTP | 35 | Modifying another student's reservation ID returns `not-found` and leaves the row unchanged |
| Concurrent requests | 4 | Among 8 simultaneous creates by one student, 1 succeeds; same for 8 concurrent updates |
| Admin server HTTP | 23 | Admin attempt to close applications hits MySQL 1142 and returns HTTP 403; master succeeds |
| API contract & config | 9 + 1 | Checks JSON response fields against front-end types and Docker image tag parity |

**Listing 4.** `mysql` client output on seed data as `gradgown_master` and `gradgown_admin` (user 1 already holds a 2027-02 reservation).

```text
mysql> INSERT INTO gown_reservations (user_id, period_id, /* ... */) VALUES (1, '2027-02', /* ... */);
ERROR 1062 (23000) at line 1: Duplicate entry '1-2027-02-1' for key 'gown_reservations.uq_gown_reservations_active'
mysql> UPDATE gown_periods SET is_open = FALSE WHERE id = '2027-02';
ERROR 1142 (42000) at line 1: UPDATE command denied to user 'gradgown_admin'@'127.0.0.1' for table 'gown_periods'
```

The concurrency test directly checks P2: `grad42` prevented double booking via a transactional query before writing, whereas here eight parallel requests race without a pre-check and `uq_gown_reservations_active` lets one succeed. I also tested the student and admin UI flows in headless Chrome (Screens D1–D3).

Because my own tests reflected my implementation assumptions, I also ran black-box checks (assisted by separate Claude Code sessions given only the docs and code) that audited the SQL and sent malformed inputs and unexpected headers to both servers. None bypassed a constraint or grant, and across 3,150 mixed `admin` and `master` requests, MySQL's general log confirmed every query ran on the account matching the caller's role. All uncovered bugs were in Java code: lenient JSON coercion, pool exhaustion from nested reads, and one error-handling bug around a constraint where a dropped response marked a committed audit row `failed`, breaking retry replay. I fixed these with regression tests and left six out-of-scope edge cases documented (Section 4.4).

### 4.2 Where is the filtering done? (P1)

**Method.** I loaded identical synthetic data into MySQL 8.4 and a local Firestore emulator at estimated scale and 100× scale (`eval` module), comparing `grad42`'s queries against our server SQL. "Read" means documents returned by Firestore versus InnoDB rows examined (`EXPLAIN ANALYZE`). Execution times are not compared across stores because an emulator is not production Firestore.

**Table 3.** Query structure comparison. Payload sizes are approximate; MySQL times are local container reference values.

| Task | Dataset | Original queries (Firestore emulator) | Rebuilt SQL (MySQL 8.4) |
|---|---|---|---|
| Find one student mid-round | 1,000 reservations | 10 requests, 510 docs (513 KB) | 1 SQL, 1 row (470 B); 1,004 rows read |
| | 100,000 | 1,000 requests, 51,000 docs (50.2 MB) | 1 SQL, 1 row; 100,004 rows read (67 ms) |
| Count registrations per mentor & session | 300 registrations | 300 docs (236 KB), counted in browser | 1 SQL, 8 rows (457 B); 1,696 rows read |
| | 30,000 | Reads 1,001 docs, then throws an error | 1 SQL, 8 rows; 168,012 rows read (38 ms) |
| Find an old rejected entry in audit log | 5,000 entries | Not in newest 200 docs (screen limit) | By ID: 2 rows read. Paging: 10 pages, 1,028 rows |
| | 500,000 | Same (newest 200 only) | By ID: 2 rows read. Paging: 1,000 pages, 206,222 rows |
| Fetch student announcements | 30 total (5 hidden) | 1 doc (34 KB), includes 5 hidden | 25 visible rows (22 KB), 0 hidden |

**Why Table 3 looks like this.** `grad42` downloads 51 documents per 50-row page and filters in JavaScript, so finding a student at rank $k$ from newest takes $\lceil k/50 \rceil$ page requests and $51\lceil k/50 \rceil$ documents. In MySQL, `WHERE` filters the full round before returning the single matching row.

Table 3 does not mean MySQL examines fewer rows internally. Name/phone search uses `LIKE '%…%'`, which B-tree indexes cannot accelerate [8, §10.3.9], scanning the whole round; the St:talk `GROUP BY` scans registrations twice (`UNION ALL`) plus a temp table while its screen also fetches the full list. What shrinks is network transfer and round trips. Also, `grad42` never shows silent miscounts: its screens state "current page" and "latest 200," it throws an error past 1,000 registrations, supports `.xlsx` export, and provides a 24-hour Cloud Logging lookup by `operationId`. At normal scale (300), both count accurately. Firestore's server-side `count()`, unused by `grad42`, could replace the St:talk tally but not substring search.

**Index tuning.** I started with only key-created indexes and added two composite indexes on `audit_logs` from `EXPLAIN ANALYZE` (Table 4). Without them, each page sorted all 500,000 rows. `(created_at, operation_id)` cut a 20%-selective filter (`rejected`) to 303 rows, but an empty filter (`failed`) scanned all 500,002 index entries, which `(outcome, created_at, operation_id)` cut to 1 row.

**Table 4.** InnoDB rows examined for the first page (limit 51) of 500,000 `audit_logs` entries across index configurations.

| Requested first page | No secondary index | `(created_at, operation_id)` | + `(outcome, created_at, operation_id)` |
|---|---|---|---|
| `rejected` entries (20% of table) | 500,054 rows (103 ms) | 303 rows (0.7 ms) | 102 rows (0.7 ms) |
| `failed` entries (0 rows in table) | not measured | 500,002 rows (389 ms) | 1 row (0.3 ms) |

Testing deeper pages revealed another SQL detail: writing the keyset cursor as `(created_at, operation_id) < (?, ?)` prevented an index range scan and rescanned from the newest row on every page. Rewriting it as $t < t_0 \lor (t = t_0 \land \mathit{id} < \mathit{id}_0)$ per the MySQL manual [8, §10.2.1.22] kept 1,000 pages at ~200 rows per page, though direct lookup by `operation_id` still wins (2 rows).

### 4.3 Front-end bundle impact

Dropping the Firebase SDK reduced student total JS from 1,444 KB to 890 KB and first-screen JS from 1,155 KB to 598 KB (Table C1), replacing the Firestore Listen channel with four same-origin REST calls. No load-time speedup is claimed: I had already cut `grad42`'s mobile Lighthouse LCP from 10.85 s to 5.66 s before this fork, and this prototype runs locally.

### 4.4 Limitations

- **No real-time push.** Firestore pushed closures immediately via `onSnapshot`. The student web now polls every 30 s, taking 23–27 s to reflect a closure in browser checks.
- **User isolation in server SQL.** Because students share `gradgown_student`, a missing `WHERE user_id = ?` could read or edit another student's row; column grants only block changing `user_id`.
- **Omitted features and close race.** OAuth, hosting, encryption, and email are omitted, and `student-server` reads `is_open` without a lock, allowing an in-flight create to commit right after closure.
- **Synthetic benchmarks.** Measurements use an emulator and uniform synthetic data of estimated size. Recent applicants appear on `grad42`'s first page rather than mid-round.

## 5. Conclusion and Lessons Learned

Rebuilding `grad42` on MySQL 8.4 moved business rules into constraints, role separation into DB accounts and a view, and filtering/counting into SQL. All 257 tests and black-box checks confirmed that MySQL blocks invalid rows and unauthorized writes under concurrency, while benchmarks showed server filtering cutting network payloads rather than engine scans, at the cost of real-time listeners and per-user DB read rules.

- **Bugs clustered in server code, not in constraints.** Every black-box defect occurred in Java input parsing, pool usage, or error handling around a query; no bad row ever bypassed a SQL constraint.
- **Negative tests caught a timezone setup bug.** When my seed script ran in UTC instead of Asia/Seoul, slot timestamps shifted; a negative test expecting duplicate slot times to fail caught it when the insert succeeded.
- **Removing `onSnapshot` pushed refresh logic onto the UI.** Four of six browser bugs came from stale UI state after errors, tab switches, or closures once automatic pushes were gone.
- **Self-designed benchmarks invite favorable misreadings.** Re-checking my first draft against `grad42`'s code caught four overstatements: saying `grad42` silently miscounts past 1,000 (it throws an error), saying the audit index always read ~300 rows per page (deeper pages rescanned before the cursor fix), and twice crediting this rebuild for front-end optimizations I had already shipped in `grad42`.

**Future improvements.** Prefix search on student IDs or an ngram full-text index would avoid `LIKE '%…%'` full-round scans, locking the round row (`FOR SHARE`) would close the application-close race, and benchmark distributions should come from anonymized production counts.

## References

1. Google. *Cloud Firestore data model.* firebase.google.com/docs/firestore/data-model
2. Google. *Understand Cloud Firestore billing.* firebase.google.com/docs/firestore/pricing
3. Google. *Securely query data.* firebase.google.com/docs/firestore/security/rules-query
4. M. Kleppmann. *Designing Data-Intensive Applications.* 1st ed., O'Reilly Media, 2017. Chapter 2.
5. P. J. Sadalage and M. Fowler. *NoSQL Distilled.* Addison-Wesley, 2012.
6. Google. *Firebase App Check.* firebase.google.com/docs/app-check
7. Google. *Control access to specific fields.* firebase.google.com/docs/firestore/security/rules-fields
8. Oracle. *MySQL 8.4 Reference Manual.* dev.mysql.com/doc/refman/8.4/en/. Sections cited: 10.2.1.22 Row Constructor Expression Optimization; 10.3.9 Comparison of B-Tree and Hash Indexes; 15.1.15 CREATE INDEX Statement; 15.1.20 CREATE TABLE Statement; 15.1.20.6 CHECK Constraints; 15.1.20.8 CREATE TABLE and Generated Columns; 15.7.1.6 GRANT Statement.

Web references were accessed on 23 November 2026. I used Claude Code as an AI coding and review assistant while implementing the prototype, running the black-box checks in Section 4.1, and drafting this report; I built and operated `grad42`, made all design decisions, and verified the schemas, queries, and measurements.

<div class="page"></div>

## Appendix A. Full Schema

![Figure A1. Full ER diagram of all 11 tables with primary keys and all 15 foreign keys (non-key columns abbreviated). Relationship lines attach to table boxes rather than specific column rows; edge labels name the referencing columns.](figures/er-full.png)

**Table A1.** Mapping from Firestore documents and collections to MySQL tables.

| Firestore (original `grad42`) | MySQL table | Key structural change |
|---|---|---|
| `users/{uid}` and console member list | `users` | Combines user role (`student`, `admin`, `master`) into one `role` column |
| `settings/reservation` (single active-round doc) | `gown_periods` | Stores one row per round so past rounds retain their settings |
| `slotsByDate` nested map in `settings/reservation` | `gown_slots` | Normalizes each time slot into its own row |
| `users/{uid}/gown_reservations/*` | `gown_reservations` | References rent and return slots via FKs instead of copying formatted time strings |
| `settings/mentoring` (`sessions[]`, `options[]`) | `mentoring_events`, `mentoring_sessions`, `mentoring_options` | Normalizes sessions and mentor options into separate child tables |
| `users/{uid}/mentoring_registrations/*` | `mentoring_registrations` | References mentor options via composite FKs; maps `0` ("no choice") to `NULL`; drops copied email |
| `information/announcements` (single map doc) | `announcements`, view `visible_announcements` | Stores one row per announcement; students query only the filtered view |
| `information/faq` (single map doc) | `faqs` | Stores one row per FAQ entry |
| `adminAuditLogs/{operationId}` | `audit_logs` | Uses client `operation_id` as `PRIMARY KEY` for idempotency |

**Table A2.** Complete column list for all 11 tables in DDL order (`db/init/01-schema.sql`). Columns are `NOT NULL` unless marked `(null)`.

| Table | Columns |
|---|---|
| `users` | `id` BIGINT (PK), `email` VARCHAR(254), `role` ENUM, `created_at` TIMESTAMP, `last_login_at` TIMESTAMP (null) |
| `gown_periods` | `id` CHAR(7) (PK), `is_open` BOOLEAN, `apply_starts_at` TIMESTAMP, `apply_ends_at` TIMESTAMP, `edit_starts_at` TIMESTAMP, `edit_ends_at` TIMESTAMP, `is_current` BOOLEAN, `current_marker` TINYINT (generated, null) |
| `gown_slots` | `id` BIGINT (PK), `period_id` CHAR(7) (FK), `starts_at` TIMESTAMP, `ends_at` TIMESTAMP, `enabled` BOOLEAN |
| `gown_reservations` | `id` BIGINT (PK), `user_id` BIGINT (FK), `period_id` CHAR(7) (FK), `rent_slot_id` BIGINT (FK), `return_slot_id` BIGINT (FK), `status` ENUM, `name` VARCHAR(60), `student_id` VARCHAR(30), `department` VARCHAR(60), `phone` VARCHAR(30), `size` ENUM, `is_proxy` BOOLEAN, `proxy_name` VARCHAR(60) (null), `proxy_phone` VARCHAR(30) (null), `created_by` BIGINT (FK), `version` INT, `created_at` TIMESTAMP, `updated_at` TIMESTAMP, `reserved_marker` TINYINT (generated, null) |
| `mentoring_events` | `id` CHAR(7) (PK), `is_open` BOOLEAN, `apply_starts_at` TIMESTAMP, `apply_ends_at` TIMESTAMP, `event_date` DATE, `location` VARCHAR(200), `intro` VARCHAR(3000), `notes` JSON, `epic_folio_url` VARCHAR(500), `is_epic_folio_link_open` BOOLEAN, `is_current` BOOLEAN, `current_marker` TINYINT (generated, null) |
| `mentoring_sessions` | `event_id` CHAR(7) (PK, FK), `session_no` TINYINT (PK), `label` VARCHAR(30), `starts_at` TIMESTAMP, `ends_at` TIMESTAMP |
| `mentoring_options` | `event_id` CHAR(7) (PK, FK), `option_no` TINYINT (PK), `name` VARCHAR(200) |
| `mentoring_registrations` | `id` BIGINT (PK), `user_id` BIGINT (FK), `event_id` CHAR(7) (FK), `first_option_no` TINYINT (FK, null), `second_option_no` TINYINT (FK, null), `status` ENUM, `name` VARCHAR(60), `department` VARCHAR(60), `student_id` VARCHAR(30), `grade` TINYINT, `phone` VARCHAR(30), `created_by` BIGINT (FK), `version` INT, `created_at` TIMESTAMP, `updated_at` TIMESTAMP, `reserved_marker` TINYINT (generated, null) |
| `announcements` | `id` BIGINT (PK), `title` VARCHAR(200), `content` TEXT, `category` VARCHAR(30), `is_pinned` BOOLEAN, `is_visible` BOOLEAN, `is_popup` BOOLEAN, `popup_order` INT (null), `show_on_home` BOOLEAN, `author_id` BIGINT (FK), `created_at` TIMESTAMP, `updated_at` TIMESTAMP |
| `faqs` | `id` BIGINT (PK), `question` VARCHAR(500), `answer` TEXT, `category` VARCHAR(30), `tags` JSON, `display_order` INT, `is_visible` BOOLEAN, `created_at` TIMESTAMP, `updated_at` TIMESTAMP |
| `audit_logs` | `operation_id` VARCHAR(128) (PK), `domain` VARCHAR(20), `action` VARCHAR(40), `actor_id` BIGINT (FK), `target_id` BIGINT (null), `outcome` ENUM, `failure_kind` ENUM (null), `error_code` VARCHAR(40) (null), `created_at` TIMESTAMP(3), `completed_at` TIMESTAMP(3) (null) |

## Appendix B. Server-Side Rules and Account Privileges

**Table B1.** Business rules kept in server Java code and why SQL constraints cannot express them directly.

| Rule | Why it stays in server code |
|---|---|
| Create, update, and cancel allowed only while open and inside window | Depends on current wall-clock time |
| Return time must not precede pickup time | Compares timestamps on two referenced `gown_slots` rows |
| Disabled slots cannot be selected | Checks `enabled = TRUE` on a referenced `gown_slots` row |
| Only an active reservation of the current round can be modified | Depends on which `gown_periods` row is current |
| Mentoring can open only when all seven mentor names are non-empty | Condition spanning seven rows in `mentoring_options` |
| Concurrent edits with a stale version are rejected | Schema stores `version`; SQL `UPDATE` checks `WHERE version = ?` |

**Table B2.** Privilege matrix across the three MySQL accounts ("all" = `SELECT`, `INSERT`, `UPDATE`, `DELETE`; no account has DDL privileges).

| Target objects | `gradgown_student` | `gradgown_admin` | `gradgown_master` |
|---|---|---|---|
| Rounds, slots, events, sessions, options | `SELECT` | `SELECT` | all |
| `gown_reservations`, `mentoring_registrations` | `SELECT`, `INSERT`; `UPDATE` on student-editable columns | `SELECT` | all |
| `audit_logs` | `SELECT`, `INSERT`; `UPDATE` on outcome columns and `target_id` | `SELECT` | all |
| `announcements`, `faqs` | none on tables; `SELECT` on `visible_announcements` view | `SELECT` | all |
| `users` | `SELECT`; `UPDATE` on `last_login_at` | `SELECT` | all |

## Appendix C. Front-End Bundle Measurements

**Table C1.** Production JavaScript bundle sizes (`vite build`) before and after removing the Firebase SDK (`admin-web` also removed out-of-scope screens, so its reduction reflects both changes).

| Build target | First-screen JS | gzip | Total JS | gzip |
|---|---|---|---|---|
| Student web (`web`), as imported | 1,155.1 KB | 358.3 KB | 1,443.9 KB | 453.0 KB |
| Student web (`web`), rebuilt | 597.5 KB | 193.6 KB | 889.9 KB | 289.5 KB |
| Admin console (`admin-web`), as imported | 1,403.7 KB | 423.2 KB | 1,403.7 KB | 423.2 KB |
| Admin console (`admin-web`), rebuilt | 712.0 KB | 215.3 KB | 712.0 KB | 215.3 KB |

Full benchmark outputs and `EXPLAIN ANALYZE` plans are available under `eval/results/` in the repository.

## Appendix D. Application Screens

All names, student IDs, and phone numbers shown below come from synthetic seed data.

![Screen D1. Student mobile view showing an active gown reservation with change and cancel controls.](figures/screen-student-me.png)

![Screen D2. Admin console signed in as read-only admin (admin01@example.com), searching reservations across the entire round.](figures/screen-admin-search.png)

![Screen D3. Admin console showing St:talk mentor-by-session registration counts computed via a single SQL GROUP BY query.](figures/screen-admin-counts.png)

## Appendix E. Running Locally

Requires Docker, JDK 21, and Node.js 22.

```sh
docker compose up -d --wait               # Starts MySQL 8.4 on 127.0.0.1:3306 and runs db/init/*.sql
./gradlew :student-server:bootRun         # Starts student server on http://127.0.0.1:8080
./gradlew :admin-server:bootRun           # Starts admin server on http://127.0.0.1:8081
(cd web && npm ci && npm run dev)         # Starts student web on http://127.0.0.1:5173
(cd admin-web && npm ci && npm run dev)   # Starts admin console on http://127.0.0.1:5174
./gradlew test                            # Runs all 257 tests against a dedicated MySQL Testcontainer
```

The test login screen provides seeded accounts: `student01@example.com`–`student05@example.com` on the student site, and `admin01@example.com` (read-only) plus `master01@example.com` on the admin console.
