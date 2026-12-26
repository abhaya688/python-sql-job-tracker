# Job Application Tracker (Python + SQL)

A small command-line personal project by **Abhaya Reddy Vuchidi** to practise
Python together with a real SQL database. It tracks job applications — company,
role, status, applied date and deadline — and stores them in SQLite using
Python's built-in `sqlite3` module. No extra packages need to be installed.

## What it does

- **Add** a new application
- **List** all applications, or only one status (e.g. only `Interview`)
- **Update** an application's status as it moves forward
- **Search** by company or role name
- **Stats** — count of applications in each status, using SQL `GROUP BY`

Allowed statuses: `Applied`, `Assessment`, `Interview`, `Offer`, `Rejected`, `Saved`.

## How to run

You need Python 3. From this folder:

```bash
# Add applications
python job_tracker.py add --company "Acme" --role "Software Intern" --location "Hyderabad" --deadline 2027-01-10
python job_tracker.py add --company "Beta Labs" --role "Business Analyst Intern" --status Saved

# See everything
python job_tracker.py list

# Only applications at interview stage
python job_tracker.py list --status Interview

# Move application #1 to interview stage
python job_tracker.py update --id 1 --status Interview

# Search
python job_tracker.py search acme

# Counts per status
python job_tracker.py stats
```

The first run creates `applications.db` in this folder. That one file is the
whole database — delete it and you start fresh.

## How it works (in simple words)

- `connect()` opens the SQLite file and runs `CREATE TABLE IF NOT EXISTS`, so
  the table is created once and reused after that.
- Adding uses SQL `INSERT`, listing/searching uses `SELECT`, updating uses
  `UPDATE`, and stats use `SELECT status, COUNT(*) ... GROUP BY status`.
- Every query uses `?` placeholders instead of pasting values into the SQL
  text. This is called a **parameterised query** and it prevents SQL injection.
- The command-line interface is built with Python's `argparse` module, with one
  sub-command per action (`add`, `list`, `update`, `search`, `stats`).

## Honest scope

This is a beginner learning project: a single-user command-line tool with one
table. It is not a deployed web app and has no login or multi-user support.
Possible next steps: edit/delete commands, sorting by deadline, and a simple
web page on top of the same database.
