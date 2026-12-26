"""Job Application Tracker - a beginner Python + SQL personal project.

Built by Abhaya Reddy Vuchidi to practise Python with a real database.
It uses only Python's built-in sqlite3 module, so nothing extra needs
to be installed.

What it can do:
  add     - save a new job application
  list    - show all applications (newest first)
  update  - change the status of an application
  search  - find applications by company or role name
  stats   - count how many applications are in each status

Examples:
  python job_tracker.py add --company "Acme" --role "Software Intern" --status Applied
  python job_tracker.py list
  python job_tracker.py update --id 1 --status Interview
  python job_tracker.py search acme
  python job_tracker.py stats
"""

import argparse
import sqlite3
import sys
from datetime import date

# The database is one file sitting next to this script.
DB_FILE = "applications.db"

# The only statuses we allow. Keeping a fixed list stops typos like
# "aplied" from creating a separate, wrong category in the counts.
STATUSES = ["Applied", "Assessment", "Interview", "Offer", "Rejected", "Saved"]


def connect(db_file=DB_FILE):
    """Open the database and make sure the table exists."""
    conn = sqlite3.connect(db_file)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS applications (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            company      TEXT NOT NULL,
            role         TEXT NOT NULL,
            location     TEXT,
            status       TEXT NOT NULL DEFAULT 'Applied',
            applied_date TEXT,
            deadline     TEXT,
            notes        TEXT
        )
        """
    )
    return conn


def add_application(conn, company, role, location="", status="Applied",
                    applied_date=None, deadline="", notes=""):
    """Insert one application and return its new id."""
    if status not in STATUSES:
        raise ValueError(f"Status must be one of: {', '.join(STATUSES)}")
    if applied_date is None:
        applied_date = date.today().isoformat()  # e.g. 2026-12-26
    # The ? placeholders are important: sqlite3 fills them in safely,
    # which prevents SQL injection. Never build queries with f-strings.
    cursor = conn.execute(
        """
        INSERT INTO applications
            (company, role, location, status, applied_date, deadline, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (company, role, location, status, applied_date, deadline, notes),
    )
    conn.commit()
    return cursor.lastrowid


def list_applications(conn, status=None):
    """Return applications as a list of tuples, newest first."""
    if status:
        rows = conn.execute(
            "SELECT id, company, role, location, status, applied_date, deadline "
            "FROM applications WHERE status = ? ORDER BY id DESC",
            (status,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT id, company, role, location, status, applied_date, deadline "
            "FROM applications ORDER BY id DESC"
        ).fetchall()
    return rows


def update_status(conn, app_id, new_status):
    """Change one application's status. Returns True if a row changed."""
    if new_status not in STATUSES:
        raise ValueError(f"Status must be one of: {', '.join(STATUSES)}")
    cursor = conn.execute(
        "UPDATE applications SET status = ? WHERE id = ?",
        (new_status, app_id),
    )
    conn.commit()
    return cursor.rowcount > 0


def search_applications(conn, keyword):
    """Find applications whose company or role contains the keyword."""
    pattern = f"%{keyword}%"  # % means "anything before/after" in SQL LIKE
    return conn.execute(
        "SELECT id, company, role, location, status, applied_date, deadline "
        "FROM applications WHERE company LIKE ? OR role LIKE ? ORDER BY id DESC",
        (pattern, pattern),
    ).fetchall()


def status_counts(conn):
    """Count applications per status using SQL GROUP BY."""
    return conn.execute(
        "SELECT status, COUNT(*) FROM applications "
        "GROUP BY status ORDER BY COUNT(*) DESC"
    ).fetchall()


def print_rows(rows):
    if not rows:
        print("No applications found.")
        return
    for app_id, company, role, location, status, applied, deadline in rows:
        line = f"#{app_id}  {company} - {role}  [{status}]  applied: {applied}"
        if location:
            line += f"  ({location})"
        if deadline:
            line += f"  deadline: {deadline}"
        print(line)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Track job applications (Python + SQLite).")
    parser.add_argument("--db", default=DB_FILE, help="database file to use")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add a new application")
    p_add.add_argument("--company", required=True)
    p_add.add_argument("--role", required=True)
    p_add.add_argument("--location", default="")
    p_add.add_argument("--status", default="Applied", choices=STATUSES)
    p_add.add_argument("--applied-date", default=None, help="YYYY-MM-DD (default: today)")
    p_add.add_argument("--deadline", default="", help="YYYY-MM-DD")
    p_add.add_argument("--notes", default="")

    p_list = sub.add_parser("list", help="list applications")
    p_list.add_argument("--status", choices=STATUSES, help="only show this status")

    p_update = sub.add_parser("update", help="change an application's status")
    p_update.add_argument("--id", type=int, required=True)
    p_update.add_argument("--status", required=True, choices=STATUSES)

    p_search = sub.add_parser("search", help="search by company or role")
    p_search.add_argument("keyword")

    sub.add_parser("stats", help="show counts per status")

    args = parser.parse_args(argv)
    conn = connect(args.db)

    try:
        if args.command == "add":
            new_id = add_application(
                conn, args.company, args.role, args.location, args.status,
                args.applied_date, args.deadline, args.notes,
            )
            print(f"Added application #{new_id}: {args.company} - {args.role} [{args.status}]")
        elif args.command == "list":
            print_rows(list_applications(conn, args.status))
        elif args.command == "update":
            if update_status(conn, args.id, args.status):
                print(f"Application #{args.id} updated to {args.status}.")
            else:
                print(f"No application with id {args.id}.")
                return 1
        elif args.command == "search":
            print_rows(search_applications(conn, args.keyword))
        elif args.command == "stats":
            rows = status_counts(conn)
            if not rows:
                print("No applications yet.")
            for status, count in rows:
                print(f"{status}: {count}")
            print(f"Total: {sum(count for _, count in rows)}")
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
