# Report figures

Sources of the figures in the report, written in English because the report is. [`render-figures.py`](./render-figures.py) turns each block below into `figures/<name>.svg` and `figures/<name>.png`: it serves a page on 127.0.0.1 that draws the blocks with Mermaid in whatever browser opens it and sends the drawings back. Edit the block, then render again.

**Not rendered yet (2026-11-20).** The blocks have been checked against the schema and the grants, but not drawn: nobody has seen whether Mermaid accepts them or whether the labels fit, and the page that the script serves has not been run in a browser either.

The diagrams are drawn from `db/init/01-schema.sql` and `db/init/03-accounts.sql`. If the schema or the grants change, these must change with them.

## Figure 1. Architecture

Two web apps, two servers, three database accounts, one database. Which account a request runs on is the role boundary: the student server only ever has the student account, and the admin server picks the read-only or the master account by who is signed in.

<!-- figure: architecture -->
```mermaid
flowchart LR
  subgraph B["Browser"]
    direction TB
    SW["Student web<br/>React, taken from grad42"]
    AW["Admin app<br/>React, taken from grad42"]
  end
  subgraph S["Spring Boot servers: hand-written SQL over JDBC"]
    direction TB
    SS["Student server :8080<br/>every query on reservations<br/>filters by the signed-in user"]
    AS["Admin server :8081<br/>picks the account by the<br/>role of the signed-in user"]
  end
  subgraph M["MySQL 8.4: one database, three accounts"]
    direction TB
    ST["gradgown_student<br/>SELECT on the schedule<br/>INSERT, column-level UPDATE on reservations<br/>announcements through a view only<br/>no DELETE"]
    AD["gradgown_admin<br/>SELECT only"]
    MA["gradgown_master<br/>SELECT, INSERT, UPDATE, DELETE<br/>no DDL"]
    DB[("11 tables<br/>1 view")]
  end
  SW -- "REST /api<br/>session cookie" --> SS
  AW -- "REST /api<br/>its own session cookie" --> AS
  SS --> ST
  AS -- "admin signed in" --> AD
  AS -- "master signed in" --> MA
  ST --> DB
  AD --> DB
  MA --> DB
```

## Figure 2. ER diagram of the gown rental

The part of the schema the report walks through. A reservation refers to its two slots by `(slot id, period_id)`, so both slots must belong to the reservation's own period. `reserved_marker` is a generated column, 1 while the status is `reserved` and NULL otherwise; the UNIQUE key on `(user_id, period_id, reserved_marker)` allows one reserved reservation per user and period and any number of cancelled ones. The dashed line is a reference without a foreign key: the audit log must outlive the row it points at. Solid and dashed here mean "foreign key" and "no foreign key", not Mermaid's identifying and non-identifying relationships.

<!-- figure: er-gown -->
```mermaid
erDiagram
  users ||--o{ gown_reservations : "user_id"
  gown_periods ||--o{ gown_slots : "period_id"
  gown_periods ||--o{ gown_reservations : "period_id"
  gown_slots ||--o{ gown_reservations : "rent (slot id, period_id)"
  gown_slots ||--o{ gown_reservations : "return (slot id, period_id)"
  users ||--o{ audit_logs : "actor_id"
  gown_reservations |o..o{ audit_logs : "target_id, no FK"

  users {
    bigint id PK
    varchar email UK
    enum role "student, admin, master"
    timestamp last_login_at
  }
  gown_periods {
    char(7) id PK "YYYY-MM"
    boolean is_open
    timestamp apply_starts_at
    timestamp apply_ends_at
    timestamp edit_starts_at
    timestamp edit_ends_at
    boolean is_current
    tinyint current_marker UK "generated: 1 or NULL"
  }
  gown_slots {
    bigint id PK
    char(7) period_id FK
    timestamp starts_at "UNIQUE with period_id"
    timestamp ends_at
    boolean enabled
  }
  gown_reservations {
    bigint id PK
    bigint user_id FK
    char(7) period_id FK
    bigint rent_slot_id FK
    bigint return_slot_id FK
    enum status "reserved, cancelled"
    varchar name
    varchar student_id
    enum size "s, m, l"
    boolean is_proxy "CHECK with proxy_name, proxy_phone"
    int version "optimistic lock"
    tinyint reserved_marker "generated: 1 or NULL"
  }
  audit_logs {
    varchar operation_id PK "chosen by the client"
    varchar action
    bigint actor_id FK
    bigint target_id
    enum outcome "received, succeeded, rejected, failed"
    timestamp created_at
  }
```

## Figure A1. ER diagram of the whole schema

For the appendix: all eleven tables with their primary keys and all fifteen foreign keys. Most other columns are left out, and of the unique keys only the ones on a single column are marked; the composite ones (a slot's `(period_id, starts_at)`, the one-active-application keys on `(user_id, period_id or event_id, reserved_marker)`) are in the DDL. The two services have the same shape, round → unit of choice → application, and share users and the audit log.

<!-- figure: er-full -->
```mermaid
erDiagram
  users ||--o{ gown_reservations : "user_id"
  users ||--o{ gown_reservations : "created_by"
  gown_periods ||--o{ gown_slots : "period_id"
  gown_periods ||--o{ gown_reservations : "period_id"
  gown_slots ||--o{ gown_reservations : "rent"
  gown_slots ||--o{ gown_reservations : "return"

  users ||--o{ mentoring_registrations : "user_id"
  users ||--o{ mentoring_registrations : "created_by"
  mentoring_events ||--o{ mentoring_sessions : "event_id"
  mentoring_events ||--o{ mentoring_options : "event_id"
  mentoring_events ||--o{ mentoring_registrations : "event_id"
  mentoring_options |o--o{ mentoring_registrations : "first choice, nullable"
  mentoring_options |o--o{ mentoring_registrations : "second choice, nullable"

  users ||--o{ announcements : "author_id"
  users ||--o{ audit_logs : "actor_id"

  users {
    bigint id PK
    varchar email UK
    enum role
  }
  gown_periods {
    char(7) id PK
    tinyint current_marker UK
  }
  gown_slots {
    bigint id PK
    char(7) period_id FK
    timestamp starts_at
  }
  gown_reservations {
    bigint id PK
    bigint user_id FK
    char(7) period_id FK
    bigint rent_slot_id FK
    bigint return_slot_id FK
    bigint created_by FK
    enum status
    tinyint reserved_marker
  }
  mentoring_events {
    char(7) id PK
    tinyint current_marker UK
    json notes
  }
  mentoring_sessions {
    char(7) event_id PK, FK
    tinyint session_no PK "1 or 2"
  }
  mentoring_options {
    char(7) event_id PK, FK
    tinyint option_no PK "1 to 7"
    varchar name
  }
  mentoring_registrations {
    bigint id PK
    bigint user_id FK
    char(7) event_id FK
    tinyint first_option_no FK "NULL: no choice"
    tinyint second_option_no FK "NULL: no choice"
    bigint created_by FK
    enum status
    tinyint reserved_marker
  }
  announcements {
    bigint id PK
    bigint author_id FK
    boolean is_visible
  }
  faqs {
    bigint id PK
    json tags
  }
  audit_logs {
    varchar operation_id PK
    bigint actor_id FK
    bigint target_id
    enum outcome
  }
```
