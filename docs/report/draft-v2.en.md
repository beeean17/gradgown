<!--
English translation of draft-v2.md, updated 2026-12-02 (lecture framing and cuts). The Korean file is the source: change it first, then this one.
Open items carried over from the Korean draft (see its handoff notes):
- Author name and student ID.
- Reference 1 (the course's lecture slides): the semester is not written yet.
- Section 2: the year of the rental counts (written as 2026) is unconfirmed.
- Section 5: "backups, monitoring and schema changes" are Claude's examples of the author's "infrastructure tools", and the sentence "Designing the measurements before checking the real size was a mistake" is Claude's judgement. Both await the author's confirmation.
-->

# From Firestore Documents to a Relational Schema: Data, Rules, and Roles of a Graduation Service

(Author name, student ID)

> **Abstract.** `grad42` is a graduation service that I built and have run on Firebase; it handles gown rentals and applications for an alumni mentoring event. To fit Firestore's per-document billing and write limits, I scattered its data under each user and packed other data into single documents, and that choice cost me jobs that must walk every user, rules that live only in function code, and roles spread across three places. In this project I redesigned the data of both workflows as eleven MySQL 8.4 tables that follow the shape of the data, and put the rules into the schema as `UNIQUE`, foreign key and `CHECK` constraints and the three roles as three MySQL accounts with different privileges. 257 automated tests, run against a real MySQL server, confirm that the constraints and privileges hold, including under concurrent requests. On synthetic data at the service's real size, collecting every reservation with its owner went from 615 Firestore requests to one SQL statement, and hidden announcements no longer reach the browser. The gain, however, is not that the database reads less but lies in structure and integrity, and it costs real-time updates and leaves the boundary between students to server code.

## 1. Introduction

NoSQL document databases such as Cloud Firestore are built for data that is very large and grows fast. In exchange for very high scalability, such stores give up SQL and part of what a database does, and leave query processing to the application [1]. Firebase adds authentication and a serverless runtime on top, so that a service with few operators can start quickly without running a server. Firestore, however, stores data per document, bills per document and grants access per document. Reads are billed for the documents read to satisfy a query, and at least once even for a query that returns nothing [2]; read access is granted to a whole document at once [3], and writing to one document too often causes contention, higher latency or errors [4]. When the data is small and relational, with records that refer to one another, the benefit of scalability goes unused and only the structure is bent to follow billing and limits. The cost of such a structure shows up when finding data, when enforcing rules and when separating roles. This report redesigns the data of one live service as a relational schema and examines what changes, and what is lost, when a structure bent to fit the store is returned to the shape of its data.

`grad42` is a web service that handles gown rental reservations and applications for an alumni mentoring event (St:talk) for the graduation preparation committee; I built it and have run it on Firebase. Running it, I met these costs firsthand.

- **P1 The structure follows billing and limits.** Announcements and FAQs were each packed into a single document as a map, so that opening a screen costs one read. This was a choice to stay within the free daily read quota. Reservations and St:talk applications, on the other hand, are written by many students at once and could not share one document, so they were split into subcollections under each user document (`users/{uid}/gown_reservations/{id}`). Neither criterion has anything to do with the shape of the data: users, rounds and applications.
- **P2 Finding something means reading everything (performance, cost).** Because applications are scattered across users, any job over all users must follow the user documents one by one. The function that archives a round's reservations, for example, lists the user documents and then reads, for each user in turn, the user document and the reservation collection under it. With 306 members that is more than 600 requests, and even the empty query of a user with no reservation is billed as a read [2]. During development I came close to exceeding the free quota of 50,000 reads a day [2]. The admin's reservation search works only within the page it has received (51 entries), so once the applications exceed one page, students outside it cannot be found.
- **P3 Rules exist only in code (integrity).** Rules such as "one active reservation per student per round", "a slot belongs to its round" and "the two sessions have different mentors" are checked by Cloud Functions, which query inside a transaction. Firestore supports transactions, but it has no way to declare uniqueness or references across documents as constraints. So if a function has a bug, nothing stops bad data.
- **P4 Permissions are spread across several places.** Adding a single role, a read-only admin, meant changing the check in the security rules, a document listing the registered admins, and the permission table in Cloud Functions, and keeping them in step by hand; implementing it took a long time. And since read access covers a whole document [3], the hidden announcements packed into one document in P1 reach the browser of every visitor, signed in or not, and the student web filters them out after receiving them.

This work is not research proposing a new technique; it is the migration of a live service. The baseline to compare against is therefore not other studies but the existing approach of the same service: `grad42` as it runs on Firebase. The new version takes `grad42`'s two web apps and business rules and replaces the backend (the admin web loses its out-of-scope screens), so the two approaches can be compared directly by giving them the same data and the same tasks (Section 4).

As covered in the course, NoSQL stores and relational databases trade scalability against database features [1]. With 306 members and 90 gown rental applications a year, this service does not need that scalability. I therefore choose the relational side and check that choice by measuring both on the same data.

In this work I take `grad42`'s two React web apps (student and admin), replace the code that called Firebase with calls to new server APIs (removing out-of-scope screens from the admin web), and replace the Firebase backend with MySQL 8.4 and two Spring Boot servers. Each of the four problems is met with a database feature. For P1, I design an eleven-table schema in which users, rounds, slots and applications are separate tables joined by foreign keys. For P2, search, paging and counting move into SQL on the server, which returns only the matching rows. For P3, the rules that DDL can express become `UNIQUE`, foreign key and `CHECK` constraints, so that a bug in server code cannot store a bad row. For P4, the three roles (student, admin and master) become three MySQL accounts with different table- and column-level privileges, and students read only a view that filters out hidden announcements.

In the evaluation, 257 automated tests run against a real MySQL server confirm that the constraints and privileges hold, including under concurrent requests (as of 23 November 2026). I also ran the original Firestore queries and the new SQL on synthetic data at the service's real size. Collecting every reservation with its owner went from 615 Firestore requests to one SQL statement. MySQL does not read less, however; what shrinks is the requests and data that travel.

The contributions of this work are as follows.

1. *Analysis.* I identified where `grad42`'s structure was shaped by Firestore's billing and write limits, surveyed where the two web apps touch Firebase and which rules lived only in Cloud Functions code, and divided those rules into ones that can become table constraints and ones that must stay in server code.
2. *Design and implementation.* I built an eleven-table schema using `UNIQUE`, foreign key and `CHECK` constraints, three database accounts with different privileges and one view, and two Spring Boot servers, and connected them to the original web apps.
3. *Evaluation.* I tested that the constraints and privileges hold under normal, concurrent and malformed requests, and compared the number of requests, the amount read and the response size of the two approaches on the same data.
4. *Limitations.* I recorded what was lost by leaving Firebase: changes no longer appear on screen immediately (the page re-reads every 30 seconds), and the read boundary between students is kept by server code rather than by the database.

Section 2 describes how `grad42` runs on Firebase and why I moved it. Section 3 presents the design and implementation of the schema, the account privileges and the servers. Section 4 presents the results of the tests and the comparative measurements and analyzes why they came out as they did. Section 5 concludes.

## 2. Background and Motivation

**The service.** `grad42` is a web service that also serves as the homepage of the 42nd Graduation Preparation Committee of Seoul National University of Science and Technology; I built and ran it alone. It has no official name, and this report calls it `grad42` after its repository. It handles two tasks for graduating students. In *gown rental*, a student picks a pickup slot, a return slot and a gown size for the current round. *St:talk* is an alumni mentoring event in which a student picks one mentor for each of two sessions. The two tasks share a shape: a *round* (or event), the *options* to choose from (slots or mentors), and students' *applications*. There are three roles: student, admin who can only view, and master who can change everything. The service has 306 members. From February to November 2026 there were 90 gown rental applications in all, the most (50) in February. St:talk had 58 applicants in the first semester and 37 in the second.

**The structure on Firebase.** All state lives in Cloud Firestore, Firebase's NoSQL document database. Applications sit in subcollections under the user document `users/{uid}`, one document per application. Each task has one settings document for its current round, which stores slots as a nested map and mentors as an array. Announcements and FAQs are each one document with one map entry per item, and the audit log gets one document per operator command. Why the data is divided this way is explained in P1 of Section 1.

Writes and reads are controlled in different places. Apart from their own profile, browsers never write to Firestore directly. Writes are done in transactions by three callable Cloud Functions (student reservations, student St:talk, operator commands) after checking. Reads are governed by Firestore security rules: a student reads only their own subcollections, and settings and announcements can be read by anyone, signed in or not. Operator roles are split across three places. The master account is written into both the security rules and the function code, and read-only admins are listed in a document of registered admins (`settings_private/console_members`). The security rules consult that list when granting reads, and the permission table in the function code consults it separately when refusing writes.

**Motivation.** I plan to run this service again next year and to move its backend to a relational database by then. In this project I built and tested the database part of that move locally. As a coursework prototype, it uses only synthetic data and leaves out production features unrelated to the database (Google sign-in, encryption, email, rate limiting). Sign-in is replaced by choosing one of a set of prepared test accounts. Authentication is common to both approaches and is not a database problem; adding real sign-in (OAuth) would not change how the server takes the user ID from the session.

**The first screen.** While running the service I found its first screen heavy. The student web could request data only after downloading and running JavaScript that included the Firestore SDK. With the database behind a server, the browser needs only plain HTTP requests and no SDK.

## 3. Design and Implementation

### 3.1 Overall architecture

The goal of this design is to return the structure, bent to fit Firestore's billing and limits, to the shape of the data, and to have the database keep the rules and permissions that code used to keep. To that end I set four directions.

First, the screens and business rules do not change. Only where the data lives and what guards it should change, so that the result can be compared directly with the existing approach. Second, rules that DDL can express go into the database. A rule that can be decided from a row's values alone, such as "one active reservation per round", becomes a constraint, while a check whose answer depends on the current time, such as the application window, stays in the server. Third, boundaries come in two layers. The boundary between roles (student, admin, master) is kept by database accounts with different privileges. The boundary between students within the same role is kept by the server, which filters every query by the user ID taken from the session. In Firestore the browser connected to the database directly, so the database had to hold per-user rules; once a server sits in between, this boundary moves to the server, as in an ordinary web service. Fourth, DDL is written by hand and the key queries appear in the code as plain SQL, because a schema generated by a framework hides where the constraints are.

Figure 1 shows the result. The two web apps send REST requests to their own servers; the student server connects to MySQL only as the student account, and the admin server connects as the account matching the signed-in user's role.

![Figure 1. Architecture. Database accounts keep the boundary between roles. The student server connects only as gradgown_student, and the admin server picks gradgown_admin or gradgown_master for each request by the signed-in user's role.](figures/architecture.png)

### 3.2 Design

#### 3.2.1 Data model (P1)

Applications that were scattered under user documents in Firestore became tables of their own, and whatever sat inside a document as a nested map or array was split into one row per item. The result is eleven tables and one view: users, rounds, slots and reservations for gown rental; events, sessions, mentors and applications for St:talk; and announcements, FAQs and the audit log (Table A1 maps documents to tables). The role becomes the single `role` column of `users`, and round settings get one row per round, so past rounds keep theirs. A reservation refers by foreign key to its user, its round, and its pickup and return slots, instead of carrying copies of the slot times as display strings as the original did. Figure 2 shows the five tables of gown rental.

![Figure 2. Core gown-rental tables with their keys and constraint columns. Solid lines are foreign keys; the dashed line is an ID reference without a foreign key, so that audit records survive when their target is deleted. All eleven tables are in Figure A1 in the appendix.](figures/er-gown-compact.png)

In this structure, the criteria that shaped the Firestore structure no longer apply. Reads are not billed per document, so there is no reason to pack announcements into one document; and simultaneous applications from many students go to different rows, so there is no reason to split applications by user. A job over all users becomes a single join of `gown_reservations` and `users`.

#### 3.2.2 Constraints (P3)

Of the rules that function code used to check, every one that can be decided from a row's values alone moved into the schema. Table 1 shows representative ones.

**Table 1.** Rules moved from code into the schema (representative). All twelve are in Table A2 in the appendix.

| Rule | Checked in the original by | Enforced in MySQL by | A violation fails with |
|---|---|---|---|
| One active reservation per student per round | A query inside a function's transaction | `UNIQUE (user_id, period_id, reserved_marker)` | Error 1062 |
| A reservation's two slots belong to its own round | Function code | Composite foreign keys `(rent_slot_id, period_id)`, `(return_slot_id, period_id)` | 1452 |
| The two sessions cannot have the same mentor | Function code | `CHECK (first_option_no <> second_option_no)` | 3819 |
| A proxy pickup carries the proxy's name and phone | Function code | `CHECK` over `is_proxy`, `proxy_name`, `proxy_phone` | 3819 |
| A request is handled only once | Whether the audit log document exists | `PRIMARY KEY (operation_id)` on `audit_logs` | 1062 |
| A slot, round or user that something refers to cannot be deleted | Not needed (a reservation carried its own copy of the times) | Foreign keys with the default `RESTRICT` | 1451 |

Two of these were built around MySQL's features. First, "one active reservation" must not count cancelled reservations, but MySQL has no partial (conditional) index. So I added a generated column, `reserved_marker`, which is 1 when `status` is `reserved` and `NULL` otherwise, and put it in the `UNIQUE` key. Because a `UNIQUE` key allows duplicate `NULL`s, any number of cancelled reservations can remain while no two active ones can exist. Second, to keep "a slot belongs to its round", I gave `gown_slots` a unique key on `(id, period_id)` and made a reservation refer to both columns together. A reservation that picks a slot from another round then has no row to refer to and is rejected.

Rules whose answer depends on time stayed in the server: whether a request falls within the application window, whether the return time is after the pickup time (a comparison of two other rows), and whether the chosen slot is disabled (a column of the referenced row). For concurrent edits to the same reservation, the schema supplies only a `version` column, and the server guards them by putting `version = ?` in the `WHERE` clause of its `UPDATE`.

#### 3.2.3 Privileges (P4)

The roles that were split across three places in the original are gathered into three MySQL accounts and their `GRANT`s (Table 2). A read-only admin is now just one account with `SELECT` on every table. The student account cannot delete reservations (cancelling changes a status), and column-level privileges keep it from changing a reservation's owner or round. It cannot read the announcements table, only the view `visible_announcements`, which filters out hidden announcements. None of the three accounts can change the structure of the tables.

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

This table separates roles, but it cannot separate one student from another, because every student connects through the same account. As Section 3.1 said, the server keeps that boundary; Section 3.4 returns to it.

### 3.3 Implementation

Both servers connect to MySQL through Spring's `JdbcClient`, and the SQL sits in the repository classes as plain strings. The student server connects with the single account `gradgown_student`; the admin server holds connection pools for two accounts, `gradgown_admin` and `gradgown_master`. This section shows two pieces of the code that talks to the database, chosen because they answer the problems of the introduction directly.

#### 3.3.1 Applying for a reservation: insert without checking first (P3)

Before writing a reservation, the original function queried, inside a transaction, whether the student already had an active reservation. This implementation does not query; it goes straight to `INSERT` (Code 1). If an active reservation already exists, the `UNIQUE` key of Section 3.2.2 rejects the row with error 1062, and the service turns that error into an "already reserved" response. The database keeps the rule; the server only passes its verdict to the user. Because the `UNIQUE` key accepts only one row even when the same student applies several times at once, the server need not guard against another request slipping in between a check and a write (Section 4.1).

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

`MySqlError.is` walks back through the exceptions Spring has wrapped and takes the MySQL error number from JDBC's `SQLException`. (The message string means "You already have a reservation in the current round.") Time-dependent checks such as the application window are done by the server before the `INSERT`, and edits and cancellations use `UPDATE ... WHERE id = ? AND user_id = ? AND version = ?`. If no row changes, the reservation belongs to someone else or another request changed it in the meantime.

#### 3.3.2 Admin search: search the whole round and return only the matches (P2)

The original admin screen received 51 entries and searched within them. This implementation puts the search term into the SQL `WHERE` clause, searches the whole round, and returns only the rows found (Code 2). Pages are turned not with `OFFSET` but by the last reservation ID seen (`r.id < :cursor`), and one extra row is read (`size + 1`) to know whether a next page exists. `%` and `_` in the search term are escaped so that they are not taken as wildcards.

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

A substring search (`LIKE '%…%'`) cannot use an index on name or phone, so MySQL compares the term against reservations one by one. In the execution plan at the real size, it scanned the primary key in reverse and filtered by round and search term together. The amount read therefore equals the number of reservations (Section 4.2); what shrinks is the amount sent to the browser.

### 3.4 Drawbacks and robustness

This design has two drawbacks that Firebase did not. First, changes no longer appear on screen immediately. Firestore pushed changed documents to open screens, but the student web now re-reads every 30 seconds, so when an admin closes applications, an open screen shows it up to 30 seconds late. Still, application windows open and close on the scale of days, and even when the screen lags, the server re-checks whether applications are open and within the window before the `INSERT` and refuses a late application, so no invalid reservation is stored. Second, the boundary between students is kept by server code, not by the database. If one query on reservations or applications leaves out the `user_id` condition, another student's rows become visible. I reduced this risk in two ways: column-level privileges keep even the server from changing a reservation's owner, and server tests check that requests to edit or cancel another student's reservation fail and that "my reservations" lists only one's own (Section 4.1).

Robustness rests on the database. When the same student applies several times at once, the `UNIQUE` key accepts only one; when a network problem makes the same request arrive again, it is handled only once because the request ID is the primary key of the audit log. Even if server code has a bug, writes that cross a role boundary (a student deleting, an admin changing data) are refused by MySQL because of the account privileges. One gap remains: an application that arrives at almost the same moment applications are closed can be stored just after closing, because the server reads the open flag without a lock.

## 4. Evaluation

The evaluation asks two questions: do the rules and privileges moved into the database actually hold (Section 4.1), and what changes compared with the existing approach when doing the same work (Sections 4.2 and 4.3)? Screens of the two servers and two web apps running are in Appendix B.

### 4.1 Do the constraints and privileges hold? (P3, P4)

All 257 automated tests pass (run on 23 November 2026; Table 3). Every test that uses the database runs on a real MySQL 8.4.13 container initialized by the scripts in `db/init`, never on a substitute database. Schema tests check both that forbidden rows are rejected and that allowed rows go in, and privilege tests connect directly as each account and check what it is allowed and refused.

**Table 3.** The automated tests.

| Kind | Tests | Representative check |
|---|---|---|
| Schema constraints | 42 | A second active reservation fails with 1062; a new one after cancelling goes in |
| Account privileges | 124 | A student's `DELETE` (1142), a student's change of `user_id` (1143) and any admin write are refused |
| Business rules (no database) | 19 | Requests outside, or exactly on, the boundaries of the application window are refused |
| Student server HTTP | 35 | Editing with another student's reservation ID returns `not-found` and leaves the row unchanged |
| Concurrent requests | 4 | Of eight simultaneous applications from one student, exactly one succeeds |
| Admin server HTTP | 23 | An admin closing applications gets MySQL's 1142 as HTTP 403; a master succeeds |
| API contract and configuration | 10 | JSON response fields match the web apps' types |

Code 3 is the output of running statements directly in the `mysql` client on the seed data, where student 1 already holds a reservation in round 2027-02. Inserting another reservation in the same round as the master account is refused by the `UNIQUE` key, and trying to close applications as the admin account is refused by the privileges. Both are the database's own answers, with no server code involved.

**Code 3.** Output on the seed data (`gradgown_master`, then `gradgown_admin`).

```text
mysql> INSERT INTO gown_reservations (user_id, period_id, /* ... */) VALUES (1, '2027-02', /* ... */);
ERROR 1062 (23000) at line 1: Duplicate entry '1-2027-02-1' for key 'gown_reservations.uq_gown_reservations_active'
mysql> UPDATE gown_periods SET is_open = FALSE WHERE id = '2027-02';
ERROR 1142 (42000) at line 1: UPDATE command denied to user 'gradgown_admin'@'127.0.0.1' for table 'gown_periods'
```

The concurrency test checks the design of Section 3.3.1 directly. The original prevented duplicates by querying before writing; here eight applications race without any check by the server, and the `UNIQUE` key accepts exactly one.

### 4.2 Comparison with the existing approach at the real size (P1, P2)

**Method.** I loaded identical synthetic data at the service's real size (306 members, 50 reservations in a round, 58 St:talk applications, 18 announcements) into MySQL 8.4 and a local Firestore emulator, and ran `grad42`'s queries and this project's SQL on each. On the Firestore side I counted documents returned; on the MySQL side, rows read by the storage engine. Since an emulator is not production Firestore, times are not compared; only structure is.

**Table 4.** What the same work costs at the real size. Response sizes are approximate. *Counted as one read per document returned plus one per query that returned nothing [2]; counting the user-listing request as one read per document is an assumption the pricing page does not state.

| Task | `grad42` (Firestore emulator) | This project (MySQL 8.4) |
|---|---|---|
| Collect every reservation with its owner (archive) | 615 requests, 662 documents (918 billed reads, as counted*), 291.4 KB | 1 SQL statement, 50 rows (19.0 KB), 102 rows read |
| Find one student in a round | 1 request; 50 documents (50.2 KB) received and searched in the browser | 1 SQL statement, 1 row (454 B), 55 rows read |
| Count St:talk applicants per mentor and session | 58 documents (45.6 KB) received and counted in the browser | 1 SQL statement, 8 rows (443 B), 344 rows read |
| Announcements sent to a student | 1 document (20.2 KB), including 3 hidden announcements | 15 rows (13.3 KB), 0 hidden |

**Why the results look like this.** The difference comes from where the filtering happens. For archiving, `grad42`'s applications are scattered by user, so it follows the 306 user documents one by one, sending a document read and a subcollection query in turn for each. Only 50 users have a reservation, yet the empty queries of the other 256 are billed once each. In MySQL the reservations are in one table, so one join suffices. For finding a student and counting applicants, `grad42` sends every document of the round to the browser to be filtered or counted in JavaScript, while MySQL filters on the server and returns only the answer. For announcements, read access is per document, so the hidden ones are sent too; in MySQL the view filters them out.

Table 4 does not mean that MySQL reads less. A substring search cannot use an index, so it scans every reservation of the round (55 rows), and counting reads the applications twice and then a temporary table (344 rows). What shrinks is not the amount read inside the database but the requests and data exchanged with the browser, and the per-document read billing. At the real size, `grad42` too always found the student, because a round's reservations fit on one page, and its counts were correct. In addition, removing the Firebase SDK cut the student web's first-screen JavaScript from 1,155 KB to 598 KB.

### 4.3 At larger sizes

I also ran the same measurements at two sizes larger than the real one (1,000 and 100,000 reservations in a round). Once reservations exceed one page (50), `grad42`'s search looks only within the page it has received, so finding a student in the middle took 10 page requests at 1,000 reservations and 1,000 requests (51,000 documents, 50.2 MB) at 100,000. MySQL returned one row in one SQL statement at both sizes. On the MySQL side, I added indexes to the audit log after reading the execution plans. Finding the first page of rejected requests among 500,000 entries read 500,054 rows without a secondary index, 303 rows with an index on `(created_at, operation_id)`, and 102 rows after adding `(outcome, created_at, operation_id)`; a search for an outcome with no entries went from 500,002 rows to 1.

## 5. Conclusion

This project redesigned `grad42`'s data, which Firestore's billing and limits had scattered and packed, as eleven MySQL 8.4 tables, and put the rules of the function code into the schema as constraints and the roles spread across three places as the `GRANT`s of three accounts. In exchange, changes no longer appear on screen immediately, and the boundary between students is kept by server code.

**Findings.** First, what decided the structure of the data was not its shape but the store's billing and limits. While running the service it was a choice to stay within the free read quota, but that choice created costs in finding, in rules and in permissions. Second, I first estimated 1,000 reservations per round, but in reality there were 50 even in the busiest month. At the real size the performance difference was small, and the gain of the move lay in structure and integrity. The trade NoSQL makes, giving up database features for scalability [1], left only its cost at this size. Designing the measurements before checking the real size was a mistake. Third, I expected a server-side search to find rows quickly through an index, but the execution plan showed that a substring search cannot use one and scans every reservation of the round. What shrank was not the amount the database reads but the amount sent to the browser. Fourth, after all the tests I wrote had passed, a check by someone other than the test writer still found more defects. All of them were in Java code, not in the database; the rules declared in the database were never bypassed.

**What I would do better.** I would start with a relational database from the beginning. Had I chosen a cloud server that offers a relational database instead of Firestore, there would have been no need to bend the structure to the store, since the data was relational from the start, and I could have used the many infrastructure tools that come with relational databases, such as backups, monitoring and schema changes. Firebase suited a quick start, but it never fit this service's data.

## References

1. BigData and HPC Lab, Seoul National University of Science and Technology. Database lecture slides, week 13, "Chapter 9. BigData and Distributed Database".
2. Google. *Understand Cloud Firestore billing.* firebase.google.com/docs/firestore/pricing
3. Google. *Control access to specific fields.* firebase.google.com/docs/firestore/security/rules-fields
4. Google. *Best practices for Cloud Firestore*, "Updates to a single document". firebase.google.com/docs/firestore/best-practices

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

**Table A2.** All rules moved from code into the schema. Error numbers are MySQL's.

| Rule | Checked in the original by | Enforced in MySQL by | A violation fails with |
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
