# Simple Expense Manager

A super simple expense manager web app built with Flask and Python basics only.

## Features

- User signup and login (CSV-based authentication)
- Set and update monthly budget
- Add expenses with date, category, amount, and note
- View expense history
- Calculate total expenses and remaining budget for the current month
- Session-based authentication

## Requirements

- Python 3.6+
- Flask (install via requirements.txt)

## Installation

1. Install Flask:
```bash
pip install -r requirements.txt
```

## Running the App

```bash
python app.py
```

The app will be available at `http://localhost:5000`

## Usage

1. **Sign Up**: Create a new account with a user ID and password
2. **Login**: Login with your credentials
3. **Set Budget**: Set your monthly budget
4. **Add Expenses**: Add expenses with date, category, amount, and optional note
5. **View Dashboard**: See your budget summary, total expenses, remaining budget, and expense history

## Data Storage

All data is stored in CSV files:
- `users.csv` - User accounts
- `expenses.csv` - Expense records
- `budgets.csv` - Monthly budgets per user

## Notes

- This app uses only Python basics (functions, if-else, loops, file handling)
- No OOP, lambda functions, ORMs, or databases
- No external libraries except Flask
- Simple HTML with inline CSS
- One user session at a time
