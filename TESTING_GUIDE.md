# Spendly final verification checklist

## Upgrade existing local database
1. Stop the Django server.
2. Back up `db.sqlite3` (copy it to `db_before_final_upgrade.sqlite3`).
3. Activate your virtual environment and run `python manage.py check`.
4. Run `python manage.py showmigrations` and confirm the new migrations are pending.
5. Run `python manage.py migrate`.
6. Run `python manage.py test`.
7. Start with `python manage.py runserver`.

## Manual functional checks
- Log in and register; check both public pages render without a template error.
- Add income and expense transactions using each payment method; edit and delete them.
- Open Transactions → Recurring. Create a weekly or monthly schedule with a due date in the past; generate due transactions twice and confirm no duplicate entries appear.
- Pause and resume a recurring schedule.
- Create a savings goal, add contributions, verify progress and completion; try changing another user's goal ID and confirm access is denied.
- Compare dashboard category spend to transaction records. Check the 30% increase callout only appears when the current category total is at least 30% higher than the previous month.
- Verify budgets, AJAX filters, pagination, CSV and PDF exports still work.
- Test on a narrow/mobile viewport.

## Deployment checks
- Set `SPENDLY_SECRET_KEY` to a unique random secret, `SPENDLY_DEBUG=0`, and `SPENDLY_ALLOWED_HOSTS` to the real host.
- Configure HTTPS, production database, static hosting and backups.
- Run `python manage.py check --deploy` and `python manage.py collectstatic`.

Recurring schedules are user-triggered in this learning version; automatic background execution would require a scheduler such as Celery/cron and is not silently implied by the feature.
