<!-- The submitted report. Its Korean source is draft-v2.md: change that first, then this file. Build with build-report.mjs (see outline.md). The author line is filled in only at build time (AUTHOR environment variable), because this repository is public. -->

# From Firestore Documents to a Relational Schema: Data, Rules, and Roles of a Graduation Service

(Author name, student ID)

> **Abstract.** `grad42`, a graduation service that I built and run on Firebase, handles gown rentals and applications for an alumni mentoring event. Its data is relational, with rules such as at most one active reservation per student and round, but Firestore's per-document billing and write limits decided its structure, leaving such rules only in function code, jobs that must visit every user, and roles defined in three places. I redesigned the data of both workflows as eleven MySQL 8.4 tables linked by foreign keys, moved the rules into the schema as `UNIQUE`, foreign key and `CHECK` constraints, and mapped the three roles to three MySQL accounts with different privileges. On synthetic data at the service's real size, the original archive routine sent 615 Firestore requests to collect every reservation with its owner where one SQL join, written for this comparison, returns those 50 reservations, and hidden announcements no longer reach the browser. All 257 automated tests pass, those that use the database on a real MySQL server, and a `UNIQUE` key over a generated column keeps any number of cancelled reservations while accepting exactly one of eight concurrent applications from the same student. The gain is in structure and integrity rather than in how much the database reads, and its price is the loss of real-time updates and a boundary between students that only server code enforces.

## 1. Introduction

In a gown rental, a student may reserve in several rounds and, after cancelling, apply again in the same round, but holds at most one active reservation per round, and the pickup and return slots of a reservation must both belong to its round. Rules like these relate records to one another, and a relational schema can declare them as keys. `grad42`, the graduation service I run, keeps its data in Cloud Firestore instead. NoSQL document databases such as Firestore are built for data that is very large and grows fast: in exchange for scalability they give up SQL and part of what a database does, and leave query processing to the application [1]. Firestore also stores, bills and grants access per document. Reads are billed per document read, at least once even for a query that returns nothing [2], read access covers a whole document [3], and writing to one document too often causes contention [4]. When the data is small and relational, the scalability goes unused and billing and limits end up deciding the structure. This report redesigns the data of that service as a relational schema and examines what changes, and what is lost. Running the service showed four costs.

- **P1 The structure follows billing and limits.** To stay within the free daily read quota, announcements and FAQs are each packed into one document, so that a screen costs one read. Reservations and applications for St:talk, an alumni mentoring event, are written by many students at once, so they are split under each user document (`users/{uid}/gown_reservations/{id}`). Neither choice came from the data.
- **P2 Finding something means reading everything.** The function that archives reservations follows the user documents one by one: 615 requests for 306 members, with even the empty query of a user with no reservation billed [2]. The admin search sees only one page of 50 reservations.
- **P3 Rules exist only in code.** "One active reservation per round" and "a slot belongs to its round" are checked by functions that query inside a transaction. Firestore cannot declare uniqueness or references across documents as constraints, so a bug in a function leaves nothing to stop bad data.
- **P4 Permissions are scattered.** Adding a read-only admin meant changing the security rules, a document listing admins and the functions' permission table and keeping them in step by hand. And because read access is per document [3], hidden announcements packed with the others reach every visitor.

This work is a local reimplementation of a live service, not research, so the baseline is that service as it runs on Firebase (Section 4). With 306 members and 90 gown rental applications in ten months, it does not need the scalability that a NoSQL store trades database features for [1].

In this work I take `grad42`'s two web apps, replace the backend with MySQL 8.4 and two Spring Boot servers, and answer the four problems with database features: for P1, eleven tables joined by foreign keys; for P2, server-side SQL that returns only the matching rows; for P3, `UNIQUE`, foreign key and `CHECK` constraints; and for P4, three MySQL accounts with different privileges and a view that filters out hidden announcements.

In the evaluation, automated tests check that the constraints and privileges hold: of eight applications racing from one student, the `UNIQUE` key accepts exactly one (Section 4.1). On synthetic data at the service's real size, the new SQL needs fewer requests and returns less data than the original Firestore queries (one row instead of 50 documents to find a student), though MySQL still reads every reservation of the round (Section 4.2).

The contributions of this work are as follows.

1. *Analysis.* I identified where `grad42`'s structure was shaped by Firestore's billing and limits, and which of the rules that lived only in code can move into the schema.
2. *Design and implementation.* I designed an eleven-table schema with constraints, three database accounts with different privileges and one view, and connected them to the original web apps.
3. *Evaluation.* I tested that the constraints and privileges hold, and compared the requests, data transferred and amount read of the two approaches on the same data.
4. *Limitations.* I recorded that real-time updates are lost and that the boundary between students moves into server code.

Section 2 describes how `grad42` runs on Firebase and why I moved it. Section 3 presents the design and implementation of the schema, the account privileges and the servers. Section 4 presents the tests and the comparative measurements and analyzes their results. Section 5 concludes.

## 2. Background and Motivation

**The service.** `grad42` is a web service that also serves as the homepage of the 42nd Graduation Preparation Committee of Seoul National University of Science and Technology. I built and ran it alone and call it by its repository name. In *gown rental*, a student picks a pickup slot, a return slot and a size for the current round. In *St:talk*, an alumni mentoring event, a student picks a mentor in at least one of two sessions, and two picks must be different mentors. Both workflows consist of a round, options (slots or mentors) and applications, and there are three roles: student, read-only admin, and master. The service has 306 members. From February to November 2026 it took 90 gown rental applications (50 of them in February), and St:talk had 58 and 37 applicants in its two semesters.

**The structure on Firebase.** All state lives in Cloud Firestore, Firebase's NoSQL document database. Besides the documents of P1, each workflow keeps its round settings in one document (slots as a nested map, mentors as an array). Three callable Cloud Functions check and write in transactions, and security rules govern reads: a student reads only their own subcollections, while anyone can read settings and announcements.

**Motivation.** I plan to run this service again next year and to move its backend to a relational database, and in this project I built and tested the database part of that move locally. It uses only synthetic data and leaves out features unrelated to the database (Google sign-in, encryption, email, rate limiting). Sign-in is replaced by choosing a test account, which does not change how the server takes the user ID from the session.

## 3. Design and Implementation

### 3.1 Overall architecture

The goal of this design is to replace the structure that billing and limits decided with tables that refer to one another, and to have the database enforce the rules and permissions that code used to enforce. The screens and business rules do not change, so that the result can be compared directly with the existing approach. Database accounts separate the roles, and the server separates one student from another by filtering queries by the user ID from the session. In Firestore the browser connected to the database directly, so the database held per-user rules; with a server in between, that boundary moves to the server. The schema is hand-written SQL (`db/init/01-schema.sql`), and the key queries appear in the code as plain SQL. Figure 1 shows the result.

![Figure 1. Architecture. Database accounts keep the boundary between roles. The student server connects only as gradgown_student, and the admin server picks gradgown_admin or gradgown_master for each request by the signed-in user's role.](figures/architecture-drawn.svg)

### 3.2 Design

#### 3.2.1 Data model (P1)

Applications that were scattered under user documents in Firestore became tables of their own, and nested maps and arrays whose items are referred to or counted were split into one row per item. The result is eleven tables and one view (Table 1; Table A1 in the appendix maps documents to tables, and Figure A1 shows every column). The two workflows have the same shape, a round, its options and the applications, and share `users` and `audit_logs`. In a St:talk application a `NULL` mentor number means no choice for that session. The role becomes the single `role` column of `users`, and round settings get one row per round, so past rounds keep theirs.

**Table 1.** The eleven tables and their keys. A key in parentheses is composite.

| Table | Primary key | Foreign keys | Unique keys and other rules |
|---|---|---|---|
| `users` | `id` | | `UNIQUE (email)` |
| `gown_periods` (rounds) | `id` | | at most one current round; 3 `CHECK`s |
| `gown_slots` | `id` | `period_id` | `UNIQUE (period_id, starts_at)`, `(id, period_id)`; 1 `CHECK` |
| `gown_reservations` | `id` | `user_id`, `created_by`, `period_id`, `(rent_slot_id, period_id)`, `(return_slot_id, period_id)` | `UNIQUE (user_id, period_id, reserved_marker)`; 1 `CHECK` |
| `mentoring_events` | `id` | | at most one current event; 2 `CHECK`s |
| `mentoring_sessions` | `(event_id, session_no)` | `event_id` | 2 `CHECK`s |
| `mentoring_options` (mentors) | `(event_id, option_no)` | `event_id` | 1 `CHECK` |
| `mentoring_registrations` | `id` | `user_id`, `created_by`, `event_id`, `(event_id, first_option_no)`, `(event_id, second_option_no)` | `UNIQUE (user_id, event_id, reserved_marker)`; 3 `CHECK`s |
| `announcements` | `id` | `author_id` | view `visible_announcements` |
| `faqs` | `id` | | |
| `audit_logs` | `operation_id` | `actor_id` | 2 secondary indexes |

![Figure 2. The five tables of gown rental. A line ends on the column or the composite key it stands for. The rows below a table's columns are its multi-column keys (UK is a unique key) and its CHECK constraint (CK). The dashed line is an ID kept without a foreign key, so that audit records survive when their target is deleted. Columns that no key or rule here rests on are left out.](figures/er-gown-drawn.svg)

A reservation refers by foreign key to its user, its round and its two slots, instead of carrying copies of the slot times as display strings as the original did. A slot ID alone would let a reservation name an existing slot of another round, so each slot is referred to together with the round, against the unique key `(id, period_id)` of `gown_slots` (marked 1 in Figure 2; the key marked 2 is explained in Section 3.2.2).

The design departs from full normalization in three places. Name, student ID, department and phone stay on each reservation and application as entered on its form, and `users` holds only the sign-in email. The `period_id` of a reservation repeats the round of its slots; the `UNIQUE` key needs it, and the composite foreign keys keep the two from disagreeing (Section 3.2.2). An event's notes and an FAQ's tags are shown as they are and never used in a condition, so they remain JSON columns.

With no per-document billing and no shared document to write to, nothing needs packing or splitting, and a job over all users is one join.

#### 3.2.2 Constraints (P3)

Of the rules that function code used to check, those that a key, a foreign key or a `CHECK` can declare moved into the schema; format checks on inputs stay in the server. Table 2 shows representative ones, and Code 1 how the first two are declared.

**Table 2.** Rules moved from code into the schema (representative). The full list is Table A2 in the appendix.

| Rule | Checked in the original by | Enforced in MySQL by | MySQL error |
|---|---|---|---|
| One active reservation per student per round | A query inside a function's transaction | `UNIQUE (user_id, period_id, reserved_marker)` | 1062 |
| A reservation's two slots belong to its own round | Function code | Composite foreign keys `(rent_slot_id, period_id)`, `(return_slot_id, period_id)` | 1452 |
| The two sessions cannot have the same mentor | Function code | `CHECK (first_option_no <> second_option_no)` | 3819 |

**Code 1.** From the DDL of `gown_reservations` (abridged from `db/init/01-schema.sql`).

```sql
CREATE TABLE gown_reservations ( ...
  reserved_marker TINYINT GENERATED ALWAYS AS (IF(status = 'reserved', 1, NULL)) VIRTUAL,
  UNIQUE KEY uq_gown_reservations_active (user_id, period_id, reserved_marker),
  CONSTRAINT fk_gown_reservations_rent_slot
    FOREIGN KEY (rent_slot_id, period_id) REFERENCES gown_slots (id, period_id), ... );
```

MySQL has no partial index, so the `UNIQUE` key includes the generated column `reserved_marker`, which is `NULL` for a cancelled reservation. A `UNIQUE` key allows duplicate `NULL`s, so any number of cancelled reservations can remain while no two active ones can exist. A reservation that picks a slot from another round has no `(id, period_id)` row in `gown_slots` to refer to and is rejected.

Rules that depend on the current time or on column values of other rows stayed in the server (Table A3): whether a request falls within the application window, whether the return time precedes the pickup time (a comparison of two other rows), and whether the chosen slot is disabled (a column of the referenced row).

#### 3.2.3 Privileges (P4)

The roles that were split across three places in the original are gathered into three MySQL accounts and their `GRANT`s (Table 3). The student account cannot delete reservations (cancelling changes a status), column-level privileges keep it from changing a reservation's owner or round, and it reads announcements only through the view `visible_announcements`, which filters out hidden ones.

**Table 3.** What each account may do. "All" is `SELECT`, `INSERT`, `UPDATE`, `DELETE`. No account may `CREATE`, `ALTER` or `DROP`.

| Tables | `gradgown_student` | `gradgown_admin` | `gradgown_master` |
|---|---|---|---|
| `users` | `SELECT`; `UPDATE` of the last sign-in time only | `SELECT` | all |
| Rounds, slots, events, sessions, mentors | `SELECT` | `SELECT` | all |
| Reservations, St:talk applications | `SELECT`, `INSERT`; `UPDATE` of the columns a student changes | `SELECT` | all |
| `audit_logs` | `SELECT`, `INSERT`; `UPDATE` of the outcome columns only | `SELECT` | all |
| `announcements` | none (`SELECT` on the view `visible_announcements` only) | `SELECT` | all |
| `faqs` | none (the student web has no FAQ screen) | `SELECT` | all |

### 3.3 Implementation

Both servers are Spring Boot applications in Java 21 that reach MySQL over JDBC (`jdbc:mysql://127.0.0.1:3306/gradgown`) through Spring's `JdbcClient`, with the SQL as plain strings in the repository classes. The student server uses one connection pool, signed in as `gradgown_student`. The admin server has one pool each for `gradgown_admin` and `gradgown_master`, and `RoleRoutingDataSource` picks one per request by the signed-in user's role, so an admin's write reaches MySQL as the read-only account and is refused there. Everything runs locally: `docker compose up` starts MySQL and applies `db/init/*.sql`, and `./gradlew :student-server:bootRun` and `:admin-server:bootRun` start the servers (Appendix C; source at github.com/beeean17/gradgown).

#### 3.3.1 Applying for a reservation: insert without checking first (P3)

Before writing a reservation, the original function queried, inside a transaction, whether the student already had an active reservation. This implementation skips that query and goes straight to `INSERT` (Code 2). If an active reservation already exists, the `UNIQUE` key of Section 3.2.2 rejects the row with error 1062, and the service turns that error into an "already reserved" response. Because the key accepts only one row even when the same student applies several times at once, the server needs no guard between a check and a write (Section 4.1).

**Code 2.** Inserting a reservation and handling error 1062 (abridged from `ReservationRepository` and `ReservationService`).

```java
// ReservationRepository: insert without checking the rule.
jdbc.sql("""
    INSERT INTO gown_reservations
      (user_id, period_id, rent_slot_id, return_slot_id, status, name, ..., created_by)
    VALUES (:userId, :periodId, :rentSlotId, :returnSlotId, 'reserved', :name, ..., :userId)
    """).param("userId", userId) ... .update(key);   // userId comes from the session, not the request body
```

```java
// ReservationService: turn the database's refusal into a response.
try {
  long id = reservations.insert(user.id(), period.id(), rentSlot.id(), returnSlot.id(), valid);
  return new Done(id, "reserved");
} catch (DataAccessException failure) {
  if (MySqlError.is(failure, MySqlError.DUPLICATE_KEY)) {   // 1062: uq_gown_reservations_active
    throw new ApiException(ErrorCode.ALREADY_EXISTS, /* "already reserved" message */, null, failure);
  }
  throw failure;
}
```

Edits and cancellations use `UPDATE ... WHERE id = ? AND user_id = ? AND version = ?`. If no row changes, the reservation belongs to someone else or another request changed it in the meantime.

#### 3.3.2 Admin search: search the whole round and return only the matches (P2)

The original admin screen received one page of 50 reservations and searched within it. This implementation puts the search term into the SQL `WHERE` clause, searches the whole round, and returns only the rows found (Code 3). Paging uses the last reservation ID seen instead of `OFFSET`, and one extra row is read to know whether a next page exists.

**Code 3.** Searching the reservations of a round (abridged from `GownAdminRepository.findReservations`).

```java
jdbc.sql("""
    SELECT r.id, r.status, r.name, r.student_id, r.phone, ..., u.email, rent_slot.starts_at, ...
    FROM gown_reservations AS r JOIN users AS u ON u.id = r.user_id
    JOIN gown_slots AS rent_slot ON rent_slot.id = r.rent_slot_id    -- likewise for the return slot
    WHERE r.period_id = :periodId AND (:status IS NULL OR r.status = :status)
      AND (:search IS NULL OR r.name LIKE :search OR r.student_id LIKE :search OR r.phone LIKE :search)
      AND (:cursor IS NULL OR r.id < :cursor)
    ORDER BY r.id DESC LIMIT :limit
    """)
    .param("search", search) ... .param("limit", size + 1).query(...).list();   // search is "%term%", % and _ escaped
```

A substring search (`LIKE '%…%'`) cannot use an index on name, student ID or phone, so MySQL compares the term against every reservation of the round (Appendix D). The rows read grow with the number of reservations, and only the data returned gets smaller.

### 3.4 Drawbacks and robustness

This design has two drawbacks. First, changes no longer appear on screen immediately: Firestore pushed changed documents to open screens, but the student web now re-reads every 30 seconds. Application windows open and close on the scale of days, however, and the server re-checks the window before the `INSERT`. Second, server code, not the database, separates one student from another: a query that leaves out the `user_id` condition exposes another student's rows. Column-level privileges protect only the owner column, and the rest is covered by server tests (Section 4.1).

For robustness the design relies on the database. Each command first inserts a row into `audit_logs` under the request ID the client sent and commits it on its own. A repeated ID is refused by the primary key, and the server answers from the earlier outcome. The change and the update of that row to `succeeded` commit in one transaction. MySQL refuses a write that arrives over the wrong account's connection (Code 4), but choosing the pool is server code. One gap remains: the server reads the open flag without a lock, so an application that arrives just as the master closes applications can be stored after closing.

## 4. Evaluation

### 4.1 Do the constraints and privileges hold? (P3, P4)

All 257 automated tests pass (run on 23 November 2026). The 19 business-rule tests need no database, and every test that uses one runs on a real MySQL 8.4.13 container initialized by the scripts in `db/init` (Table D1 in the appendix lists the tests by kind, and Screens B1 to B3 show the running web apps). Schema tests check both that forbidden rows are rejected and that allowed rows go in, and privilege tests connect directly as each account and check what it is allowed and refused. Server tests also check that editing with another student's reservation ID returns `not-found` and leaves the row unchanged. After these tests passed, AI agents given the documents and the code, but no account of the implementation, checked the servers three times by reading the code and by sending unexpected requests. The eleven defects they found were all in server code, and none got past a constraint or privilege declared in the database.

The concurrency test checks the design of Section 3.3.1: when eight applications from one student race without any check by the server, the `UNIQUE` key accepts exactly one.

Code 4 shows two statements passed to the `mysql` client with `-e` on the seed data, each followed by its output. Student 1 already holds a reservation in round 2027-02 there, so inserting another as the master account is refused by the `UNIQUE` key, and closing applications as the admin account is refused by the privileges. No server code is involved in either refusal.

**Code 4.** Statements run on the seed data and their output, the first as `gradgown_master` and the second as `gradgown_admin`.

```text
INSERT INTO gown_reservations (user_id, period_id, rent_slot_id, return_slot_id, name, student_id, department, phone, size, created_by)
  VALUES (1, '2027-02', 6, 14, 'Test', '99990001', 'Test', '010-0000-0001', 'm', 1);
ERROR 1062 (23000) at line 1: Duplicate entry '1-2027-02-1' for key 'gown_reservations.uq_gown_reservations_active'
UPDATE gown_periods SET is_open = FALSE WHERE id = '2027-02';
ERROR 1142 (42000) at line 1: UPDATE command denied to user 'gradgown_admin'@'127.0.0.1' for table 'gown_periods'
```

### 4.2 Comparison with the existing approach at the real size (P1, P2, P4)

**Method.** I loaded the same synthetic data at the service's real size (306 members, 50 reservations in a round, 58 St:talk applications, 18 announcements) into MySQL 8.4 and a local Firestore emulator and ran `grad42`'s queries and this project's SQL, counting documents returned on the Firestore side and rows read by the storage engine on the MySQL side. Times are not compared, because an emulator is not production Firestore. This project has no archive feature, so the MySQL side of the first row is a join written for this comparison. Sizes are the JSON of the Firestore REST response and of the MySQL result rows, not HTTP responses of the servers. Table 4 gives the results.

**Table 4.** What the same work costs at the real size. Response sizes are approximate. *One read per document returned plus one per query that returned nothing [2]; counting the user-listing request per document is an assumption the pricing page does not state.

| Task | `grad42` (Firestore emulator) | This project (MySQL 8.4) |
|---|---|---|
| Collect every reservation with its owner (archive) | 615 requests (3 for the user list, 2 per user), 662 documents (918 billed reads, as counted*), 291.4 KB | 1 SQL statement, 50 rows (19.0 KB), 102 rows read |
| Find one student in a round | 1 request; 50 documents (50.2 KB) received and searched in the browser | 1 SQL statement, 1 row (454 B), 55 rows read |
| Count St:talk applicants per mentor and session | 1 request; 58 documents (45.6 KB) received and counted in the browser | 1 SQL statement, 8 rows (443 B), 344 rows read |
| Announcements sent to a student | 1 request; 1 document (20.2 KB), including 3 hidden announcements | 1 SQL statement, 15 rows (13.3 KB), 21 rows read, 0 hidden |

**Why the results look like this.** The difference comes from where the filtering happens. For archiving, `grad42`'s function reads each of the 306 users twice (the user document, then a query on its reservations), the empty queries of the 256 users without a reservation included (a collection group query, which the admin list uses, would read them at once), while MySQL reads one table with one join. For finding and counting, `grad42` sends every document of the round to the browser, while MySQL filters on the server. For announcements, read access is per document, so the hidden ones are sent too, and in MySQL the view filters them out.

Outside archiving, MySQL does not read less in Table 4. The substring search scans all 50 reservations of the round (55 rows read in all, joins included), and counting scans the 58 applications once per session and then passes them through temporary tables (344 rows). What shrinks in every task is the data returned, and in archiving also the number of requests, and with them the per-document read billing. Measurements at larger sizes, and the indexes added after reading the execution plans, are in Appendix D.

## 5. Conclusion

This project redesigned the data of `grad42` as eleven MySQL tables, with the rules as constraints and the roles as three accounts. The price is the loss of immediate updates and a boundary between students that only server code keeps.

**Findings.** First, the store's billing and limits decided the original structure more than the data did: a choice made to stay within the free read quota later made searching, rule checking and permissions harder. Second, I first estimated 1,000 reservations per round, but the busiest month had 50, a size at which the original admin screen already found every student (Section 4.2), so the gain was in structure and integrity. Designing the measurements before checking the real size was a mistake. Third, I expected the server-side search to use an index, but the execution plan showed that a substring search cannot use one. Fourth, the defects found by the independent checks of Section 4.1 were ones my tests missed because the tests shared my assumptions, such as always sending every field.

**What I would do better.** In this implementation I would first close the gap of Section 3.4 by reading the open flag with a locking read in the same transaction as the `INSERT`. For the service as a whole, I would start with a relational database: the data was relational from the start, and a cloud server offering one would have needed no workaround in the structure. Firebase suited a quick start, but it was the wrong store for this service's data.

## References

1. BigData and HPC Lab, Seoul National University of Science and Technology. Database lecture slides (fall semester 2026), week 13, "Chapter 9. BigData and Distributed Database".
2. Google. *Understand Cloud Firestore billing.* firebase.google.com/docs/firestore/pricing
3. Google. *Control access to specific fields.* firebase.google.com/docs/firestore/security/rules-fields
4. Google. *Best practices for Cloud Firestore*, "Updates to a single document". firebase.google.com/docs/firestore/best-practices

<div class="page"></div>

## Appendix A. Full Schema

![Figure A1. All eleven tables with every column, type, key, secondary index and CHECK constraint, and all 15 foreign keys, drawn from db/init/01-schema.sql. A line ends on the column or the composite key it stands for. The CHECK constraints are worded briefly, and a type followed by null is a nullable column. The view is the box with a dashed border.](figures/er-full-drawn.svg)

**Table A1.** From Firestore documents to MySQL tables.

| Firestore (`grad42`) | MySQL table | What changes |
|---|---|---|
| `users/{uid}` and the document listing admins | `users` | The role (student, admin, master) becomes one `role` column |
| `settings/reservation`, one document for the current round | `gown_periods` | One row per round, so past rounds keep their settings |
| `slotsByDate`, a nested map inside that document | `gown_slots` | One row per slot |
| `users/{uid}/gown_reservations/*` | `gown_reservations` | Refers to its pickup and return slots by foreign key; the display strings of the times are no longer copied |
| `settings/mentoring` with its `sessions[]` and `options[]` arrays | `mentoring_events`, `mentoring_sessions`, `mentoring_options` | One row per session and per mentor |
| `users/{uid}/mentoring_registrations/*` | `mentoring_registrations` | Refers to the chosen mentors by composite foreign key; "no choice" (0) becomes `NULL`; the copied email is dropped |
| `information/announcements`, one document holding every announcement | `announcements`, view `visible_announcements` | One row per announcement; students read only the view |
| `information/faq`, likewise | `faqs` | One row per FAQ |
| `adminAuditLogs/{operationId}` | `audit_logs` | The request ID is the primary key |

**Table A2.** Rules the schema enforces, with the error a violation fails with. All but the last were checked in code in the original.

| Rule | Checked in the original by | Enforced in MySQL by | MySQL error |
|---|---|---|---|
| One active reservation per student per round | A query inside a function's transaction | `UNIQUE (user_id, period_id, reserved_marker)`, where `reserved_marker` is a generated column: 1 when `status = 'reserved'`, else `NULL` | 1062 |
| One active application per student per event | The same | The same construction on `mentoring_registrations` | 1062 |
| A reservation's two slots belong to its own round | Function code | Composite foreign keys `(rent_slot_id, period_id)`, `(return_slot_id, period_id)` → `gown_slots (id, period_id)` | 1452 |
| A chosen mentor belongs to the application's event | Function code | Composite foreign keys `(event_id, first_option_no)`, `(event_id, second_option_no)` → `mentoring_options (event_id, option_no)`; `NULL` is not checked | 1452 |
| The two sessions cannot have the same mentor | Function code | `CHECK (first_option_no <> second_option_no)` | 3819 |
| The two sessions cannot both be "no choice" | Function code | `CHECK (first_option_no IS NOT NULL OR second_option_no IS NOT NULL)` | 3819 |
| A proxy pickup carries the proxy's name and phone | Function code | `CHECK` over `is_proxy`, `proxy_name`, `proxy_phone` | 3819 |
| Grade is 1 to 4; a mentor number is 1 to 7 | Function code | `CHECK ... BETWEEN` (`grade` on the application, `option_no` on `mentoring_options`) | 3819; an application naming a mentor outside 1 to 7 has no row to refer to and fails the foreign key (1452) |
| Size is one of s, m, l | Function code | `ENUM` | 1265 |
| A request is handled only once | Whether the audit log document exists | `PRIMARY KEY (operation_id)` on `audit_logs` | 1062 |
| At most one current round and at most one current event | There was only one settings document | `UNIQUE (current_marker)`, a generated column: 1 when `is_current`, else `NULL` | 1062 |
| A slot, round or user that something refers to cannot be deleted | Not needed (a reservation carried its own copy of the times) | Foreign keys with the default `RESTRICT` | 1451 |

The last row is a rule this design created by replacing copies with references.

**Table A3.** Rules kept in server code, and why.

| Rule | Why the schema cannot hold it |
|---|---|
| Applying, changing and cancelling are allowed only while applications are open and within the window | The answer depends on the current time |
| The return time cannot precede the pickup time | Compares values of two other rows (the slots) |
| A disabled slot cannot be chosen | Depends on a column of the referenced row |
| Only an active reservation of the current round can be changed | Depends on which round is current |
| Applications can open only when all seven mentors have a name | A condition over seven rows of another table |
| A reservation changed in the meantime is not overwritten | The schema supplies only the `version` column; the server puts `version = ?` in the `WHERE` clause of its `UPDATE` |

**Table A4.** Every column of the eleven tables, in the order of `db/init/01-schema.sql`. Columns not marked otherwise are `NOT NULL`.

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

Unique keys besides the primary keys: `users (email)`, `gown_slots (period_id, starts_at)` and `(id, period_id)`, and the marker keys of Table A2. Secondary indexes: `audit_logs (created_at, operation_id)` and `(outcome, created_at, operation_id)`.

## Appendix B. Application Screens

Screens of the two servers and two web apps running locally, captured with headless Chrome. All names, student IDs and phone numbers shown are synthetic seed data.

![Screen B1. Student web (mobile): one active gown reservation with change and cancel controls.](figures/screen-student-me.png)

![Screen B2. Admin web, signed in as a read-only admin (admin01@example.com), searching reservations across the whole round (Code 3 in Section 3.3.2).](figures/screen-admin-search.png)

![Screen B3. Admin web: St:talk applicants per mentor and session, counted with a single SQL GROUP BY.](figures/screen-admin-counts.png)

## Appendix C. Running Locally

Requires Docker, JDK 21 and Node.js 22.

```sh
docker compose up -d --wait               # MySQL 8.4 on 127.0.0.1:3306; runs db/init/*.sql on first start
./gradlew :student-server:bootRun         # Student server, http://127.0.0.1:8080
./gradlew :admin-server:bootRun           # Admin server, http://127.0.0.1:8081
(cd web && npm ci && npm run dev)         # Student web, http://127.0.0.1:5173
(cd admin-web && npm ci && npm run dev)   # Admin web, http://127.0.0.1:5174
./gradlew test                            # All tests, on a separate MySQL test container
```

On the test sign-in screen, choose a seeded account: `student01@example.com` to `student05@example.com` on the student web, and `admin01@example.com` (read-only) or `master01@example.com` on the admin web. The full measurement results and execution plans are in `eval/results/` in the repository, and the measurement method is described in `eval/README.md`.

## Appendix D. Tests and Measurements at Larger Sizes

**Table D1.** The automated tests (run on 23 November 2026, all passing).

| Kind | Tests | Representative check |
|---|---|---|
| Schema constraints | 42 | A second active reservation fails with 1062; a new one after cancelling goes in |
| Account privileges | 124 | A student's `DELETE` (1142), a student's change of `user_id` (1143) and any admin write are refused |
| Business rules (no database) | 19 | Requests outside, or exactly on, the boundaries of the application window are refused |
| Student server HTTP | 35 | Editing with another student's reservation ID returns `not-found` and leaves the row unchanged |
| Concurrent requests | 4 | Of eight simultaneous applications from one student, exactly one succeeds |
| Admin server HTTP | 23 | An admin closing applications gets MySQL's 1142 as HTTP 403; a master succeeds |
| API contract and configuration | 10 | JSON response fields match the web apps' types |

I also ran the same measurements at two sizes larger than the real one (1,000 and 100,000 reservations in a round). Once reservations exceed one page (50), `grad42`'s search looks only within the page it has received, so finding a student in the middle took 10 page requests at 1,000 reservations and 1,000 requests (51 documents each: 51,000 documents, 50.2 MB) at 100,000. MySQL returned one row in one SQL statement at both sizes, reading 1,004 and 100,004 rows to do so. On the MySQL side, I added indexes to the audit log after reading the execution plans. Finding the first page of rejected requests among 500,000 entries read 500,054 rows without a secondary index, 303 rows with an index on `(created_at, operation_id)`, and 102 rows after adding `(outcome, created_at, operation_id)`; a search for an outcome with no entries went from 500,002 rows to 1.
