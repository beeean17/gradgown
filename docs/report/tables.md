# Report tables

The tables of the report, in English because the report is. Each one says where its content comes from; when that source changes, the table must change with it. Numbers are those of 2026-11-19.

Table 1 and Table 3 are the first to move to the appendix if the body runs over six pages ([outline](./outline.md)). They did (2026-11-23): in [report.md](./report.md) Table 1 here is Table A1, Table 2 is Table 1 with its second half as Table B1, Table 3 is Table B2, and Tables 4, 5 and 6 are Tables 2, 3 and 4. The report's cells are shortened to fit; the numbers must stay the same as here.

## Table 1. From Firestore documents to tables

Source: [data-model.md](../decisions/data-model.md), `db/init/01-schema.sql`.

| Firestore (original) | MySQL table | What changes |
|---|---|---|
| `users/{uid}` and the list of console members | `users` | The grade (student, admin, master) is one `role` column |
| `settings/reservation`, one document for the current round | `gown_periods` | One row per round, so past rounds keep their settings |
| `slotsByDate`, a nested map inside that document | `gown_slots` | One row per slot |
| `users/{uid}/gown_reservations/*` | `gown_reservations` | Refers to its rent and return slots by foreign key; the display strings of the times are no longer stored |
| `settings/mentoring` with its `sessions[]` and `options[]` arrays | `mentoring_events`, `mentoring_sessions`, `mentoring_options` | One row per session and per option |
| `users/{uid}/mentoring_registrations/*` | `mentoring_registrations` | Each choice refers to an option by foreign key; "no choice" (0) becomes `NULL`; the copied e-mail is dropped |
| `information/announcements`, one document holding every announcement | `announcements` and the view `visible_announcements` | One row per announcement; students read the view |
| `information/faq`, likewise | `faqs` | One row per FAQ |
| `adminAuditLogs/{operationId}` | `audit_logs` | The operation ID is the primary key |

## Table 2. Rules that moved from code into the schema

Source: [data-model.md](../decisions/data-model.md) ("코드에서 DB 제약으로 옮기는 규칙"), `db/init/01-schema.sql`, `db/src/test/java/gradgown/db/SchemaConstraintTest.java`. The requirement IDs are those of the original service's documents.

| Rule | Checked in the original by | Enforced in MySQL by | A violation is rejected with |
|---|---|---|---|
| One active reservation per student and round (RES-22) | A query inside a Cloud Functions transaction | `UNIQUE (user_id, period_id, reserved_marker)`, where `reserved_marker` is a generated column: 1 while `status = 'reserved'`, else `NULL` | Error 1062 (duplicate key) |
| One active registration per student and event (MNT-22) | The same | The same construction on `mentoring_registrations` | 1062 |
| A reservation's slots belong to its own round | Function code | Composite foreign keys `(rent_slot_id, period_id)` and `(return_slot_id, period_id)` to `gown_slots (id, period_id)` | 1452 (no referenced row) |
| A chosen option belongs to the registration's event | Function code | Composite foreign key `(event_id, option_no)`; a `NULL` choice is not checked | 1452 |
| The two sessions cannot hold the same option (MNT-25) | Function code | `CHECK (first_option_no <> second_option_no)` | 3819 (check constraint) |
| The two sessions cannot both be "no choice" (MNT-25) | Function code | `CHECK (first_option_no IS NOT NULL OR second_option_no IS NOT NULL)` | 3819 |
| A proxy pickup carries the proxy's name and phone | Function code | `CHECK` over `is_proxy`, `proxy_name`, `proxy_phone` | 3819 |
| Grade is 1 to 4; an option number is 1 to 7 | Function code | `CHECK ... BETWEEN` on the registration's grade and on `mentoring_options` | 3819. A registration that names an option outside 1 to 7 fails the foreign key instead (1452) |
| Size is s, m or l | Function code | `ENUM` | 1265 (not a member) |
| A request is handled once (RES-25, MNT-24) | Whether the document `adminAuditLogs/{operationId}` exists | `PRIMARY KEY (operation_id)` on `audit_logs` | 1062 |
| At most one current round, one current event | There is only one settings document | `UNIQUE (current_marker)`, a generated column: 1 when `is_current`, else `NULL` | 1062 |
| A slot, round or user that something refers to cannot be deleted | Not needed: a reservation carried its own copy of the times, so nothing referred to a slot | Foreign keys with the default `RESTRICT` | 1451 (row is referenced) |

The last row is a rule this design created by replacing copies with references; the original had nothing to protect. The `ENUM` on status is likewise not a moved rule: it holds only the two states in this project's scope, where the original has more.

Rules that stayed in server code, because they look at the current time or at another row:

| Rule | Why the schema cannot hold it |
|---|---|
| Applying, changing and cancelling are allowed only while the switch is on and inside the window (RES-21, MNT-21) | Depends on the current time |
| The return time is not before the rent time (RES-13) | Compares the times of two other rows (the two slots) |
| A disabled slot cannot be chosen (RES-14) | Depends on a column of the referenced row |
| Only a reserved reservation of the current round can be changed (RES-23) | Depends on which round is current |
| Applications can open only when all seven options have a name (MNT-51) | A condition over seven rows of another table |
| A change is refused if the row changed in the meantime (RES-24, MNT-23) | The schema only supplies the `version` column. The server puts `version = ?` in the `WHERE` clause of its `UPDATE`; when zero rows change it answers `aborted`. The original compared a string made from `modifiedAt` |

## Table 3. What each database account may do

Source: [db-privileges.md](../decisions/db-privileges.md), `db/init/03-accounts.sql`, `db/src/test/java/gradgown/db/PrivilegeTest.java`.

| Tables | `gradgown_student` | `gradgown_admin` | `gradgown_master` |
|---|---|---|---|
| `users` | `SELECT`; `UPDATE` of `last_login_at` only | `SELECT` | all four |
| `gown_periods`, `gown_slots`, `mentoring_events`, `mentoring_sessions`, `mentoring_options` | `SELECT` | `SELECT` | all four |
| `gown_reservations`, `mentoring_registrations` | `SELECT`, `INSERT`; `UPDATE` of the columns a student changes, not of the owner, the round or event, or the creation columns | `SELECT` | all four |
| `audit_logs` | `SELECT`, `INSERT`; `UPDATE` of the outcome columns and `target_id` only | `SELECT` | all four |
| `announcements` | nothing; `SELECT` on the view `visible_announcements` | `SELECT` | all four |
| `faqs` | nothing | `SELECT` | all four |
| Any `CREATE`, `ALTER`, `DROP` | no | no | no |

"All four" is `SELECT`, `INSERT`, `UPDATE`, `DELETE`. No student statement can delete: cancelling changes a status. The tables are created by root when the container initialises, so none of the three accounts can change the structure.

The table separates roles. It cannot separate one student from another, because every student reaches MySQL through the same account; that boundary is kept by the server, which filters every query on reservations and registrations by the signed-in user.

## Table 4. Tests, by what they exercise

Source: `./gradlew test` on 2026-11-19 (257 tests, all passing; the same commit passed in CI on GitHub), [dynamic.md](../testing/dynamic.md). Every test that touches the database runs against a real MySQL 8.4 container initialised from `db/init`.

| Layer | Tests | What a test does | A representative result |
|---|---|---|---|
| Schema constraints | 42 | Connects as the master account and tries rows that a rule forbids and rows it allows. Four of the 42 check the setup itself (the tables exist, the seed loads, the time zone) | A second reserved reservation for the same student and round is rejected with error 1062; after a cancellation a new one is accepted, any number of times |
| Account privileges | 124 | Connects as each of the three accounts and tries statements the grants allow and statements they do not. For the admin account that is every kind of statement on every table; for the other two, a selection | A student's `DELETE` on reservations is denied (1142); an `UPDATE` of a reservation's `user_id` is denied (1143); an admin's write to any table is denied; the view never returns a hidden announcement |
| Domain rules, no database | 19 | Calls the window, input and time-formatting rules directly | The first and last instant of an application window are outside it |
| Commands and reads, student server | 35 | Starts the real server and drives it over HTTP as signed-in students | Apply, change, cancel, apply again all succeed; another student's reservation ID answers `not-found` and the row is unchanged |
| Simultaneous requests | 4 | Eight signed-in browsers send at the same instant | Of eight applications by one student exactly one succeeds; of eight changes with the same version exactly one succeeds |
| Response shapes | 9 | Compares each response's fields with lists of field names copied by hand from the web's screen types | Times are Seoul-offset ISO strings; IDs and versions are strings; each error the tests provoke is `{ code, message, operationId }` |
| Lists and role boundary, admin server | 23 | Drives the admin server as an admin and as a master | An admin's attempt to close applications is refused by MySQL and answered 403; the same request by a master succeeds |
| Configuration | 1 | Checks that development and tests use the same MySQL image | — |
| Total | 257 | | |

Beyond the automated tests, the servers were checked by a reviewer that had not written them ([dynamic.md](../testing/dynamic.md)). No request got past a constraint or a grant: no duplicate reservation, no invalid choice, no write by an admin, no access to another student's row. The defects that turned up were all in server code: in how it accepts input and handles resources, and once in the logic around a constraint, where the audit row of a command that had committed was overwritten as failed, so that a retry was not recognised as a repeat. The primary key held; the code that reads it was wrong. Two shapes remain outside the error format: Tomcat answers a malformed address with its own HTML page, and `TRACE` and `/error` are not covered.

The measurements were checked the same way ([evaluation.md](../decisions/evaluation.md)). That review found three claims overstated in this project's favour (a fourth, about the first screen's loading, was found on 2026-11-23 when the report was checked; see [evaluation.md](../decisions/evaluation.md)), a paging condition that did not use its index, and a search the audit screen had lost; Tables 5 and 6 are the corrected results.

## Table 5. Where the filtering is done

Source: [`eval/results/actual.md`](../../eval/results/actual.md), [`eval/results/x100.md`](../../eval/results/x100.md), [evaluation.md](../decisions/evaluation.md). The same synthetic data was loaded into MySQL and into a local Firestore emulator. "Read" is documents returned by the query for Firestore and rows read by the storage engine for MySQL. The two stores are not compared by time: the emulator is not the real Firestore, and the MySQL milliseconds are reference values from a container on a development machine. Sizes are approximate and not like for like: Firestore's are its REST responses, MySQL's are the result rows written as JSON, and the audit screen's 200 documents stand against pages of 51 rows. The data sizes are estimates of the service's size, and that size times a hundred.

| Question | Data | Original queries, on the Firestore emulator | This project's SQL, on MySQL |
|---|---|---|---|
| Find one person in a round, placed in the middle of it | 1,000 reservations | Not on the first page of 51. Found after 10 requests and 510 documents (513 KB) | 1 statement returns 1 row (470 B); 1,004 rows read |
| | 100,000 reservations | 1,000 requests, 51,000 documents (50.2 MB) | 1 statement, 1 row; 100,004 rows read (67 ms) |
| Count registrations per option and session | 300 registrations | 300 documents (236 KB), counted in the browser; correct | 1 statement returns 8 rows (457 B); correct; 1,696 rows read |
| | 30,000 registrations | Reads 1,001 documents (790 KB) and reports an error: above 1,000 it refuses | 1 statement, 8 rows; correct; 168,012 rows read (38 ms) |
| Find an old rejected request in the audit log | 5,000 rows | Not among the newest 200 documents (274 KB), which is all this screen reads | Paging through the rejected rows: 10 pages, 1,028 rows read. By request ID, if it is known: 1 statement, 2 rows read |
| | 500,000 rows | The same | Paging: 1,000 pages, 206,222 rows read. By request ID: the same 2 rows |
| Announcements sent to a student | 30, of which 5 hidden | One document (34 KB) that includes the 5 hidden ones | The 25 visible rows (22 KB) |

What the table shows is where the work is done, not which store is faster. The original screens say that they search "the current page" and "the latest 200", so they are not wrong within their limits, and the original has ways around them that the table does not measure: the whole list can be exported as a spreadsheet, and a separate screen finds a request by its ID in the server logs of the last 24 hours (corrected 2026-11-23: an old request cannot be found there either). Someone who applied recently is on its first page. MySQL does not read less: the name search is `LIKE '%…%'` and reads every reservation of the round, and the count reads every registration more than once. What shrinks is what travels to the browser and how many round trips it takes. Finding an old audit row by paging costs MySQL page after page as well; what finds it at once is the key. The count is also only one question: the admin screen that shows it fetches the whole list of registrations too, as the original does, with one request more. At the size the service is thought to have (a few hundred registrations) both sides answer correctly.

## Table 6. Rows read for one page of the audit log, by index

Source: [`eval/results/x100.md`](../../eval/results/x100.md), 500,000 audit log rows, of which one in five is a rejected request and none is a failed one. A page is the newest 51 matching rows.

| Page asked for | No secondary index | `(created_at, operation_id)` | plus `(outcome, created_at, operation_id)` |
|---|---|---|---|
| Rejected requests, 20% of the table | 500,054 rows (103 ms) | 303 rows (0.7 ms) | 102 rows (0.7 ms) |
| Failed requests, of which there are none | not measured | 500,002 rows (389 ms) | 1 row (0.3 ms) |

Both indexes are in the schema. They were added because of these measurements, not before: the first after seeing every page sort the whole table, the second after seeing a filter that matches little walk the whole of the first index. Checking the measurement then showed that a cursor written as a row comparison, `(created_at, operation_id) < (?, ?)`, is not turned into an index range by MySQL, so each later page scanned again from the newest row. Written out as "earlier, or the same instant and a smaller ID", a thousand pages read about 300 rows each with the first index alone (306,995 in all) and about 200 with both (206,222). The synthetic data has exactly one rejected row in five, which is why these numbers are so regular.
