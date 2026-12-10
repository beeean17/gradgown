# Report figures

Sources of the figures in the report, written in English because the report is. [`render-figures.py`](./render-figures.py) turns each block below into `figures/<name>.svg` and `figures/<name>.png`: it serves a page on 127.0.0.1 that draws the blocks with Mermaid in whatever browser opens it and sends the drawings back. Edit the block, then render again.

The diagrams are drawn from `db/init/01-schema.sql` and `db/init/03-accounts.sql`. If the schema or the grants change, these must change with them.

## The report no longer uses these drawings (2026-12-10)

Since 2026-12-10 the report uses three drawings made by [`draw-figures.py`](./draw-figures.py) instead: `figures/architecture-drawn.svg`, `figures/er-gown-drawn.svg` and `figures/er-full-drawn.svg`. The Mermaid sources below and their images are kept, but nothing refers to them.

```sh
python3 docs/report/draw-figures.py
```

- The layout is written in the script, at one unit per point of the report's text width (504 pt), so the font sizes in it are print sizes. Column names are 6.8 pt in Figure 2 and 6 pt in Figure A1.
- The two ER diagrams read `db/init/01-schema.sql`: columns, types, keys and foreign keys come from the DDL. The script stops if a table, a `CHECK` or a foreign key of the DDL is not placed. The short wording of each `CHECK` (`CHECK_TEXT`) and the text in the architecture figure are written by hand and must be changed with the schema and the grants.
- A line ends on the row it stands for: a single-column foreign key on its column, a composite key on its own row below the columns. This is what Mermaid could not do.
- Figure 2 now shows the unique key `(id, period_id)` of `gown_slots` that the composite foreign keys refer to, and Figure A1 shows every column, type, index and `CHECK`, and the view. Table A4 of the report lists the same columns.
- The report embeds the SVG files. The `*-drawn.png` files are renderings for looking at (headless Chrome, four pixels per unit) and are not used by the build.
- Looked at on 2026-12-10, as PNG and in the built PDF: no label overlaps another, and the one place where a line crosses another in each margin of Figure A1 is drawn as a break in the crossed line. In the report Figure 1 is printed at 88% of the text width and Figure 2 at 96%, which was what fitted the body into six pages.

## Rendered and looked at (2026-11-23)

The images in [`figures/`](./figures/) were rendered with Mermaid 11.17.2 in headless Chrome 157 and each PNG was looked at. No label overlaps another label, no line runs through a table, and every crow's-foot marker is visible.

| Figure | File | Drawing, units | Text if printed 6.5 in wide | Printed size with 6 pt text |
|---|---|---|---|---|
| 1 | `architecture` | 1,133 × 428 | 6.6 pt, 2.5 in tall | 5.9 × 2.2 in |
| 2 | `er-gown` | 974 × 1,214 | 7.7 pt, 8.1 in tall | 5.1 × 6.3 in |
| 2, compact | `er-gown-compact` | 752 × 908 | 10.0 pt, 7.9 in tall | 3.9 × 4.7 in |
| A1 | `er-full` | 1,250 × 1,046 | 6.0 pt, 5.4 in tall | 6.5 × 5.4 in |

Figure 1 and Figure A1 fit the width of a page with text of 6 pt or a little more. Figure 2 does not fit a six-page body at any readable size: `er-gown` takes two thirds of a page with 6 pt text, and the compact version still takes half the height of one. A four-rank drawing cannot be made flatter in Mermaid, because `gown_periods` → `gown_slots` → `gown_reservations` → `audit_logs` is a chain. Without `audit_logs` the compact version measured 688 × 679 units, 3.6 × 3.5 in with 6 pt text; that drawing was tried but is not kept here, since it drops the reference without a foreign key that the figure is meant to show.

The point sizes assume a single column 6.5 in wide, which is not decided: the report's page layout is still open ([outline](./outline.md)). Mermaid draws labels at 16 px, so a figure N units wide printed W inches wide has text of 16 × 72 × W / N points.

What the first rendering showed, and what changed in the sources:

| Figure | Seen in the first rendering | Change |
|---|---|---|
| architecture | Mermaid wrapped the long labels where it liked; the label "its own session cookie" touched the border of the servers box; the two long box titles forced the boxes wide, 1,423 units, 5.3 pt at page width | Line breaks written out, shorter titles and edge labels, tighter spacing. Says the same things |
| er-gown | Nothing overlapped, but 1,152 × 1,608 units: a whole page at page width | Tighter rows (`entityPadding`). Same tables and columns. Still too large for a six-page body, hence the compact version below |
| er-full | The labels `user_id` and `created_by` of the two lines from `users` to `mentoring_registrations` lay on top of each other, and those lines ran along the bottom edge of `mentoring_sessions`; 2,470 units wide, 3 pt at page width | Laid out left to right and the relationships listed in another order, which is what decides where Mermaid puts the tables. Same tables, columns and lines |

Two things about Mermaid that these runs showed:

- The order of the relationship lines in the source decides the layout. Of four orders tried for `er-full`, one gave a drawing with no line through a table. Adding a relationship means looking at the drawing again.
- `rankSpacing` below its default of 80 lets an edge label cover the marker at the end of the line (seen at 40 and at 60), so the ER blocks leave it alone and only tighten the rows.

A line attaches to a table, not to a column: the row it happens to touch means nothing. The label on the line names the column.

The report ([report.md](./report.md), 2026-11-23) uses `architecture` at 86% of the text width, `er-gown-compact` at 57% beside the text of its section, and `er-full` in the appendix. `er-gown` is not used. That choice was delegated, not confirmed item by item ([outline](./outline.md)).

The three `screen-*.png` files in `figures/` are not drawn by the script. They are screenshots from the browser check of 2026-11-18, copied from the local `artifacts/browser-check/` for Appendix D; the names and numbers in them are seed data.

### Rendering again

```sh
python3 docs/report/render-figures.py /path/to/mermaid.min.js 8791 &
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --user-data-dir="$(mktemp -d)" http://127.0.0.1:8791/
```

The script prints each file it writes and exits with 0, or with 1 if a figure failed; Chrome has to be stopped by hand afterwards. An ordinary browser window works as well. The script does not remove a file whose block is gone from this document.

## Figure 1. Architecture

Two web apps, two servers, three database accounts, one database. Which account a request runs on is the role boundary: the student server only ever has the student account, and the admin server picks the read-only or the master account by who is signed in.

<!-- figure: architecture -->
```mermaid
%%{init: {"flowchart": {"nodeSpacing": 30, "rankSpacing": 30}}}%%
flowchart LR
  subgraph B["Browser"]
    direction TB
    SW["Student web<br/>React, from grad42"]
    AW["Admin app<br/>React, from grad42"]
  end
  subgraph S["Spring Boot, SQL over JDBC"]
    direction TB
    SS["Student server :8080<br/>every reservation query<br/>filters by the signed-in user"]
    AS["Admin server :8081<br/>picks the account by the<br/>role of the signed-in user"]
  end
  subgraph M["MySQL 8.4"]
    direction TB
    ST["gradgown_student<br/>SELECT on the schedule<br/>INSERT and column-level<br/>UPDATE on reservations<br/>announcements via a view<br/>no DELETE"]
    AD["gradgown_admin<br/>SELECT only"]
    MA["gradgown_master<br/>SELECT, INSERT,<br/>UPDATE, DELETE<br/>no DDL"]
    DB[("11 tables<br/>1 view")]
  end
  SW -- "REST /api<br/>session cookie" --> SS
  AW -- "REST /api<br/>its own cookie" --> AS
  SS --> ST
  AS -- "admin" --> AD
  AS -- "master" --> MA
  ST --> DB
  AD --> DB
  MA --> DB
```

## Figure 2. ER diagram of the gown rental

The part of the schema the report walks through. A reservation refers to its two slots by `(slot id, period_id)`, so both slots must belong to the reservation's own period. `reserved_marker` is a generated column, 1 while the status is `reserved` and NULL otherwise; the UNIQUE key on `(user_id, period_id, reserved_marker)` allows one reserved reservation per user and period and any number of cancelled ones. The dashed line is a reference without a foreign key: the audit log must outlive the row it points at. Solid and dashed here mean "foreign key" and "no foreign key", not Mermaid's identifying and non-identifying relationships.

<!-- figure: er-gown -->
```mermaid
%%{init: {"er": {"entityPadding": 6, "nodeSpacing": 50, "diagramPadding": 8}}}%%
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

### Compact version (proposal)

The same five tables and seven lines, with only the keys and the columns that a constraint or a rule in the report rests on. Left out: `last_login_at`; `is_open` and the four window timestamps of a period; `ends_at` and `enabled` of a slot; `name`, `student_id` and `size` of a reservation; `action` and `created_at` of the audit log. The body already prints the DDL of `gown_reservations` as a listing, so the figure does not have to repeat every column. Proposed for the body because of its size, and used there since 2026-11-23.

<!-- figure: er-gown-compact -->
```mermaid
%%{init: {"er": {"entityPadding": 6, "nodeSpacing": 50, "diagramPadding": 8}}}%%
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
    enum role
  }
  gown_periods {
    char(7) id PK "YYYY-MM"
    boolean is_current
    tinyint current_marker UK "generated"
  }
  gown_slots {
    bigint id PK
    char(7) period_id FK
    timestamp starts_at "UNIQUE with period_id"
  }
  gown_reservations {
    bigint id PK
    bigint user_id FK
    char(7) period_id FK
    bigint rent_slot_id FK
    bigint return_slot_id FK
    enum status "reserved, cancelled"
    boolean is_proxy "CHECK with proxy fields"
    int version "optimistic lock"
    tinyint reserved_marker "generated: 1 or NULL"
  }
  audit_logs {
    varchar operation_id PK
    bigint actor_id FK
    bigint target_id
    enum outcome
  }
```

## Figure A1. ER diagram of the whole schema

For the appendix: all eleven tables with their primary keys and all fifteen foreign keys. Most other columns are left out, and of the unique keys only the ones on a single column are marked; the composite ones (a slot's `(period_id, starts_at)`, the one-active-application keys on `(user_id, period_id or event_id, reserved_marker)`) are in the DDL. The two services have the same shape, round → unit of choice → application, and share users and the audit log.

<!-- figure: er-full -->
```mermaid
%%{init: {"er": {"entityPadding": 6, "nodeSpacing": 40, "rankSpacing": 80, "diagramPadding": 8}}}%%
erDiagram
  direction LR
  mentoring_events ||--o{ mentoring_sessions : "event_id"
  mentoring_events ||--o{ mentoring_options : "event_id"
  mentoring_options |o--o{ mentoring_registrations : "first choice, nullable"
  mentoring_options |o--o{ mentoring_registrations : "second choice, nullable"
  mentoring_events ||--o{ mentoring_registrations : "event_id"
  users ||--o{ mentoring_registrations : "user_id"
  users ||--o{ mentoring_registrations : "created_by"
  users ||--o{ announcements : "author_id"
  users ||--o{ audit_logs : "actor_id"
  users ||--o{ gown_reservations : "user_id"
  users ||--o{ gown_reservations : "created_by"
  gown_periods ||--o{ gown_reservations : "period_id"
  gown_slots ||--o{ gown_reservations : "rent"
  gown_slots ||--o{ gown_reservations : "return"
  gown_periods ||--o{ gown_slots : "period_id"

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
