#!/usr/bin/env python3
"""Draws the report's three diagrams as SVG with a fixed layout.

    python3 docs/report/draw-figures.py

Writes figures/architecture-drawn.svg, figures/er-gown-drawn.svg and figures/er-full-drawn.svg.
One unit of a drawing is one point when the figure is printed at the full text width of the
report (A4 less the margins of report.css: 504 pt), so the font sizes below are print sizes.

The two ER diagrams read db/init/01-schema.sql. Columns, types, keys and foreign keys come
from the DDL, and the script stops if the DDL has a table, a CHECK or a foreign key that the
layout below does not place. Positions and the short wording of each CHECK are written here.

Lines end on the row they stand for: a foreign key of one column on that column, a composite
key on its own row below the columns.
"""

import html
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
DDL = HERE.parents[1] / "db" / "init" / "01-schema.sql"
OUT = HERE / "figures"

W = 504
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "Menlo, 'SF Mono', Consolas, monospace"
INK, MUTED, LINE, BORDER = "#111827", "#6b7280", "#4b5563", "#374151"
HEAD, FOOT, RULE = "#e6eaf0", "#f6f7f9", "#e5e7eb"
BLUE, BLUE_SOFT = "#1d4ed8", "#e8effd"
AMBER, AMBER_SOFT = "#b45309", "#fdf3d7"


# --------------------------------------------------------------------------- DDL

def split_top(body):
    """Splits a CREATE TABLE body on the commas that are outside parentheses and quotes."""
    items, depth, quote, start = [], 0, False, 0
    for i, ch in enumerate(body):
        if ch == "'":
            quote = not quote
        elif quote:
            continue
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            items.append(body[start:i])
            start = i + 1
    items.append(body[start:])
    return [" ".join(item.split()) for item in items if item.strip()]


def names(text):
    return [part.strip() for part in text.split(",")]


def parse(sql):
    sql = re.sub(r"--[^\n]*", "", sql)
    tables = {}
    for found in re.finditer(r"CREATE TABLE (\w+) \((.*?)\)\s*ENGINE", sql, re.S):
        table = {"cols": [], "pk": [], "uks": [], "keys": [], "fks": [], "checks": []}
        for item in split_top(found.group(2)):
            if m := re.match(r"PRIMARY KEY \((.*?)\)", item):
                table["pk"] = names(m.group(1))
            elif m := re.match(r"UNIQUE KEY (\w+) \((.*?)\)", item):
                table["uks"].append((m.group(1), names(m.group(2))))
            elif m := re.match(r"KEY (\w+) \((.*?)\)", item):
                table["keys"].append((m.group(1), names(m.group(2))))
            elif m := re.match(r"CONSTRAINT (\w+) FOREIGN KEY \((.*?)\) REFERENCES (\w+) \((.*?)\)", item):
                table["fks"].append((m.group(1), names(m.group(2)), m.group(3), names(m.group(4))))
            elif m := re.match(r"CONSTRAINT (\w+) CHECK", item):
                table["checks"].append(m.group(1))
            else:
                name, rest = item.split(" ", 1)
                kind = "enum" if rest.upper().startswith("ENUM") else re.match(r"\w+(\(\d+\))?", rest).group(0).lower()
                generated = "GENERATED" in rest
                table["cols"].append({
                    "name": name, "type": kind, "generated": generated,
                    "null": not generated and "NOT NULL" not in rest,
                })
        tables[found.group(1)] = table
    return tables


def badges_of(table, column):
    out = []
    if column in table["pk"]:
        out.append("PK")
    if any(column in cols for _, cols, _, _ in table["fks"]):
        out.append("FK")
    if any(cols == [column] for _, cols in table["uks"]):
        out.append("UK")
    return out


# --------------------------------------------------------------------------- SVG pieces

def esc(text):
    return html.escape(str(text), quote=False)


def text(x, y, s, size, fill=INK, family=SANS, weight=400, anchor="start", style=""):
    extra = f' font-style="{style}"' if style else ""
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')


BADGE = {
    "PK": (INK, INK, "#ffffff"),
    "FK": ("#ffffff", LINE, INK),
    "UK": (AMBER_SOFT, AMBER, AMBER),
    "CK": ("#eceef1", "#9ca3af", "#4b5563"),
    "IX": ("#eceef1", "#9ca3af", "#4b5563"),
    "…": ("none", "none", MUTED),
}


def badge(x, y, label, size=4.5):
    fill, stroke, ink = BADGE[label]
    w, h = 10.4, size + 1.9
    return (f'<rect x="{x:.2f}" y="{y - h / 2:.2f}" width="{w}" height="{h:.2f}" rx="1.2" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="0.45"/>'
            + text(x + w / 2, y + size * 0.36, label, size, ink, SANS, 700, "middle"))


class Table:
    """A table box: a header, one row per column, then one row per multi-column key or CHECK."""

    def __init__(self, name, x, y, w, rows, foots=(), rh=10.5, hh=13, fh=9.2, fs=6.8, head=HEAD):
        self.name, self.x, self.y, self.w = name, x, y, w
        self.rows, self.foots = list(rows), list(foots)
        self.rh, self.hh, self.fh, self.fs, self.head = rh, hh, fh, fs, head
        self.badge_w = 11.6 * max([len(r.get("badges", ())) for r in self.rows] + [1])
        self.foot_top = y + hh + rh * len(self.rows)
        self.h = hh + rh * len(self.rows) + (fh * len(self.foots) + 3.4 if self.foots else 0)
        self.left, self.right, self.bottom = x, x + w, y + self.h

    def ry(self, column):
        for i, row in enumerate(self.rows):
            if row["name"] == column:
                return self.y + self.hh + self.rh * (i + 0.5)
        raise KeyError(f"{self.name}.{column}")

    def fy(self, key):
        for i, foot in enumerate(self.foots):
            if foot["key"] == key:
                return self.foot_top + 1.9 + self.fh * (i + 0.5)
        raise KeyError(f"{self.name} {key}")

    def svg(self):
        x, y, w, r = self.x, self.y, self.w, 2.2
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{self.h:.2f}" rx="{r}" fill="#ffffff"/>']
        out.append(f'<path d="M{x},{y + self.hh} V{y + r} Q{x},{y} {x + r},{y} H{x + w - r} Q{x + w},{y} {x + w},{y + r} '
                   f'V{y + self.hh} Z" fill="{self.head}"/>')
        out.append(text(x + 5, y + self.hh / 2 + self.fs * 0.36, self.name, self.fs + 0.3, INK, MONO, 700))
        for i, row in enumerate(self.rows):
            top = y + self.hh + self.rh * i
            mid = top + self.rh / 2
            if row.get("fill"):
                out.append(f'<rect x="{x}" y="{top:.2f}" width="{w}" height="{self.rh}" fill="{row["fill"]}"/>')
            if i:
                out.append(f'<path d="M{x},{top:.2f} H{x + w}" stroke="{RULE}" stroke-width="0.35"/>')
            for j, label in enumerate(row.get("badges", ())):
                out.append(badge(x + 4 + 11.6 * j, mid, label))
            muted = row.get("muted")
            out.append(text(x + 5.5 + self.badge_w, mid + self.fs * 0.36, row["name"], self.fs,
                            MUTED if muted else INK, SANS if muted else MONO, 400, style="italic" if muted else ""))
            if row.get("note"):
                out.append(text(x + w - 5, mid + self.fs * 0.34, row["note"], self.fs - 0.9, MUTED, SANS, 400, "end"))
        if self.foots:
            top = self.foot_top
            out.append(f'<path d="M{x},{top:.2f} H{x + w} V{self.bottom - r:.2f} Q{x + w},{self.bottom:.2f} {x + w - r},{self.bottom:.2f} '
                       f'H{x + r} Q{x},{self.bottom:.2f} {x},{self.bottom - r:.2f} Z" fill="{FOOT}"/>')
            for i, foot in enumerate(self.foots):
                mid = top + 1.9 + self.fh * (i + 0.5)
                if foot.get("fill"):
                    out.append(f'<rect x="{x + 0.4}" y="{mid - self.fh / 2:.2f}" width="{w - 0.8}" height="{self.fh}" fill="{foot["fill"]}"/>')
                out.append(badge(x + 4, mid, foot["badge"]))
                out.append(text(x + 17.5, mid + (self.fs - 1.1) * 0.36, foot["text"], self.fs - 1.1,
                                foot.get("ink", INK), MONO))
                if foot.get("mark"):
                    out.append(mark(x + w - 7, mid, foot["mark"]))
            out.append(f'<path d="M{x},{top:.2f} H{x + w}" stroke="{BORDER}" stroke-width="0.45"/>')
        out.append(f'<path d="M{x},{y + self.hh} H{x + w}" stroke="{BORDER}" stroke-width="0.45"/>')
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{self.h:.2f}" rx="{r}" fill="none" stroke="{BORDER}" stroke-width="0.7"/>')
        return "".join(out)


def mark(x, y, digit, r=3.3):
    return (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{BLUE}"/>'
            + text(x, y + 1.75, digit, 4.9, "#ffffff", SANS, 700, "middle"))


def crow(x, y, d, color, width):
    """The many end, on a table edge at x; d is +1 when the line arrives from the right."""
    return (f'<path d="M{x + 5 * d:.2f},{y:.2f} L{x:.2f},{y - 2.5:.2f} M{x + 5 * d:.2f},{y:.2f} L{x:.2f},{y + 2.5:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')


def tick(x, y, d, color, width):
    """The one end."""
    return f'<path d="M{x + 3 * d:.2f},{y - 2.5:.2f} V{y + 2.5:.2f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'


def rounded(points, r=3):
    """An orthogonal polyline with rounded corners."""
    d = [f"M{points[0][0]:.2f},{points[0][1]:.2f}"]
    for (x0, y0), (x1, y1), (x2, y2) in zip(points, points[1:], points[2:]):
        a = min(r, (abs(x1 - x0) + abs(y1 - y0)) / 2, (abs(x2 - x1) + abs(y2 - y1)) / 2)
        ux, uy = (x1 - x0 > 0) - (x1 - x0 < 0), (y1 - y0 > 0) - (y1 - y0 < 0)
        vx, vy = (x2 - x1 > 0) - (x2 - x1 < 0), (y2 - y1 > 0) - (y2 - y1 < 0)
        d.append(f"L{x1 - ux * a:.2f},{y1 - uy * a:.2f} Q{x1:.2f},{y1:.2f} {x1 + vx * a:.2f},{y1 + vy * a:.2f}")
    d.append(f"L{points[-1][0]:.2f},{points[-1][1]:.2f}")
    return " ".join(d)


class Lines:
    """Foreign-key lines in three layers, so that a line crossing another one breaks it visibly."""

    def __init__(self):
        self.under, self.over, self.marks = [], [], []

    def bus(self, parent, channel, children, color=LINE, width=0.7):
        """One referenced key and the columns that refer to it, joined on a vertical at x = channel."""
        (px, py), r = parent, 2.6
        ends = [(px, py, True)] + [(cx, cy, False) for cx, cy in children]
        low, high = min(e[1] for e in ends), max(e[1] for e in ends)
        self.under.append(f'<path d="M{channel:.2f},{low + r:.2f} V{high - r:.2f}" stroke="{color}" stroke-width="{width}" fill="none"/>')
        for ex, ey, is_parent in ends:
            d = 1 if ex > channel else -1
            if ey in (low, high):
                turn = r if ey == low else -r
                path = f"M{channel:.2f},{ey + turn:.2f} Q{channel:.2f},{ey:.2f} {channel + d * r:.2f},{ey:.2f} H{ex:.2f}"
                halo = f"M{channel + d * r:.2f},{ey:.2f} H{ex:.2f}"
            else:
                path = halo = f"M{channel + d * 0.9:.2f},{ey:.2f} H{ex:.2f}"
                self.marks.append(f'<circle cx="{channel:.2f}" cy="{ey:.2f}" r="1.25" fill="{color}"/>')
            self.over.append(f'<path d="{halo}" stroke="#ffffff" stroke-width="{width + 2.2}" fill="none"/>')
            self.over.append(f'<path d="{path}" stroke="{color}" stroke-width="{width}" fill="none"/>')
            self.marks.append((tick if is_parent else crow)(ex, ey, -d, color, width))

    def path(self, points, color=LINE, width=0.7, dash=None, one=True, many=True):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.over.append(f'<path d="{rounded(points)}" stroke="{color}" stroke-width="{width}" fill="none"{extra}/>')
        (x0, y0), (x1, _) = points[0], points[1]
        (xn, yn), (xm, _) = points[-1], points[-2]
        if one:
            self.marks.append(tick(x0, y0, 1 if x1 > x0 else -1, color, width))
        if many:
            self.marks.append(crow(xn, yn, 1 if xm > xn else -1, color, width))

    def svg(self):
        return "".join(self.under + self.over + self.marks)


def document(height, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height:.0f}" width="{W}" height="{height:.0f}">'
            f'{defs}<rect width="{W}" height="{height:.0f}" fill="#ffffff"/>{body}</svg>\n')


def legend(x, y, entries, size=5.9, step=9.4):
    out = []
    for i, (kind, label) in enumerate(entries):
        mid = y + step * i
        if kind in BADGE:
            out.append(badge(x + 4.5, mid, kind))
        elif kind == "fk":
            out.append(f'<path d="M{x},{mid} H{x + 19}" stroke="{LINE}" stroke-width="0.7"/>' + tick(x, mid, 1, LINE, 0.7) + crow(x + 19, mid, -1, LINE, 0.7))
        elif kind == "composite":
            out.append(f'<path d="M{x},{mid} H{x + 19}" stroke="{BLUE}" stroke-width="1"/>' + tick(x, mid, 1, BLUE, 1) + crow(x + 19, mid, -1, BLUE, 1))
        elif kind == "dashed":
            out.append(f'<path d="M{x},{mid} H{x + 19}" stroke="{LINE}" stroke-width="0.7" stroke-dasharray="2.4 1.8"/>')
        out.append(text(x + 24, mid + size * 0.35, label, size, INK))
    return "".join(out)


def paragraph(x, y, lines, size=6.1, step=7.6, fill=INK):
    return "".join(text(x, y + step * i, line, size, fill) for i, line in enumerate(lines))


# --------------------------------------------------------------------------- Figure 2

def er_gown(schema):
    def rows(table, spec):
        known = {c["name"]: c for c in schema[table]["cols"]}
        out = []
        for name, note, *rest in spec:
            assert name in known, f"{table}.{name} is not in the DDL"
            out.append({"name": name, "note": note, "badges": badges_of(schema[table], name), "fill": rest[0] if rest else None})
        return out

    def more(table, shown):
        left = len(schema[table]["cols"]) - shown
        return {"name": f"and {left} more columns", "muted": True, "badges": ["…"]}

    lx, lw, cx, cw, rx, rw = 9, 121, 170, 182, 391, 112
    tight = {"rh": 9.7, "fh": 8.8}
    users = Table("users", lx, 14, lw, rows("users", [
        ("id", "bigint"), ("email", "varchar(254)"), ("role", "enum")]) + [more("users", 3)], **tight)
    periods = Table("gown_periods", lx, users.bottom + 9, lw, rows("gown_periods", [
        ("id", "char(7)"), ("is_current", "boolean"), ("current_marker", "generated")]) + [more("gown_periods", 3)], **tight)
    slots = Table("gown_slots", lx, periods.bottom + 9, lw, rows("gown_slots", [
        ("id", "bigint"), ("period_id", "char(7)"), ("starts_at", "timestamp")]) + [more("gown_slots", 3)], [
        {"key": "target", "badge": "UK", "text": "(id, period_id)", "fill": BLUE_SOFT, "ink": BLUE},
        {"key": "start", "badge": "UK", "text": "(period_id, starts_at)"},
    ], **tight)
    res = Table("gown_reservations", cx, 14, cw, rows("gown_reservations", [
        ("id", "bigint"), ("user_id", "bigint"), ("period_id", "char(7)"),
        ("rent_slot_id", "bigint"), ("return_slot_id", "bigint"),
        ("status", "enum: reserved, cancelled"), ("is_proxy", "boolean"),
        ("version", "int, optimistic lock"),
        ("reserved_marker", "generated: 1 if reserved, else NULL", AMBER_SOFT)]) + [more("gown_reservations", 9)], [
        {"key": "rent", "badge": "FK", "text": "(rent_slot_id, period_id) → gown_slots", "fill": BLUE_SOFT, "ink": BLUE, "mark": "1"},
        {"key": "return", "badge": "FK", "text": "(return_slot_id, period_id) → gown_slots", "fill": BLUE_SOFT, "ink": BLUE, "mark": "1"},
        {"key": "active", "badge": "UK", "text": "(user_id, period_id, reserved_marker)", "fill": AMBER_SOFT, "ink": AMBER, "mark": "2"},
        {"key": "proxy", "badge": "CK", "text": "proxy_name, proxy_phone set iff is_proxy"},
    ], **tight)
    audit = Table("audit_logs", rx, 14, rw, rows("audit_logs", [
        ("operation_id", "varchar(128)"), ("actor_id", "bigint"), ("target_id", "bigint, null"),
        ("outcome", "enum")]) + [more("audit_logs", 4)], **tight)

    fk_pairs = {(tuple(cols), ref) for _, cols, ref, _ in schema["gown_reservations"]["fks"]}
    assert (("rent_slot_id", "period_id"), "gown_slots") in fk_pairs and (("return_slot_id", "period_id"), "gown_slots") in fk_pairs
    assert ("uq_gown_reservations_active", ["user_id", "period_id", "reserved_marker"]) in schema["gown_reservations"]["uks"]
    assert ("uq_gown_slots_id_period", ["id", "period_id"]) in schema["gown_slots"]["uks"]

    lines = Lines()
    gap = users.right
    # users.id -> gown_reservations.user_id
    lines.path([(gap, users.ry("id") + 2.2), (gap + 9, users.ry("id") + 2.2), (gap + 9, res.ry("user_id")), (res.left, res.ry("user_id"))])
    # users.id -> audit_logs.actor_id, over the top of the reservations table
    over = rx - 11
    lines.path([(gap, users.ry("id") - 2.2), (gap + 31, users.ry("id") - 2.2), (gap + 31, 6), (over, 6), (over, audit.ry("actor_id")), (audit.left, audit.ry("actor_id"))])
    # gown_periods.id -> gown_reservations.period_id
    lines.path([(gap, periods.ry("id")), (gap + 13, periods.ry("id")), (gap + 13, res.ry("period_id")), (res.left, res.ry("period_id"))])
    # gown_periods.id -> gown_slots.period_id, down the left margin
    lines.path([(lx, periods.ry("id")), (lx - 6.5, periods.ry("id")), (lx - 6.5, slots.ry("period_id")), (lx, slots.ry("period_id"))])
    # gown_slots (id, period_id) -> the two composite foreign keys
    lines.bus((gap, slots.fy("target")), gap + 22, [(res.left, res.fy("rent")), (res.left, res.fy("return"))], BLUE, 1.0)
    # gown_reservations.id .. audit_logs.target_id, an ID kept without a foreign key
    lines.path([(res.right, res.ry("id")), (res.right + 12, res.ry("id")), (res.right + 12, audit.ry("target_id")), (audit.left, audit.ry("target_id"))],
               dash="2.4 1.8", one=False, many=False)

    ny = audit.bottom + 13
    notes = (mark(rx + 3.5, ny - 2.1, "1") + paragraph(rx + 10, ny, [
        "Composite foreign keys: a", "reservation can name only", "slots of its own round."])
        + mark(rx + 3.5, ny + 30.3, "2") + paragraph(rx + 10, ny + 32.4, [
            "UNIQUE over a generated", "marker: one active reservation", "per student and round. A",
            "cancelled row has a NULL", "marker and is not counted."]))
    key = legend(rx, ny + 78, [("fk", "foreign key, one to many"), ("composite", "composite foreign key"),
                               ("dashed", "ID kept without a foreign key")])
    height = max(slots.bottom, res.bottom, ny + 100) + 4
    body = lines.svg() + "".join(t.svg() for t in (users, periods, slots, res, audit)) + notes + key
    return document(height, body)


# --------------------------------------------------------------------------- Figure A1

CHECK_TEXT = {
    "ck_gown_periods_id": "id matches YYYY-MM",
    "ck_gown_periods_apply": "apply_starts_at < apply_ends_at",
    "ck_gown_periods_edit": "edit_starts_at < edit_ends_at",
    "ck_gown_slots_time": "starts_at < ends_at",
    "ck_gown_reservations_proxy": "proxy_* set iff is_proxy",
    "ck_mentoring_events_id": "id matches YYYY-MM",
    "ck_mentoring_events_apply": "apply_starts_at < apply_ends_at",
    "ck_mentoring_sessions_no": "session_no IN (1, 2)",
    "ck_mentoring_sessions_time": "starts_at < ends_at",
    "ck_mentoring_options_no": "option_no BETWEEN 1 AND 7",
    "ck_mentoring_registrations_grade": "grade BETWEEN 1 AND 4",
    "ck_mentoring_registrations_any": "first or second option NOT NULL",
    "ck_mentoring_registrations_distinct": "first_option_no <> second_option_no",
}


def er_full(schema):
    drawn_fks = set()

    def table(name, x, y, w, pk_foot=False):
        t = schema[name]
        rows = []
        for c in t["cols"]:
            note = "generated" if c["generated"] else c["type"] + (", null" if c["null"] else "")
            rows.append({"name": c["name"], "note": note, "badges": badges_of(t, c["name"])})
        foots = []
        if pk_foot:
            foots.append({"key": "pk", "badge": "PK", "text": "(" + ", ".join(t["pk"]) + ")", "fill": BLUE_SOFT, "ink": BLUE})
        for key, cols in t["uks"]:
            if len(cols) > 1:
                target = any(ref == name and refcols == cols for other in schema.values() for _, _, ref, refcols in other["fks"])
                foots.append({"key": key, "badge": "UK", "text": "(" + ", ".join(cols) + ")",
                              **({"fill": BLUE_SOFT, "ink": BLUE} if target else {})})
        for key, cols, _, _ in t["fks"]:
            if len(cols) > 1:
                foots.append({"key": key, "badge": "FK", "text": "(" + ", ".join(cols) + ")", "fill": BLUE_SOFT, "ink": BLUE})
        for key, cols in t["keys"]:
            foots.append({"key": key, "badge": "IX", "text": "(" + ", ".join(cols) + ")"})
        for key in t["checks"]:
            foots.append({"key": key, "badge": "CK", "text": CHECK_TEXT[key]})
        return Table(name, x, y, w, rows, foots, rh=9, hh=12, fh=8.4, fs=6.0)

    def child(t, fk):
        """Where the line of a foreign key ends on the referring table: its column, or its own row."""
        key, cols, _, _ = next(f for f in schema[t.name]["fks"] if f[0] == fk)
        drawn_fks.add(fk)
        return t.fy(key) if len(cols) > 1 else t.ry(cols[0])

    lx, mx, rx, ow, mw, top, gap = 17, 185, 337, 150, 134, 16, 11
    periods = table("gown_periods", lx, top, ow)
    slots = table("gown_slots", lx, periods.bottom + gap, ow)
    res = table("gown_reservations", lx, slots.bottom + gap, ow)
    users = table("users", mx, top, mw)
    audit = table("audit_logs", mx, users.bottom + gap, mw)
    ann = table("announcements", mx, audit.bottom + gap, mw)
    events = table("mentoring_events", rx, top, ow)
    sessions = table("mentoring_sessions", rx, events.bottom + gap, ow)
    options = table("mentoring_options", rx, sessions.bottom + gap, ow, pk_foot=True)
    regs = table("mentoring_registrations", rx, options.bottom + gap, ow)

    view_y = ann.bottom + 15
    view_h = 31
    faqs = table("faqs", mx, view_y + view_h + gap, mw)
    tables = [periods, slots, res, users, audit, ann, faqs, events, sessions, options, regs]
    assert {t.name for t in tables} == set(schema), "a table of the DDL is not placed"

    lines = Lines()
    # Left margin: the round, then the slot key that both composite foreign keys refer to.
    lines.bus((lx, periods.ry("id")), lx - 13.5, [
        (lx, child(slots, "fk_gown_slots_period")), (lx, child(res, "fk_gown_reservations_period"))])
    lines.bus((lx, slots.fy("uq_gown_slots_id_period")), lx - 7.5, [
        (lx, child(res, "fk_gown_reservations_rent_slot")), (lx, child(res, "fk_gown_reservations_return_slot"))], BLUE, 0.95)
    # Between the left and middle columns: users.id.
    lines.bus((mx, users.ry("id")), mx - 9, [
        (res.right, child(res, "fk_gown_reservations_user")), (res.right, child(res, "fk_gown_reservations_created_by")),
        (mx, child(audit, "fk_audit_logs_actor"))])
    # Between the middle and right columns: users.id again.
    lines.bus((users.right, users.ry("id")), users.right + 9, [
        (rx, child(regs, "fk_mentoring_registrations_user")), (rx, child(regs, "fk_mentoring_registrations_created_by")),
        (ann.right, child(ann, "fk_announcements_author"))])
    # Right margin: the event, then the mentor key of the two composite foreign keys.
    edge = events.right
    lines.bus((edge, events.ry("id")), edge + 13.5, [
        (edge, child(sessions, "fk_mentoring_sessions_event")), (edge, child(options, "fk_mentoring_options_event")),
        (edge, child(regs, "fk_mentoring_registrations_event"))])
    lines.bus((edge, options.fy("pk")), edge + 7.5, [
        (edge, child(regs, "fk_mentoring_registrations_first")), (edge, child(regs, "fk_mentoring_registrations_second"))], BLUE, 0.95)
    every_fk = {fk[0] for t in schema.values() for fk in t["fks"]}
    assert drawn_fks == every_fk, f"foreign keys without a line: {every_fk - drawn_fks}"

    view = (f'<path d="M{mx + mw / 2},{ann.bottom} V{view_y}" stroke="{LINE}" stroke-width="0.7" stroke-dasharray="2.4 1.8"/>'
            f'<rect x="{mx}" y="{view_y}" width="{mw}" height="{view_h}" rx="2.2" fill="#ffffff" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 1.8"/>'
            + text(mx + 5, view_y + 9.3, "visible_announcements", 6.3, INK, MONO, 700)
            + text(mx + mw - 5, view_y + 9.1, "view", 5.2, MUTED, SANS, 400, "end", "italic")
            + text(mx + 5, view_y + 18.2, "announcements WHERE is_visible,", 5.4, INK)
            + text(mx + 5, view_y + 25.6, "without the is_visible column", 5.4, INK))

    labels = "".join(text(x, 9.5, label, 6.2, MUTED, SANS, 700) for x, label in (
        (lx, "GOWN RENTAL"), (mx, "SHARED AND CONTENT"), (rx, "ST:TALK MENTORING")))
    ky = faqs.bottom + 18
    key = legend(mx, ky, [
        ("PK", "primary key"), ("FK", "foreign key"), ("UK", "unique key"),
        ("CK", "CHECK constraint"), ("IX", "secondary index"),
        ("fk", "foreign key, one to many"), ("composite", "composite foreign key")], size=5.6, step=8.8)
    height = max([t.bottom for t in tables] + [ky + 8.8 * 6 + 4]) + 5
    body = labels + lines.svg() + "".join(t.svg() for t in tables) + view + key
    return document(height, body)


# --------------------------------------------------------------------------- Figure 1

def architecture():
    out = []

    def group(x, y, w, h, label):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#f7f8fa" stroke="#c3c8d0" stroke-width="0.6"/>')
        out.append(text(x + 7, y + 11, label, 6.2, MUTED, SANS, 700))

    def box(x, y, w, title, lines, mono=False, stripe=None):
        h = 16.6 + 7.7 * len(lines)
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="2.6" fill="#ffffff" stroke="{BORDER}" stroke-width="0.7"/>')
        if stripe:
            out.append(f'<path d="M{x + 0.35},{y + 2.6} V{y + h - 2.6:.1f}" stroke="{stripe}" stroke-width="2.2" stroke-linecap="round"/>')
        out.append(text(x + 7, y + 10.6, title, 6.6 if mono else 7.0, INK, MONO if mono else SANS, 700))
        for i, line in enumerate(lines):
            out.append(text(x + 7, y + 19.4 + 7.7 * i, line, 6.0, "#374151"))
        return y + h / 2, h

    def arrow(points, label=None, at=None, below=None):
        out.append(f'<path d="{rounded(points, 3.5)}" fill="none" stroke="{LINE}" stroke-width="0.8" marker-end="url(#head)"/>')
        if label:
            out.append(text(at[0], at[1], label, 5.8, INK, SANS, 400, "middle"))
        if below:
            out.append(text(at[0], at[1] + 12.4, below, 5.8, MUTED, SANS, 400, "middle"))

    height = 135
    group(0, 4, 88, height - 8, "BROWSER")
    group(142, 4, 132, height - 8, "SPRING BOOT, SQL OVER JDBC")
    group(310, 4, 194, height - 8, "MYSQL 8.4")

    student_y, _ = box(318, 19, 122, "gradgown_student", [
        "SELECT on rounds, slots, mentors", "INSERT, column-level UPDATE", "on applications; no DELETE",
        "announcements through a view"], mono=True, stripe=BLUE)
    admin_y, _ = box(318, 72.5, 122, "gradgown_admin", ["SELECT on every table"], mono=True, stripe="#6b7280")
    master_y, _ = box(318, 102, 122, "gradgown_master", ["SELECT, INSERT, UPDATE, DELETE"], mono=True, stripe=AMBER)

    box(150, student_y - 20.15, 116, "Student server :8080", [
        "one pool, as gradgown_student;", "filters every application", "query by the session's user ID"])
    server_y = (admin_y + master_y) / 2
    box(150, server_y - 16.3, 116, "Admin server :8081", ["two pools; picks one per request", "by the signed-in user's role"])
    box(8, student_y - 12.15, 72, "Student web", ["React, from grad42"])
    box(8, server_y - 12.15, 72, "Admin web", ["React, from grad42"])

    arrow([(80, student_y), (148.6, student_y)], "REST /api", (115, student_y - 3.6), "session cookie")
    arrow([(80, server_y), (148.6, server_y)], "REST /api", (115, server_y - 3.6), "its own cookie")
    arrow([(266, student_y), (316.6, student_y)])
    arrow([(266, server_y - 5), (290, server_y - 5), (290, admin_y), (316.6, admin_y)], "admin", (299, admin_y - 3.4))
    arrow([(266, server_y + 5), (290, server_y + 5), (290, master_y), (316.6, master_y)], "master", (299, master_y + 8.6))

    cx, cy, rx, ry, half = 474, admin_y - 4, 23, 5.5, 21
    arrow([(440, student_y), (cx, student_y), (cx, cy - half - ry - 1.4)])
    arrow([(440, admin_y), (cx - rx - 1.4, admin_y)])
    arrow([(440, master_y), (cx, master_y), (cx, cy + half + ry + 1.4)])
    out.append(f'<path d="M{cx - rx},{cy - half} V{cy + half} A{rx},{ry} 0 0 0 {cx + rx},{cy + half} V{cy - half}" fill="#ffffff" stroke="{BORDER}" stroke-width="0.7"/>')
    out.append(f'<ellipse cx="{cx}" cy="{cy - half}" rx="{rx}" ry="{ry}" fill="{HEAD}" stroke="{BORDER}" stroke-width="0.7"/>')
    out.append(text(cx, cy + 1.5, "gradgown", 6.2, INK, MONO, 700, "middle"))
    out.append(text(cx, cy + 10, "11 tables", 6.0, "#374151", SANS, 400, "middle"))
    out.append(text(cx, cy + 17.6, "1 view", 6.0, "#374151", SANS, 400, "middle"))

    defs = (f'<defs><marker id="head" viewBox="0 0 6 6" refX="5.2" refY="3" markerWidth="5" markerHeight="5" orient="auto">'
            f'<path d="M0.4,0.6 L5.4,3 L0.4,5.4 Z" fill="{LINE}"/></marker></defs>')
    return document(height, "".join(out), defs)


def main():
    schema = parse(DDL.read_text(encoding="utf-8"))
    assert len(schema) == 11, f"expected 11 tables, found {len(schema)}"
    missing = {c for t in schema.values() for c in t["checks"]} ^ set(CHECK_TEXT)
    assert not missing, f"CHECK constraints and CHECK_TEXT differ: {missing}"
    for name, drawing in (("architecture-drawn", architecture()), ("er-gown-drawn", er_gown(schema)), ("er-full-drawn", er_full(schema))):
        (OUT / f"{name}.svg").write_text(drawing, encoding="utf-8")
        print(f"wrote figures/{name}.svg")
    print(f"{sum(len(t['cols']) for t in schema.values())} columns, {sum(len(t['fks']) for t in schema.values())} foreign keys, "
          f"{sum(len(t['checks']) for t in schema.values())} CHECK constraints read from the DDL")


if __name__ == "__main__":
    main()
