# Rules, Roles and Queries in the Database: Rebuilding a Firestore Gown Reservation Service on MySQL

Database term project report · (author name, student ID)

> **Abstract.** grad42 is the web service through which a university's graduation committee takes reservations for graduation gowns and registrations for an alumni mentoring event. It is built on Firebase, and in that design the database only stores documents: the business rules live in Cloud Functions code, what each role may write is a table inside that code, and the admin application searches and counts in the browser. This project rebuilds both services on MySQL 8.4 and moves those three things into the database. Rules become constraints, roles become three database accounts with table, column and view privileges, and searching and counting become SQL. Two Spring Boot servers with hand-written SQL connect the original's two web front ends to the new schema. All 257 automated tests pass, 237 of them on a real MySQL server; they show the constraints and privileges rejecting what they should, even under simultaneous requests, and a comparison on the same synthetic data shows where the filtering went: to find one person among 1,000 reservations the original's queries need 10 requests and 510 documents, and this project one statement that reads 1,004 rows and returns one.

## 1. Introduction

**Why it matters.** A small service often starts on a backend-as-a-service. There is no server to run: the browser reads a hosted document store directly and sign-in is included. Cloud Firestore is such a store. Data lives in documents grouped into collections [1], a query is billed by the documents read to answer it [2], and access rules allow or refuse a query as a whole instead of filtering its result [3]. As the service grows it acquires rules that span documents, roles with different rights, and questions that operators ask of the whole data set. A document store leaves the structure of the data and the rules across documents to the application [4, 5], so application code gradually becomes the place where the database's work is done. This project rebuilds one such service on a relational database.

**Problem.** In grad42 this has three visible effects. (P1) The admin application searches and counts in the browser, so it cannot find anything outside the page it has downloaded. (P2) Rules such as "one active reservation per student" exist only in function code. (P3) What each role may write is a table in function code, and a hidden announcement is still sent to every browser.

**Existing approach.** The existing approach is the Firebase version itself (Section 2). Its maintainers have begun a production migration to Spring Boot and PostgreSQL, in which reservations exist so far only as schema and entities. No published study of a Firestore-to-MySQL move of this size was found, so the report compares against the original's current code and rests its general claims on vendor manuals and textbooks.

**Proposal.** The project keeps the two web front ends and replaces everything behind them. Rules that a schema can express become constraints, the three roles become three MySQL accounts, so that the database refuses what a role may not do, and searching, paging and counting move into SQL.

**Evaluation.** All 257 automated tests pass; 166 of them check the constraints and privileges on MySQL 8.4 from both sides: the forbidden case is rejected and the allowed one goes through. The original's queries and this project's SQL were then run on the same synthetic data, in a Firestore emulator and in MySQL. Finding one person among 1,000 reservations took 10 requests on one side and one statement on the other.

**Contributions.**

1. *Analysis.* Every point where the front ends touch Firebase was listed, and every rule enforced by code was sorted into "the schema can hold it" or "it must stay in server code".
2. *Design and implementation.* A schema of 11 tables whose rules are UNIQUE keys over generated columns, composite foreign keys and CHECK constraints; three database accounts and a view that keep the role boundary inside MySQL; two servers and the original front ends working end to end.
3. *Evaluation.* Tests that show the constraints and privileges holding, and a measured comparison of query structure that also decided which indexes the schema has.
4. *Limits.* What the rebuild lost, and four claims in earlier readings of the measurements that later checks showed to be too favourable.

Section 2 describes the service and its problems, Section 3 the design and implementation, Section 4 the evaluation and its limits, and Section 5 concludes with what was learned.

## 2. Background and Motivation

**The service.** grad42 offers two services to graduating students. In *gown rental* a student picks a pickup time, a return time and a gown size for the current rental round. In *St:talk*, a mentoring event with invited alumni, a student picks one of seven mentors for each of two sessions. Both have the same skeleton: a *round*, the *units of choice* within it (time slots, mentors) and the *applications* of students. There are three roles: students, admins who may only read, and masters who may change things. A version of the gown rental is in production. The St:talk code described here is on the service's main branch but, by its release checklist of 11 November 2026, was not yet deployed.

**How it is built.** The data is in Firestore. Each user is a document `users/{uid}` with the subcollections `gown_reservations` and `mentoring_registrations`. Each service has one settings document for its current round, with the time slots as a nested map and the mentors as an array. All announcements are fields of one document, and each handled request leaves a document `adminAuditLogs/{operationId}`. The student site reads these documents directly through real-time subscriptions, and the admin application with one-off queries. Apart from a student's own profile, the front ends never write them: three callable Cloud Functions validate each command and write in a transaction. Security Rules decide who may read what (a student only their own documents, anyone the settings and announcements), and which writes a role may make is a table in the function code. App Check with reCAPTCHA Enterprise is enforced on those functions [6].

**Motivation.** The committee will run the service again next year and plans to move its back end to a relational database. This project tries out the database part of that move at coursework scale. It is not deployed, starts from made-up seed data, and leaves out what production needs outside the database (real sign-in, encryption, rate limiting).

**Three problems.** These are referred to by number in Sections 3 and 4.

- **P1 Filtering in the browser.** The reservation list reads the newest 51 documents of a round and searches name, student ID, department and phone within that page only. The registration list reads every document and refuses to work above 1,000. The audit screen searches the newest 200 entries.
- **P2 Rules only in code.** One active reservation per student, a slot that belongs to the round, two different mentors: each is a check in a function, and nothing in the store keeps wrong data out if that code is wrong.
- **P3 Write permissions in code, and no partial read.** A read rule covers a whole document [7], so the document that holds all announcements is public, hidden ones included; the browser removes them before display.

## 3. Design and Implementation

### 3.1 Overview

The goal is that the database itself, not the code in front of it, keeps the data consistent and the roles apart. Three decisions follow: a rule goes into the schema whenever the schema can express it; the boundary between roles is kept by database privileges; and the SQL is written by hand, DDL included. Figure 1 shows the parts. The student site is the original React application with only its data layer replaced; the admin application is the original reduced to the screens in scope. Two Spring Boot servers (Java 21, Spring's `JdbcClient`, no ORM) serve them over REST. Both connect over JDBC to one MySQL 8.4 database in Docker (`jdbc:mysql://127.0.0.1:3306/gradgown`), with separate accounts. Sign-in is a stand-in that picks a seed account.

![Figure 1. Architecture. The account a statement runs on is the role boundary: the student server has only the student account, and the admin server picks an account by who is signed in.](figures/architecture.png)

### 3.2 Data model

![Figure 2. The gown rental part of the schema, with keys and the columns a constraint rests on. Solid lines are foreign keys; the dashed line is a reference without one, because an audit row must outlive its target. Figure A1 shows all 11 tables.](figures/er-gown-compact.png)

The Firestore documents become 11 tables (Figure 2; Tables A1 and A2). The settings document of the current round becomes one row per round in `gown_periods`, so past rounds keep their settings. Its nested map of slots becomes rows of `gown_slots`. A reservation used to carry display strings of its two times; it now refers to its pickup and return slots by foreign key, and the times are read by a join. St:talk has the same shape: an event, its two sessions, its seven mentors and the registrations. Users and the audit log are shared, and each announcement and FAQ is a row.

Two deviations from full normalisation are deliberate. FAQ tags and the notes of an event stay JSON columns, since they are only displayed and never searched; SQL unpacks them with `JSON_TABLE`. A reservation's `period_id` repeats what its pickup slot already implies, because the uniqueness rule below needs it; a composite foreign key keeps the two from disagreeing. One copy was removed: the original stored the applicant's e-mail in every registration, and it is now read from `users`.

### 3.3 Rules as constraints (P2)

Table 1 lists the rules that moved. The central one is "one active reservation per student and round", where a cancelled reservation must not block a new one. Listing 1 shows the construction: a generated column [8, §15.1.20.8] that is 1 while the status is `reserved` and `NULL` otherwise, inside a UNIQUE key. A UNIQUE index admits any number of `NULL`s [8, §15.1.15], so cancelled rows never collide and at most one reserved row exists.

**Table 1.** Rules the schema now enforces, and the MySQL error for a violation: 1062 duplicate key, 1452 no referenced row, 3819 check constraint. All but the last were checks in function code; the original has one settings document and needed no such rule.

| Rule | Enforced by | Error |
|---|---|---|
| One active reservation per student and round, or event | `UNIQUE (user_id, period_id, reserved_marker)`, the last column generated | 1062 |
| A reservation's slots belong to its own round | Composite foreign keys from each slot column with `period_id` | 1452 |
| A chosen mentor belongs to the registration's event | Composite foreign keys from `event_id` with each choice | 1452 |
| Two different mentors, and not both "no choice" | Two `CHECK` constraints | 3819 |
| A pickup by proxy carries the proxy's name and phone | `CHECK` over three columns | 3819 |
| A request (an ID chosen by the browser) is handled once | `PRIMARY KEY (operation_id)` on `audit_logs` | 1062 |
| At most one current round and one current event | `UNIQUE` over a generated column | 1062 |

**Listing 1.** `gown_reservations`, shortened; the names of the foreign keys are left out (`db/init/01-schema.sql`).

```sql
CREATE TABLE gown_reservations (
  id BIGINT NOT NULL AUTO_INCREMENT,   user_id BIGINT NOT NULL,   period_id CHAR(7) NOT NULL,
  rent_slot_id BIGINT NOT NULL,   return_slot_id BIGINT NOT NULL,
  status          ENUM('reserved', 'cancelled') NOT NULL DEFAULT 'reserved',
  -- ... name, student_id, department, phone, size, the proxy columns, created_by ...
  version         INT       NOT NULL DEFAULT 1,
  reserved_marker TINYINT GENERATED ALWAYS AS (IF(status = 'reserved', 1, NULL)) VIRTUAL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_gown_reservations_active (user_id, period_id, reserved_marker),
  FOREIGN KEY (rent_slot_id, period_id) REFERENCES gown_slots (id, period_id),
  FOREIGN KEY (return_slot_id, period_id) REFERENCES gown_slots (id, period_id),
  -- ... also created_at, updated_at, foreign keys to users and gown_periods, a CHECK on the proxy columns ...
) ENGINE = InnoDB;
```

The composite foreign keys make a slot of another round unusable. They need `UNIQUE (id, period_id)` on `gown_slots`, because MySQL 8.4 refuses a foreign key to a non-unique key. In St:talk "no choice" is stored as `NULL`, which a foreign key does not check [8, §15.1.20], and one CHECK constraint [8, §15.1.20.6] forbids two `NULL`s while another forbids two equal choices.

Rules that look at the clock or at another row stay in server code (Table B1): applying only inside the application window, a return time not before the pickup time, no disabled slot. For concurrent changes the schema supplies only a `version` column; Section 3.5 shows its use.

### 3.4 Access control (P3)

Each role is one MySQL account (Table B2), created with plain `GRANT` statements [8, §15.7.1.6]; Listing 2 shows a part. The student account has no `DELETE` on anything, since cancelling changes a status. Its `UPDATE` is granted column by column: a faulty student server could still alter a reservation, but could not reassign one to another user or round. It cannot read `announcements` at all, only a view of the visible rows that runs with its definer's privileges, so a hidden announcement cannot reach the student server whatever its code does. None of the three accounts may change a table definition.

**Listing 2.** The view, part of the student account's privileges, and the admin account's (`db/init/02-views.sql`, `03-accounts.sql`).

```sql
CREATE SQL SECURITY DEFINER VIEW visible_announcements AS
  SELECT id, title, content, /* ... seven more columns, not is_visible ... */ updated_at
  FROM announcements WHERE is_visible = TRUE;
GRANT SELECT ON gradgown.visible_announcements TO 'gradgown_student'@'%';
GRANT SELECT, INSERT ON gradgown.gown_reservations TO 'gradgown_student'@'%';
GRANT UPDATE (status, rent_slot_id, return_slot_id, name, student_id, department, phone, size,
              is_proxy, proxy_name, proxy_phone, version)
  ON gradgown.gown_reservations TO 'gradgown_student'@'%';
GRANT SELECT ON gradgown.* TO 'gradgown_admin'@'%';
```

The admin server holds two connection pools, one per account, and picks one for each request by the role of the person signed in. It contains no "is this a master?" check before a write. When an admin tries to close applications, the statement runs on the read-only account, MySQL refuses it with error 1142 (command denied), and the server turns that error into a 403 response. The boundary is therefore exercised in the running application.

The finest level at which MySQL grants a privilege is the column [8, §15.7.1.6]; it has none per row. Every student goes through the same account, so MySQL cannot tell one student from another. That boundary is kept by the student server: every `SELECT` and `UPDATE` on reservations and registrations filters by `user_id = ?`, and every `INSERT` writes the signed-in user's ID. Firestore's rules did this per user, so here the rebuild moved a guarantee out of the data store and into code.

### 3.5 A reservation, end to end

The browser sends each command with an operation ID of its own choosing. The student server first inserts a row with that ID into `audit_logs`, in its own transaction. If the primary key rejects it (1062), the request is a repeat: an earlier success is returned again, and anything else is refused. Otherwise one transaction checks the time-dependent rules, runs the `INSERT` of Listing 3 and marks the audit row as succeeded, so the two commit together or not at all. The server does not ask first whether the student already has a reservation: it inserts, and turns error 1062 from the UNIQUE key into the answer `already-exists`. A change is an `UPDATE` whose `WHERE` clause names the owner and the version the browser read; if no row changes, someone else changed it first and the answer is `aborted`.

**Listing 3.** Applying, shortened: the statement in `ReservationRepository` and the code around its call in `ReservationService`.

```java
jdbc.sql("""                                                    // in ReservationRepository
    INSERT INTO gown_reservations
      (user_id, period_id, rent_slot_id, return_slot_id, status, /* ... */ created_by)
    VALUES (:userId, :periodId, :rentSlotId, :returnSlotId, 'reserved', /* ... */ :userId)
    """).param("userId", userId) /* ... the other parameters ... */ .update(key);
try {                                                          // in ReservationService
  long id = reservations.insert(user.id(), period.id(), rentSlot.id(), returnSlot.id(), valid);
  return new Done(id, "reserved");
} catch (DataAccessException failure) {
  if (MySqlError.is(failure, MySqlError.DUPLICATE_KEY)) {   // 1062: the UNIQUE key rejected the row
    throw new ApiException(ErrorCode.ALREADY_EXISTS, /* message */, null, failure);
  }
  throw failure;
}
```

### 3.6 Reproducing it

The code is at `github.com/beeean17/gradgown`. `docker compose up -d --wait` starts MySQL and runs the four scripts in `db/init` (schema, view, accounts, seed data); `./gradlew test` runs the tests, starting a MySQL container of its own. The same tests pass in GitHub Actions. Appendix E gives the remaining commands.

## 4. Evaluation

### 4.1 Do the constraints and privileges hold? (P2, P3)

Table 2 counts the tests. Every test that touches the database uses a real MySQL 8.4 container initialised from `db/init`, never a substitute. The schema tests insert rows that a rule forbids and rows that it allows; the privilege tests connect as each account and try statements on both sides of its privileges. Listing 4 shows two of MySQL's answers.

**Table 2.** The 257 tests, all passing, by what they exercise.

| Layer | Tests | A representative result |
|---|---|---|
| Schema constraints | 42 | A second active reservation is rejected (1062); after a cancellation a new one is accepted |
| Account privileges | 124 | A student's `DELETE` (1142) and `UPDATE` of `user_id` (1143) and any write by an admin are denied |
| Domain rules, no database | 19 | An application window is open strictly between its first and last instant |
| Student server over HTTP | 35 | Another student's reservation ID answers `not-found` and the row is unchanged |
| Simultaneous requests | 4 | Of eight applications sent at once by one student exactly one succeeds; likewise of eight changes |
| Admin server over HTTP | 23 | An admin's attempt to close applications is refused by MySQL and answered 403; a master's succeeds |
| Response shapes, configuration | 9 + 1 | Each response has the fields the front end's types expect |

**Listing 4.** `mysql` client output on the seed data, as the master and then the admin account; student 1 already has a reservation in 2027-02.

```text
mysql> INSERT INTO gown_reservations (user_id, period_id, /* ... */) VALUES (1, '2027-02', /* ... */);
ERROR 1062 (23000) at line 1: Duplicate entry '1-2027-02-1' for key 'gown_reservations.uq_gown_reservations_active'
mysql> UPDATE gown_periods SET is_open = FALSE WHERE id = '2027-02';
ERROR 1142 (42000) at line 1: UPDATE command denied to user 'gradgown_admin'@'127.0.0.1' for table 'gown_periods'
```

The race result matters most for P2: the original prevented a double reservation with a query inside a transaction, and here nothing checks first, eight requests race, and the UNIQUE key lets one through. A headless browser also drove the student flows and the admin read screens (Screens D1 to D3).

Tests cover only what their author thought of, so AI agents that were given the documents and the code, but not the implementer's reasoning, also read the servers and sent them requests the API does not expect. No request got past a constraint or a privilege, and in 3,150 mixed admin and master requests MySQL's general log showed every statement on the account that matched the signed-in role. The defects they found were all in server code: input handling, resource handling and, once, the code around a constraint (a retry after a lost response was not recognised). These were fixed and given tests; six further findings were left as out of scope, and Section 4.4 names the main one.

### 4.2 Where is the filtering done? (P1)

**Method.** The same synthetic data was loaded into MySQL and into a local Firestore emulator, at the service's estimated size and, to see how the costs grow, at a hundred times that. The original's queries were rewritten from its source; this project's SQL was copied from the servers. "Read" means documents returned for Firestore and rows read by the storage engine for MySQL. Times are not compared across the two, since an emulator is not the real Firestore.

**Table 3.** Where the filtering is done. Sizes are approximate; the MySQL times are from a local container, for reference only.

| Question | Data | Original queries, Firestore emulator | This project's SQL, MySQL |
|---|---|---|---|
| Find one person in the middle of a round | 1,000 reservations | 10 requests, 510 documents (513 KB) | 1 statement, 1 row (470 B); 1,004 rows read |
| | 100,000 | 1,000 requests, 51,000 documents (50.2 MB) | 1 statement, 1 row; 100,004 rows read (67 ms) |
| Count registrations per mentor and session | 300 registrations | 300 documents (236 KB), counted in the browser | 1 statement, 8 rows (457 B); 1,696 rows read |
| | 30,000 | Reads 1,001 documents, then reports an error | 1 statement, 8 rows; 168,012 rows read (38 ms) |
| Find an old rejected request in the audit log | 5,000 entries | Not in the newest 200, which is all it reads | By ID: 2 rows read. By paging: 10 pages, 1,028 rows |
| | 500,000 | The same | By ID: 2 rows read. By paging: 1,000 pages, 206,222 rows |
| Announcements sent to a student | 30, 5 hidden | 1 document (34 KB), hidden ones included | The 25 visible rows (22 KB) |

**Why Table 3 looks like this.** The original downloads a page and filters it in the browser. A page shows 50 reservations and reads 51, so a person at position $k$ from the newest costs $\lceil k/50 \rceil$ requests and $51\lceil k/50 \rceil$ documents, each request a press of "next". In SQL the `WHERE` clause is applied to the whole round before anything is sent, so the cost is one statement and one row wherever the person is.

Table 3 does not show MySQL reading less. The name search is `LIKE '%…%'`, which no B-tree index can serve [8, §10.3.9], so it reads every reservation of the round; the count (seven mentors and "no choice") reads the registrations twice and its temporary table twice more, and its screen still downloads the whole list as well. What shrinks is what travels to the browser and the number of round trips. Nor does the table show the original giving wrong answers. Its screens say that they search "the current page" and "the latest 200", it reports an error above 1,000 registrations instead of a wrong count, and at the estimated size both sides count correctly. It can also export a whole list, and another screen finds a request by ID in the last day's server logs.

**Indexes.** The schema began with only the indexes that its keys create, and two were added because of measurements (Table 4). Without a secondary index each page of the audit list sorted the whole table. An index on `(created_at, operation_id)` cut a page to about 300 rows, but for an outcome that matches nothing it walked the entire index, so `(outcome, created_at, operation_id)` was added as well.

**Table 4.** Rows read for a first page (up to 51 rows) of the audit list, 500,000 entries.

| Page asked for | No secondary index | `(created_at, operation_id)` | plus `(outcome, created_at, operation_id)` |
|---|---|---|---|
| Rejected requests, 20% of the table | 500,054 rows (103 ms) | 303 rows (0.7 ms) | 102 rows (0.7 ms) |
| Failed requests, of which there are none | not measured | 500,002 rows (389 ms) | 1 row (0.3 ms) |

Checking these numbers exposed another fault. The cursor of later pages was first a row comparison, `(created_at, operation_id) < (?, ?)`. MySQL did not turn it into an index range, and every later page scanned again from the newest row. Written out as $t < t_0 \lor (t = t_0 \land \mathit{id} < \mathit{id}_0)$, the form the manual suggests for fuller index use [8, §10.2.1.22], a thousand pages read about 200 rows each. One old entry is still better found by its key, in 2 rows.

### 4.3 Front end

Without the Firebase SDK the student site's JavaScript fell from 1,444 KB to 890 KB (Table C1), and its first screen gets its data from four same-origin REST requests instead of a Firestore channel. No gain in load time is claimed: the original had already cut its mobile load time (Lighthouse LCP) from 10.85 s to 5.66 s itself, and this project runs only locally.

### 4.4 Limitations

- **No real-time updates.** Firestore pushed changes to open screens. The student site now polls every 30 seconds; a closure took 23 to 27 seconds to show.
- **The boundary between users is in code.** A faulty query in the student server could read or alter another student's row; the column privileges only stop it from reassigning one.
- **Left out.** Real sign-in, hosting, encryption and mail are not built. The student server reads a round's open flag without a lock, so a command that passed the check can commit just after a master closes applications.
- **The measurements.** They use an emulator and synthetic, evenly spread data of estimated size. The person searched for was placed mid-round; a recent applicant is on the original's first page.

## 5. Conclusion and Lessons Learned

The project rebuilt a Firebase service on MySQL with its rules, roles and queries in the database. The tests show the constraints and privileges rejecting what they should, even under simultaneous requests, and the measurements show searching and counting done where the data is stored. The price is the loss of real-time updates and of per-user read rules.

- **Defects appeared around the schema, not in it.** Every defect the review found was in server code, one of them in the code around a constraint. No constraint let a bad row in.
- **A test of the forbidden case caught a wrong setup.** The seed script ran in UTC, not Seoul time; the test "two slots with the same start are rejected" exposed it when the second slot was accepted.
- **Without subscriptions, "when to read again" became a front-end task.** Four of the six defects found in the browser came from removing them.
- **Whoever designs a comparison reads it in their own favour.** Earlier readings said the original silently miscounts above 1,000 registrations (it reports an error), that an index made a page cost 300 rows "however large the table" (only the first page), and twice credited the rebuild with savings the original had already made, once in a draft of this report.

**What could have been done better.** The name search still reads the whole round; a prefix search or a full-text index would let an index help. The race when applications close should be fixed with a locking read, and the data sizes should come from the real service.

## References

1. Google. *Cloud Firestore data model.* firebase.google.com/docs/firestore/data-model
2. Google. *Understand Cloud Firestore billing.* firebase.google.com/docs/firestore/pricing
3. Google. *Securely query data.* firebase.google.com/docs/firestore/security/rules-query
4. M. Kleppmann. *Designing Data-Intensive Applications.* 1st ed., O'Reilly Media, 2017. Chapter 2.
5. P. J. Sadalage and M. Fowler. *NoSQL Distilled.* Addison-Wesley, 2012.
6. Google. *Firebase App Check.* firebase.google.com/docs/app-check
7. Google. *Control access to specific fields.* firebase.google.com/docs/firestore/security/rules-fields
8. Oracle. *MySQL 8.4 Reference Manual.* dev.mysql.com/doc/refman/8.4/en/. Sections cited: 10.2.1.22 Row Constructor Expression Optimization; 10.3.9 Comparison of B-Tree and Hash Indexes; 15.1.15 CREATE INDEX Statement; 15.1.20 CREATE TABLE Statement; 15.1.20.6 CHECK Constraints; 15.1.20.8 CREATE TABLE and Generated Columns; 15.7.1.6 GRANT Statement.

The web pages were read on 23 November 2026. The project was built with an AI coding agent (Claude Code) under the author's direction; separate instances of it made the reviews of Section 4.1.

<div class="page"></div>

## Appendix A. The schema

![Figure A1. All 11 tables with their primary keys and all 15 foreign keys. Most other columns are left out. A line attaches to a table, not to the row it touches; its label names the column.](figures/er-full.png)

**Table A1.** From Firestore documents to tables.

| Firestore (original) | MySQL table | What changes |
|---|---|---|
| `users/{uid}` and the list of console members | `users` | The role (student, admin, master) is one column |
| `settings/reservation`, one document for the current round | `gown_periods` | One row per round, so past rounds keep their settings |
| `slotsByDate`, a nested map inside that document | `gown_slots` | One row per slot |
| `users/{uid}/gown_reservations/*` | `gown_reservations` | Refers to its two slots by foreign key; display strings of the times are no longer stored |
| `settings/mentoring` with its `sessions[]` and `options[]` arrays | `mentoring_events`, `mentoring_sessions`, `mentoring_options` | One row per session and per mentor |
| `users/{uid}/mentoring_registrations/*` | `mentoring_registrations` | Each choice refers to a mentor by foreign key; "no choice" (0) becomes `NULL`; the copied e-mail is dropped |
| `information/announcements`, one document | `announcements`, view `visible_announcements` | One row per announcement; students read the view |
| `information/faq`, likewise | `faqs` | One row per FAQ |
| `adminAuditLogs/{operationId}` | `audit_logs` | The operation ID is the primary key |

**Table A2.** Every column of the 11 tables, in the order of the DDL (`db/init/01-schema.sql`, which also holds the keys, checks and defaults). Columns are `NOT NULL` unless marked.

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

## Appendix B. Rules in server code, and privileges

**Table B1.** Rules the schema cannot hold, and why.

| Rule | Why it is not a constraint |
|---|---|
| Applying, changing and cancelling are allowed only while applications are open and inside the window | Depends on the current time |
| The return time is not before the pickup time | Compares the times of two other rows (the two slots) |
| A disabled slot cannot be chosen | Depends on a column of the referenced row |
| Only a reserved reservation of the current round can be changed | Depends on which round is current |
| Applications to an event can open only when all seven mentors have a name | A condition over seven rows of another table |
| A change is refused if the row changed in the meantime | The schema supplies the `version` column; the server puts `version = ?` into the `WHERE` clause |

**Table B2.** What each database account may do. "All" is `SELECT`, `INSERT`, `UPDATE` and `DELETE`.

| Tables | `gradgown_student` | `gradgown_admin` | `gradgown_master` |
|---|---|---|---|
| Rounds, slots, events, sessions, options | `SELECT` | `SELECT` | all |
| Reservations, registrations | `SELECT`, `INSERT`; `UPDATE` of the columns a student changes | `SELECT` | all |
| `audit_logs` | `SELECT`, `INSERT`; `UPDATE` of the outcome columns | `SELECT` | all |
| `announcements`, `faqs` | none; `SELECT` on the view `visible_announcements` | `SELECT` | all |
| `users` | `SELECT`; `UPDATE` of `last_login_at` | `SELECT` | all |

## Appendix C. Front-end measurements

**Table C1.** JavaScript size of a production build, before and after the Firebase SDK was removed. The admin application also lost screens that are out of scope, so its reduction is not due to the SDK alone.

| Build | First-screen JS | gzip | All JS | gzip |
|---|---|---|---|---|
| Student site, as imported | 1,155.1 KB | 358.3 KB | 1,443.9 KB | 453.0 KB |
| Student site, now | 597.5 KB | 193.6 KB | 889.9 KB | 289.5 KB |
| Admin application, as imported | 1,403.7 KB | 423.2 KB | 1,403.7 KB | 423.2 KB |
| Admin application, now | 712.0 KB | 215.3 KB | 712.0 KB | 215.3 KB |

The complete measurements, with the execution plans, are in `eval/results/` of the repository.

## Appendix D. Screens

All names, student IDs and phone numbers shown are made up.

<div class="screens">

![Screen D1. Student site: a reservation, with the buttons to change and cancel it.](figures/screen-student-me.png)

![Screen D2. Admin application, signed in as a read-only admin: a name search over the whole round.](figures/screen-admin-search.png)

</div>

![Screen D3. Admin application: registrations per mentor and session, from one GROUP BY statement.](figures/screen-admin-counts.png)

## Appendix E. Running it

Docker, JDK 21 and Node 22 are needed.

```sh
docker compose up -d --wait               # MySQL 8.4 on 127.0.0.1:3306; db/init runs on first start
./gradlew :student-server:bootRun         # student server, 127.0.0.1:8080
./gradlew :admin-server:bootRun           # admin server, 127.0.0.1:8081
(cd web && npm ci && npm run dev)         # student site, http://127.0.0.1:5173
(cd admin-web && npm ci && npm run dev)   # admin application, http://127.0.0.1:5174
./gradlew test                            # the 257 tests; starts a MySQL container of its own
```

Sign-in offers the seed accounts: `student01@example.com` to `student05@example.com` on the student site, `admin01@example.com` (read only) and `master01@example.com` on the admin application.
