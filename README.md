# Spendly — Personal Finance Manager

This is the complete Django project folder. It includes the lavender UI, dashboard analytics, transaction management, recurring schedules, savings goals, budgets, and reports.

## Run on Windows (recommended)

1. Extract the ZIP completely.
2. Open the extracted `spendly_project` folder in VS Code (the folder containing `manage.py`).
3. Double-click `START_SPENDLY_WINDOWS.bat`, or run it from File Explorer. It creates `.venv` if needed, installs dependencies, applies migrations, checks the project, and starts the server.
4. Open http://127.0.0.1:8000/.

To stop the server, press `Ctrl+C` in the command window.

## Run manually in VS Code PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py check
python manage.py runserver
```

If PowerShell blocks activation, run this in the same terminal and retry activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Existing database

The included `db.sqlite3` is the database from the previously uploaded Spendly backup. Make a separate copy before making changes. The project migrations add the new fields and tables. Do not run `python manage.py flush` and do not delete the database.

If Django reports a migration error, stop and share the full error; do not delete migration files or reset the database.

## Features in this project

- Overview dashboard with cash-flow/category charts and monthly financial insights.
- Transactions with income/expense, categories, payment methods, filters, sorting, pagination, edit and delete.
- Recurring weekly/monthly income and expense schedules, pause/resume, and manual generation of due entries.
- Savings goals with target dates, contributions, progress and remaining amount.
- Budgets and budget history.
- CSV/PDF reports.
- User-specific data filtering and authentication.

Recurring transactions are generated using the in-app action; no background scheduler is configured.

## Tests

```powershell
python manage.py test
```

## Important

This is a local development configuration. Before public deployment, configure a strong `SPENDLY_SECRET_KEY`, `SPENDLY_DEBUG=0`, `SPENDLY_ALLOWED_HOSTS`, HTTPS, and a production database. See `UPGRADE_NOTES.md` and `TESTING_GUIDE.md`.
