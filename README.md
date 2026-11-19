# Spendly – Personal Finance Management System

**Take control of your money, one transaction at a time.**

Spendly is a Django-based personal finance management web application that helps users track income and expenses, manage budgets, monitor savings goals, and understand their spending habits through interactive dashboards and financial insights.

The application provides a centralized workspace for managing personal finances, with features such as recurring transactions, payment method tracking, monthly comparisons, and downloadable financial reports.

---


## Features

### 📊  Financial Dashboard
- View total income, expenses, and net balance.
- Monitor average daily expenditure and savings rate.
- Identify top spending categories.
- Compare financial activity across months.
- Detect unusual spending increases compared with the previous month.
- Track savings goal progress.

### 💸 Transaction Management
- Add, edit, view, and delete transactions.
- Categorize income and expenses.
- Record payment methods:
  - UPI
  - Cash
  - Debit Card
  - Credit Card
  - Bank Transfer
  - Others
- Filter transactions by category, type, payment method, and date.
- Sort and navigate transactions using pagination.
- AJAX-based filtering for a smoother experience.

### 🔁 Recurring Transactions
- Create weekly and monthly transaction schedules.
- Schedule recurring income and expenses.
- Pause and resume recurring schedules.
- Generate all due transactions.
- Prevent duplicate occurrences.

*Note: Recurring transactions are generated manually through the application. Background scheduling is not configured.*

### 🎯 Budget Management
- Set monthly budgets for expense categories.
- Monitor spending against allocated budgets.
- View visual budget progress indicators.
- Identify budgets approaching or exceeding their limits.

### 💰 Savings Goals
- Create savings goals with target amounts and deadlines.
- Record individual contributions.
- Monitor savings progress through visual indicators.
- Track remaining amounts and completed goals.

### 📑 Financial Reports
- Generate financial summaries for selected date ranges.
- Filter income and expense records.
- View category-wise spending information.
- Export financial reports in CSV and PDF formats.

### 🔐 User Authentication and Administration
- User registration, login, and logout.
- User-specific financial records.
- Access restrictions for authenticated users.
- Django Admin integration for administrative data management.

---

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript |
| Styling | Custom CSS |
| Database | SQLite |
| Data Handling | Django ORM |
| Asynchronous UI | AJAX |
| Reporting | CSV and PDF export |
| Development Environment | Visual Studio Code |

---

## Project Structure

```text
spendly_project/
│
├── accounts/          # User authentication
├── budgets/           # Budget management
├── dashboard/         # Financial dashboard and insights
├── goals/             # Savings goals and contributions
├── reports/           # Financial reports and exports
├── transactions/      # Transactions and recurring schedules
├── spendly/           # Main Django configuration
│
├── templates/         # HTML templates
├── static/            # CSS, JavaScript and static assets
│
├── db.sqlite3         # SQLite database
├── manage.py          # Django management utility
├── requirements.txt   # Python dependencies
└── README.md
```

---

## Installation and Setup

Follow these steps to run Spendly locally.

### 1. Clone the repository

```bash
git clone https://github.com/your-username/spendly.git
```

### 2. Navigate to the project directory

```bash
cd spendly
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
.venv\Scripts\activate.bat
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Create an administrator account (optional)

```bash
python manage.py createsuperuser
```

### 8. Start the development server

```bash
python manage.py runserver
```

### 9. Open Spendly

Visit:

```text
http://127.0.0.1:8000/
```

To access Django Administration:

```text
http://127.0.0.1:8000/admin/
```

---

## Database

Spendly uses SQLite for local development and data storage.

Django ORM manages database operations and model relationships. Database migrations are used to apply changes to the application's data structure.

Each user's financial records are associated with their account to maintain user-specific data access.

---

## Testing

Run the automated test suite using:

```bash
python manage.py test
```

Check the Django project configuration using:

```bash
python manage.py check
```

For additional testing scenarios, refer to `TESTING_GUIDE.md` if included in the repository.

---

## Future Enhancements

Potential improvements include:

- Automated background execution of recurring transactions.
- PostgreSQL integration for production deployment.
- Interactive financial visualizations and advanced analytics.
- Improved mobile responsiveness.
- Financial reminders and notifications.
- Additional reporting and data export options.

---

## Project Purpose

Spendly was developed as a full-stack web development project to demonstrate the practical application of Django, database management, user authentication, CRUD operations, frontend development, and financial data analysis.

It combines essential personal finance management features into a single, user-friendly application.

---

## Contributors

**Spendly – Personal Finance Management System**

Developed as an academic project.

- Alice Agarwal

---

*Built with Python and Django.*
