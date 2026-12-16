# PennyWise — Personal Finance & Expense Analytics

PennyWise is a personal finance management web application built with Python and Streamlit. It helps users track income and expenses, manage monthly budgets, monitor savings goals, analyze spending habits, and generate financial reports through an interactive dashboard.

## Features

### 🔐 User Authentication
- User registration and login
- Secure password hashing
- Individual transaction data for each user

### 💰 Financial Dashboard
- Overview of total income, expenses, and available balance
- Interactive financial charts
- Recent transaction history
- Monthly budget alerts

### 📊 Transaction Management
- Add income and expense transactions
- Categorize transactions with dates and descriptions
- Search and filter transaction history
- Delete transactions
- Export transactions to CSV

### 🎯 Budget Management
- Set monthly budgets
- Track spending against budget limits
- View budget alerts and spending summaries

### 💎 Savings Goals
- Create personal savings goals
- Track progress toward savings targets
- Update and delete savings goals

### 🔄 Recurring Transactions
- Create recurring income and expense reminders
- Pause and reactivate recurring transactions
- Manage and delete recurring entries

*Recurring transactions are currently used for tracking and reminders. They do not automatically create transactions or initiate payments.*

### 📈 Analytics & Expense Forecasting
- Monthly income and expense analysis
- Category-wise expense breakdown
- Historical spending insights
- Expense forecasting based on previous spending
- Estimated next-month expenses

### 📄 PDF Financial Reports
- Generate downloadable PDF reports
- Choose between all transactions and individual months
- View income, expenses, and net balance summaries
- Review expense category breakdowns
- Include transaction history in reports

## Tech Stack

- **Python** — Application logic
- **Streamlit** — Interactive web application
- **SQLite** — Database storage
- **Pandas** — Data processing and analysis
- **Plotly** — Interactive charts and visualizations
- **Pytest** — Automated testing
- **ReportLab** — PDF report generation

## Project Structure

```text
PennyWise/
├── app.py
├── database.py
├── analytics.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   └── .gitkeep
└── tests/
    └── test_database.py
```

## Installation & Setup

### Prerequisites

- Python 3.10 or newer
- Git (for cloning the repository)

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd PennyWise
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL provided by Streamlit, usually:

```text
http://localhost:8501
```

The SQLite database is initialized automatically when the application starts.

## Running Tests

Run the database tests using:

```bash
pytest -q
```

## Data & Privacy

- PennyWise uses SQLite for local data storage.
- User passwords are hashed before being stored.
- Transactions are associated with individual user accounts.
- The database is stored locally in `data/pennywise.db`.
- Database files and virtual environments are excluded from Git through `.gitignore`.

**Note:** PennyWise is a portfolio and learning project. It is not intended to replace professional financial software or serve as a production-grade financial service.

## Future Improvements

- Bank transaction CSV import
- Custom expense categories
- Data backup and restore
- Additional analytics and financial insights
- More comprehensive automated tests
- Cloud deployment

## Resume Description

**PennyWise — Personal Finance & Expense Analytics | Python, Streamlit, SQLite, Pandas, Plotly**

Developed an interactive personal finance management application featuring user authentication, transaction tracking, monthly budget management, savings goals, recurring transaction reminders, spending analytics, expense forecasting, and downloadable PDF financial reports. Implemented persistent SQLite storage, password hashing, interactive visualizations, CSV exports, and automated database tests.