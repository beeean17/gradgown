<!-- The submitted report. Its Korean source is draft-v2.md: change that first, then this file. Build with build-report.mjs (see outline.md). The author line is filled in only at build time (AUTHOR environment variable), because this repository is public. -->

# From Firestore Documents to a Relational Schema: Data, Rules, and Roles of a Graduation Service

(Author name, student ID)

> **Abstract.** `grad42`, a graduation service that I built and run on Firebase, handles gown rentals and applications for an alumni mentoring event. To fit Firestore's per-document billing and write limits, I split some of its data under each user and packed the rest into single documents, leaving jobs that must visit every user, rules that exist only in function code, and roles defined in three places. I redesigned the data of both workflows as eleven MySQL 8.4 tables linked by foreign keys, moved the rules into the schema as `UNIQUE`, foreign key and `CHECK` constraints, and mapped the three roles to three MySQL accounts with different privileges. All 257 automated tests pass, and those that use the database run on a real MySQL server, where the constraints and privileges hold even under concurrent requests. On synthetic data at the service's real size, collecting every reservation with its owner took the original archive routine 615 Firestore requests where one SQL join returns the same rows, and hidden announcements no longer reach the browser. The gain is in structure and integrity rather than in how much the database reads, and its price is the loss of real-time updates and a boundary between students that only server code enforces.

## 1. Introduction

NoSQL document databases such as Cloud Firestore are built for data that is very large and grows fast. In exchange for very high scalability, such stores give up SQL and part of what a database does, and leave query processing to the application [1]. Firebase adds authentication and a serverless runtime on top, so that a service with few operators can start quickly without running a server. Firestore, however, stores data per document, bills per document and grants access per document. Reads are billed for the documents read to satisfy a query, and at least once even for a query that returns nothing [2]. Read access is granted to a whole document at once [3], and writing to one document too often causes contention, higher latency or errors [4]. When the data is small and relational, with records that refer to one another, the benefit of scalability goes unused and billing and limits end up deciding the structure. The cost shows up when finding data, when enforcing rules and when separating roles. This report redesigns the data of one live service as a relational schema and examines what changes, and what is lost, when that structure is replaced by tables that refer to one another by key.

I met these costs firsthand in `grad42`, a graduation service I have run on Firebase.

- **P1 The structure follows billing and limits.** Announcements and FAQs were each packed into one document so that opening a screen costs one read, because of the free daily read quota. Reservations and St:talk applications are written by many students at once and could not share a document, so they were split under each user document (`users/{uid}/gown_reservations/{id}`). Neither choice came from the data: a reservation is not part of its user.
- **P2 Finding something means reading everything (performance, cost).** With applications scattered by user, any job over all users must follow the user documents one by one. The function that archives reservations sends more than 600 requests for 306 members, and even the empty query of a user with no reservation is billed [2]. During development I came close to the free quota of 50,000 reads a day [2]. The admin search sees only one page of 50 reservations.
- **P3 Rules exist only in code (integrity).** Rules such as "one active reservation per round" and "a slot belongs to its round" are checked by functions that query inside a transaction. Firestore has transactions but cannot declare uniqueness or references across documents as constraints, so a bug in a function leaves nothing to stop bad data.
- **P4 Permissions are scattered.** Adding one role, a read-only admin, meant changing the security rules, a document listing admins and the functions' permission table together and keeping them in step by hand, which took a long time. And because read access is per document [3], the hidden announcements packed into one document reach every visitor.

This work migrates a live service and is not research, so the baseline is the same service's existing approach, `grad42` on Firebase (Section 4). As covered in the course, NoSQL stores and relational databases trade scalability against database features [1], and a service with 306 members and 90 gown rental applications a year does not need that scalability.

In this work I take `grad42`'s two web apps, replace the backend with MySQL 8.4 and two Spring Boot servers, and answer the four problems with database features: for P1, eleven tables joined by foreign keys; for P2, server-side SQL that returns only the matching rows; for P3, `UNIQUE`, foreign key and `CHECK` constraints; and for P4, three MySQL accounts with different privileges and a view that filters out hidden announcements.

In the evaluation, automated tests check that the constraints and privileges hold even when eight applications from one student race (Section 4.1), and I ran the original Firestore queries and the new SQL on synthetic data at the service's real size (Section 4.2). Finding one student sent 454 B to the browser, not 50.2 KB, though MySQL still scanned the round.

The contributions of this work are as follows.

1. *Analysis.* I identified where `grad42`'s structure was shaped by Firestore's billing and limits, and which of the rules that lived only in code can move into the schema.
2. *Design and implementation.* I designed an eleven-table schema with constraints, three database accounts with different privileges and one view, and connected them to the original web apps.
3. *Evaluation.* I tested that the constraints and privileges hold, and compared the requests, data transferred and amount read of the two approaches on the same data.
4. *Limitations.* I recorded that real-time updates are lost and that the boundary between students moves into server code.

Section 2 describes how `grad42` runs on Firebase and why I moved it. Section 3 presents the design and implementation of the schema, the account privileges and the servers. Section 4 presents the results of the tests and the comparative measurements and analyzes why they came out as they did. Section 5 concludes.

## 2. Background and Motivation

**The service.** `grad42` is a web service that also serves as the homepage of the 42nd Graduation Preparation Committee of Seoul National University of Science and Technology. I built and ran it alone, and since it has no official name I call it by its repository name. In *gown rental*, a student picks a pickup slot, a return slot and a size for the current round. In *St:talk*, an alumni mentoring event, a student picks one mentor for each of two sessions. Both workflows consist of a round, options (slots or mentors) and applications, and there are three roles: student, read-only admin, and master. The service has 306 members. From February to November 2026 it took 90 gown rental applications (50 of them in February), and St:talk had 58 and 37 applicants in its two semesters.

**The structure on Firebase.** All state lives in Cloud Firestore, Firebase's NoSQL document database. Applications sit one per document in subcollections under `users/{uid}`, each workflow's round settings in one document (slots as a nested map, mentors as an array), and announcements and FAQs each in one document as a map. Writes are done in transactions by three callable Cloud Functions after checking, and reads are governed by security rules. A student reads only their own subcollections, while settings and announcements can be read by anyone. The student web could request data only after downloading and running JavaScript that included the Firestore SDK, which made its first screen heavy.

**Motivation.** I plan to run this service again next year and to move its backend to a relational database, and in this project I built and tested the database part of that move locally. It uses only synthetic data and leaves out features unrelated to the database (Google sign-in, encryption, email, rate limiting). Sign-in is replaced by choosing a test account. Authentication is common to both approaches, and real sign-in would not change how the server takes the user ID from the session.

## 3. Design and Implementation

### 3.1 Overall architecture

The goal of this design is to replace the structure that billing and limits decided with tables that refer to one another, and to have the database enforce the rules and permissions that code used to enforce. The design takes four directions. The screens and business rules do not change, so that the result can be compared directly with the existing approach. Rules that can be decided from a row's values become constraints, while checks that depend on the current time, such as the application window, stay in the server. Database accounts separate the roles, and the server separates one student from another by filtering queries by the user ID from the session. In Firestore the browser connected to the database directly, so the database had to hold per-user rules. Once a server sits in between, this boundary moves to the server, as in an ordinary web service. Finally, the schema is hand-written SQL (`db/init/01-schema.sql`), not generated by a framework, and the key queries appear in the code as plain SQL. Figure 1 shows the result: the student server connects to MySQL only as the student account, and the admin server as the account matching the signed-in user's role.

![Figure 1. Architecture. Database accounts keep the boundary between roles. The student server connects only as gradgown_student, and the admin server picks gradgown_admin or gradgown_master for each request by the signed-in user's role.](figures/architecture.png)

### 3.2 Design

#### 3.2.1 Data model (P1)

![Figure 2. Core gown-rental tables with their keys and constraint columns. Solid lines are foreign keys; the dashed line is an ID reference without a foreign key, so that audit records survive when their target is deleted. All eleven tables are in Figure A1 in the appendix.](figures/er-gown-compact.png)

Applications that were scattered under user documents in Firestore became tables of their own, and whatever sat inside a document as a nested map or array was split into one row per item. The result is eleven tables and one view: users, rounds, slots and reservations for gown rental; events, sessions, mentors and applications for St:talk; and announcements, FAQs and the audit log (Table A1 maps documents to tables). The role becomes the single `role` column of `users`, and round settings get one row per round, so past rounds keep theirs. A reservation refers by foreign key to its user, its round, and its pickup and return slots, instead of carrying copies of the slot times as display strings as the original did. Figure 2 shows the five tables of gown rental.

In this structure, the criteria that shaped the Firestore structure no longer apply. Reads are not billed per document and simultaneous applications go to different rows, so there is no reason to pack announcements or split applications by user. A job over all users becomes a single join.

#### 3.2.2 Constraints (P3)

Of the rules that function code used to check, every one that can be decided from a row's values alone moved into the schema. Table 1 shows representative ones.

**Table 1.** Rules moved from code into the schema (representative). All twelve are in Table A2 in the appendix.

| Rule | Checked in the original by | Enforced in MySQL by | MySQL error |
|---|---|---|---|
| One active reservation per student per round | A query inside a function's transaction | `UNIQUE (user_id, period_id, reserved_marker)` | 1062 |
| A reservation's two slots belong to its own round | Function code | Composite foreign keys `(rent_slot_id, period_id)`, `(return_slot_id, period_id)` | 1452 |
| The two sessions cannot have the same mentor | Function code | `CHECK (first_option_no <> second_option_no)` | 3819 |
| A request is handled only once | Whether the audit log document exists | `PRIMARY KEY (operation_id)` on `audit_logs` | 1062 |

Two of these were built around MySQL's features. First, "one active reservation" must not count cancelled reservations, but MySQL has no partial index. So the `UNIQUE` key includes a generated column, `reserved_marker`, which is 1 when `status` is `reserved` and `NULL` otherwise. Because a `UNIQUE` key allows duplicate `NULL`s, any number of cancelled reservations can remain while no two active ones can exist. Second, `gown_slots` has a unique key on `(id, period_id)` and a reservation refers to both columns together, so a reservation that picks a slot from another round has no row to refer to and is rejected.

Rules whose answer depends on time stayed in the server: whether a request falls within the application window, whether the return time is after the pickup time (a comparison of two other rows), and whether the chosen slot is disabled (a column of the referenced row). For concurrent edits to the same reservation, the schema supplies only a `version` column, and the server guards them by putting `version = ?` in the `WHERE` clause of its `UPDATE`.

#### 3.2.3 Privileges (P4)

The roles that were split across three places in the original are gathered into three MySQL accounts and their `GRANT`s (Table 2). A read-only admin is just one account with `SELECT` on every table. The student account cannot delete reservations (cancelling changes a status), column-level privileges keep it from changing a reservation's owner or round, and it reads announcements only through the view `visible_announcements`, which filters out hidden ones.

**Table 2.** What each account may do. "All" is `SELECT`, `INSERT`, `UPDATE`, `DELETE`.

| Tables | `gradgown_student` | `gradgown_admin` | `gradgown_master` |
|---|---|---|---|
| `users` | `SELECT`; `UPDATE` of the last sign-in time only | `SELECT` | all |
| Rounds, slots, events, sessions, mentors | `SELECT` | `SELECT` | all |
| Reservations, St:talk applications | `SELECT`, `INSERT`; `UPDATE` of the columns a student changes | `SELECT` | all |
| `audit_logs` | `SELECT`, `INSERT`; `UPDATE` of the outcome columns only | `SELECT` | all |
| `announcements` | none (`SELECT` on the view `visible_announcements` only) | `SELECT` | all |
| `faqs` | none | `SELECT` | all |
| `CREATE`, `ALTER`, `DROP` | none | none | none |

These privileges separate roles, not individual students. Separating students is left to the server (Section 3.4).

### 3.3 Implementation

Both servers are Spring Boot applications in Java 21 that reach MySQL over JDBC through Spring's `JdbcClient`, with the SQL as plain strings in the repository classes. The student server uses one connection pool, signed in as `gradgown_student`. The admin server has one pool each for `gradgown_admin` and `gradgown_master`, and `RoleRoutingDataSource` (a Spring `AbstractRoutingDataSource`) picks one per request by the signed-in user's role, so an admin's write reaches MySQL as the read-only account and is refused there. Everything runs locally with Docker, JDK 21 and Node.js 22: `docker compose up` starts MySQL and applies `db/init/*.sql`, and `./gradlew :student-server:bootRun` and `:admin-server:bootRun` start the servers (Appendix C; source at github.com/beeean17/gradgown). This section shows two pieces of the database code that answer the problems of the introduction.

#### 3.3.1 Applying for a reservation: insert without checking first (P3)

Before writing a reservation, the original function queried, inside a transaction, whether the student already had an active reservation. This implementation skips that query and goes straight to `INSERT` (Code 1). If an active reservation already exists, the `UNIQUE` key of Section 3.2.2 rejects the row with error 1062, and the service turns that error into an "already reserved" response. The rule is enforced by the database, and the server only turns the error into a response the user can read. Because the `UNIQUE` key accepts only one row even when the same student applies several times at once, the server need not guard against another request slipping in between a check and a write (Section 4.1).

**Code 1.** Inserting a reservation and handling error 1062 (abridged from `ReservationRepository.insert` and `ReservationService.create`).

```java
// ReservationRepository: insert without checking the rule.
jdbc.sql("""
    INSERT INTO gown_reservations
      (user_id, period_id, rent_slot_id, return_slot_id, status, name, ..., created_by)
    VALUES (:userId, :periodId, :rentSlotId, :returnSlotId, 'reserved', :name, ..., :userId)
    """)
    .param("userId", userId)          // from the session, not from the request body
    .param("periodId", periodId)
    ...
    .update(key);

// ReservationService: turn the database's refusal into a response.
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

`MySqlError.is` takes the MySQL error number out of the exception Spring has wrapped. (The message means "You already have a reservation in the current round.") Edits and cancellations use `UPDATE ... WHERE id = ? AND user_id = ? AND version = ?`. If no row changes, the reservation belongs to someone else or another request changed it in the meantime.

#### 3.3.2 Admin search: search the whole round and return only the matches (P2)

The original admin screen received one page of 50 reservations and searched within it. This implementation puts the search term into the SQL `WHERE` clause, searches the whole round, and returns only the rows found (Code 2). Paging uses the last reservation ID seen (`r.id < :cursor`) instead of `OFFSET`, and one extra row is read (`size + 1`) to know whether a next page exists. `%` and `_` in the search term are escaped so that they are not taken as wildcards.

**Code 2.** Searching the reservations of a round (abridged from `GownAdminRepository.findReservations`).

```java
jdbc.sql("""
    SELECT r.id, r.status, r.name, r.student_id, r.phone, ..., u.email, rent_slot.starts_at, ...
    FROM gown_reservations AS r JOIN users AS u ON u.id = r.user_id
    JOIN gown_slots AS rent_slot ON rent_slot.id = r.rent_slot_id    -- likewise for the return slot
    WHERE r.period_id = :periodId
      AND (:status IS NULL OR r.status = :status)
      AND (:search IS NULL
           OR r.name LIKE :search OR r.student_id LIKE :search OR r.phone LIKE :search)
      AND (:cursor IS NULL OR r.id < :cursor)
    ORDER BY r.id DESC
    LIMIT :limit
    """)
    .param("periodId", periodId).param("status", status)
    .param("search", search)            // "%term%", with % and _ escaped
    .param("cursor", cursor).param("limit", size + 1)
    .query(GownAdminRepository::reservation)
    .list();
```

A substring search (`LIKE '%…%'`) cannot use an index on name or phone, so MySQL compares the term against reservations one by one. In the execution plan at the real size, it scanned the primary key in reverse and filtered by round and search term together. The rows read therefore grow with the number of reservations in the round (Section 4.2), and only the data sent to the browser gets smaller.

### 3.4 Drawbacks and robustness

This design has two drawbacks that the Firebase version did not have. One is that changes no longer appear on screen immediately. Firestore pushed changed documents to open screens, but the student web now re-reads every 30 seconds. Application windows open and close on the scale of days, however, and the server re-checks the window before the `INSERT`, so an application that arrives after closing is refused. The other is that server code, not the database, separates one student from another. If one query leaves out the `user_id` condition, another student's rows become visible. Column-level privileges protect only the owner column, which even the server cannot change, and the rest is covered by server tests (Section 4.1).

For robustness the design relies on the database. A repeated request is handled only once because the request ID is the primary key of the audit log, and MySQL refuses a write that crosses a role boundary even if server code has a bug. One gap remains. The server reads the open flag without a lock, so an application that arrives at almost the same moment as the master closes applications can be stored just after closing.

## 4. Evaluation

Section 4.1 checks whether the rules and privileges moved into the database actually hold, and Section 4.2 compares the same work under the existing approach and under this one. Screens of the running web apps are in Appendix B.

### 4.1 Do the constraints and privileges hold? (P3, P4)

All 257 automated tests pass (run on 23 November 2026). The 19 business-rule tests need no database, and every test that uses one runs on a real MySQL 8.4.13 container initialized by the scripts in `db/init` (Table D1 in the appendix lists the tests by kind). Schema tests check both that forbidden rows are rejected and that allowed rows go in, and privilege tests connect directly as each account and check what it is allowed and refused. Server tests also check that editing with another student's reservation ID returns `not-found` and leaves the row unchanged.

Code 3 is the output of running statements directly in the `mysql` client on the seed data, where student 1 already holds a reservation in round 2027-02. Inserting another reservation in the same round as the master account is refused by the `UNIQUE` key, and trying to close applications as the admin account is refused by the privileges. No server code is involved in either refusal.

**Code 3.** Output on the seed data (`gradgown_master`, then `gradgown_admin`).

```text
mysql> INSERT INTO gown_reservations (user_id, period_id, /* ... */) VALUES (1, '2027-02', /* ... */);
ERROR 1062 (23000) at line 1: Duplicate entry '1-2027-02-1' for key 'gown_reservations.uq_gown_reservations_active'
mysql> UPDATE gown_periods SET is_open = FALSE WHERE id = '2027-02';
ERROR 1142 (42000) at line 1: UPDATE command denied to user 'gradgown_admin'@'127.0.0.1' for table 'gown_periods'
```

The concurrency test checks the design of Section 3.3.1: when eight applications from one student race without any check by the server, the `UNIQUE` key accepts exactly one.

### 4.2 Comparison with the existing approach at the real size (P1, P2)

**Method.** I loaded the same synthetic data at the service's real size (306 members, 50 reservations in a round, 58 St:talk applications, 18 announcements) into MySQL 8.4 and a local Firestore emulator and ran `grad42`'s queries and this project's SQL. I counted documents returned on the Firestore side and rows read by the storage engine on the MySQL side. Times are not compared, because an emulator is not production Firestore. This project has no archive feature, so the MySQL side of the first row is a join written for this comparison that collects the same list.

**Table 3.** What the same work costs at the real size. Response sizes are approximate. *Counted as one read per document returned plus one per query that returned nothing [2]; counting the user-listing request as one read per document is an assumption the pricing page does not state.

| Task | `grad42` (Firestore emulator) | This project (MySQL 8.4) |
|---|---|---|
| Collect every reservation with its owner (archive) | 615 requests, 662 documents (918 billed reads, as counted*), 291.4 KB | 1 SQL statement, 50 rows (19.0 KB), 102 rows read |
| Find one student in a round | 1 request; 50 documents (50.2 KB) received and searched in the browser | 1 SQL statement, 1 row (454 B), 55 rows read |
| Count St:talk applicants per mentor and session | 58 documents (45.6 KB) received and counted in the browser | 1 SQL statement, 8 rows (443 B), 344 rows read |
| Announcements sent to a student | 1 document (20.2 KB), including 3 hidden announcements | 15 rows (13.3 KB), 0 hidden |

**Why the results look like this.** The difference comes from where the filtering happens. For archiving, `grad42` follows the 306 user documents one by one, and the empty queries of the 256 users without a reservation are billed too, while MySQL reads one table with one join. For finding and counting, `grad42` sends every document of the round to the browser to be filtered, while MySQL filters on the server and returns only the answer. For announcements, read access is per document, so the hidden ones are sent too, and in MySQL the view filters them out.

MySQL does not read less in Table 3. A substring search cannot use an index, so it scans all 50 reservations of the round (55 rows read with the join lookups), and counting scans the 58 applications once per session and then passes them through temporary tables (344 rows). What shrinks is the requests and data exchanged with the browser, and with them the per-document read billing. At the real size `grad42` also always found the student, because a round's reservations fit on one page. Removing the Firebase SDK also cut the student web's first-screen JavaScript from 1,155 KB to 598 KB. Measurements at larger sizes, and the indexes added after reading the execution plans, are in Appendix D.

## 5. Conclusion

This project redesigned the data of `grad42` as eleven MySQL 8.4 tables, turned the rules that function code used to check into constraints, and gathered the roles defined in three places into the `GRANT`s of three accounts. In exchange, changes no longer appear on screen immediately, and only server code separates one student from another.

**Findings.** First, the store's billing and limits decided the original structure more than the data did. A choice made to stay within the free read quota later made searching, rule checking and permissions harder. Second, I first estimated 1,000 reservations per round, but the busiest month had 50. At that size the original admin screen already found every student (Section 4.2), so the server-side search changed nothing a user would notice, and the gain was in structure and integrity. Designing the measurements before checking the real size was a mistake. Third, I expected the server-side search to use an index, but the execution plan showed that a substring search cannot. Fourth, after all my tests had passed I had AI agents check the servers three times, by reading the code and by sending unexpected requests, without telling them how the servers were implemented. They found more defects, for example that an edit sent without the department field erased the stored department, which my tests missed because they always sent every field. All were in Java code, and none got past a rule declared in the database.

**What I would do better.** In this implementation I would first close the gap of Section 3.4 by reading the open flag with a locking read in the same transaction as the `INSERT`. For the service as a whole, I would start with a relational database. The data was relational from the start, so a cloud server offering a relational database instead of Firestore would have needed no workaround in the structure and would have come with tools for backups, monitoring and schema changes. Firebase suited a quick start, but it was the wrong store for this service's data.

## References

1. BigData and HPC Lab, Seoul National University of Science and Technology. Database lecture slides (fall semester 2026), week 13, "Chapter 9. BigData and Distributed Database".
2. Google. *Understand Cloud Firestore billing.* firebase.google.com/docs/firestore/pricing
3. Google. *Control access to specific fields.* firebase.google.com/docs/firestore/security/rules-fields
4. Google. *Best practices for Cloud Firestore*, "Updates to a single document". firebase.google.com/docs/firestore/best-practices

<div class="page"></div>

## Appendix A. Full Schema

![Figure A1. ER diagram of all eleven tables, showing every primary key and all 15 foreign keys; non-key columns are abbreviated. Relationship lines attach to the table boxes, and their labels name the referencing columns.](figures/er-full.png)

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

**Table A2.** All rules moved from code into the schema, with the error a violation fails with.

| Rule | Checked in the original by | Enforced in MySQL by | MySQL error |
|---|---|---|---|
| One active reservation per student per round | A query inside a function's transaction | `UNIQUE (user_id, period_id, reserved_marker)`, where `reserved_marker` is a generated column: 1 when `status = 'reserved'`, else `NULL` | 1062 |
| One active application per student per event | The same | The same construction on `mentoring_registrations` | 1062 |
| A reservation's two slots belong to its own round | Function code | Composite foreign keys `(rent_slot_id, period_id)`, `(return_slot_id, period_id)` → `gown_slots (id, period_id)` | 1452 |
| A chosen mentor belongs to the application's event | Function code | Composite foreign key `(event_id, option_no)`; `NULL` is not checked | 1452 |
| The two sessions cannot have the same mentor | Function code | `CHECK (first_option_no <> second_option_no)` | 3819 |
| The two sessions cannot both be "no choice" | Function code | `CHECK (first_option_no IS NOT NULL OR second_option_no IS NOT NULL)` | 3819 |
| A proxy pickup carries the proxy's name and phone | Function code | `CHECK` over `is_proxy`, `proxy_name`, `proxy_phone` | 3819 |
| Grade is 1 to 4; a mentor number is 1 to 7 | Function code | `CHECK ... BETWEEN` | 3819; an application naming a mentor outside the range fails the foreign key first (1452) |
| Size is one of s, m, l | Function code | `ENUM` | 1265 |
| A request is handled only once | Whether the audit log document exists | `PRIMARY KEY (operation_id)` on `audit_logs` | 1062 |
| One current round and one current event | There was only one settings document | `UNIQUE (current_marker)`, a generated column: 1 when `is_current`, else `NULL` | 1062 |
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

## Appendix B. Application Screens

Screens of the two servers and two web apps running locally, captured with headless Chrome. All names, student IDs and phone numbers shown are synthetic seed data.

![Screen B1. Student web (mobile): one active gown reservation with change and cancel controls.](figures/screen-student-me.png)

![Screen B2. Admin web, signed in as a read-only admin (admin01@example.com), searching reservations across the whole round (Code 2 in Section 3.3.2).](figures/screen-admin-search.png)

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

I also ran the same measurements at two sizes larger than the real one (1,000 and 100,000 reservations in a round). Once reservations exceed one page (50), `grad42`'s search looks only within the page it has received, so finding a student in the middle took 10 page requests at 1,000 reservations and 1,000 requests (51,000 documents, 50.2 MB) at 100,000. MySQL returned one row in one SQL statement at both sizes. On the MySQL side, I added indexes to the audit log after reading the execution plans. Finding the first page of rejected requests among 500,000 entries read 500,054 rows without a secondary index, 303 rows with an index on `(created_at, operation_id)`, and 102 rows after adding `(outcome, created_at, operation_id)`; a search for an outcome with no entries went from 500,002 rows to 1.
