from flask import Flask, request, session, redirect, url_for, render_template
import csv
import os
from datetime import datetime

# Create a Flask app - this is our website application
app = Flask(__name__)
# Secret key - needed to keep user sessions secure
app.secret_key = 'Jainam@pythonproject'
USERS_FILE = 'users.csv'      
EXPENSES_FILE = 'expenses.csv'  
BUDGETS_FILE = 'budgets.csv' 
# Check if users.csv exists, expenses.csv and budgets.csv if not create it with headers  
def check_csv_files():
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['user_id', 'password'])
    if not os.path.exists(EXPENSES_FILE):
        with open(EXPENSES_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['expense_id', 'user_id', 'date', 'category', 'amount', 'note'])  
    if not os.path.exists(BUDGETS_FILE):
        with open(BUDGETS_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['user_id', 'budget'])
# This function finds the next available expense ID number use auto-increment: 
def get_next_expense_id():
    max_id = 0  
    if os.path.exists(EXPENSES_FILE):
        with open(EXPENSES_FILE, 'r') as f:
            reader = csv.reader(f)
            next(reader) 
            for i in reader:
                try:
                    expense_id = int(i[0])  
                    if expense_id > max_id:
                        max_id = expense_id  
                except:
                    pass
    return max_id + 1 
# This function reads all users from the CSV file Returns a dictionary where key is user_id and value is password
def read_users():
    users = {}  
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            reader = csv.reader(f)
            next(reader) 
            for i in reader:
                users[i[0]] = i[1] 
    return users
# This function adds a new user to the CSV file
def write_user(user_id, password):
    with open(USERS_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([user_id, password])
# This function checks if a user_id already exists We need this to prevent duplicate usernames during signup
def user_exists(user_id):
    users = read_users()  
    return user_id in users 
# This function checks if the login credentials are correct
def verify_login(user_id, password):
    users = read_users()  
    if user_id in users:  
        return users[user_id] == password 
    return False  # User doesn't exist
# This function reads the budget for a specific user
def read_budget(user_id):
    if os.path.exists(BUDGETS_FILE):
        with open(BUDGETS_FILE, 'r') as f:
            reader = csv.reader(f)
            next(reader) 
            for i in reader:
                if i[0] == user_id: 
                    return float(i[1]) 
    return 0.0  
# This function saves or updates a user's budget
def write_budget(user_id, budget):
    budgets = []  
    found = False  # Track if we found this user's existing budget   
    if os.path.exists(BUDGETS_FILE):
        with open(BUDGETS_FILE, 'r') as f:
            reader = csv.reader(f)
            next(reader)  
            for i in reader:
                if i[0] == user_id:  
                    budgets.append([user_id, str(budget)]) 
                    found = True
                else:
                    budgets.append(i)    
    # If user doesn't have a budget yet, add a new one
    if not found:
        budgets.append([user_id, str(budget)])  
    # Write all budgets back to file
    with open(BUDGETS_FILE, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['user_id', 'budget']) 
        writer.writerows(budgets) 
# This function reads all expenses for a specific user
def read_expenses(user_id):
    expenses = []  
    if os.path.exists(EXPENSES_FILE):
        with open(EXPENSES_FILE, 'r') as f:
            reader = csv.reader(f)
            next(reader)
            for i in reader:
                if i[1] == user_id:  
                    expense = {
                        'expense_id': i[0],   
                        'user_id': i[1],       
                        'date': i[2],           
                        'category': i[3],      
                        'amount': i[4],         
                        'note': i[5]           
                    }
                    expenses.append(expense)  
    return expenses
# This function adds a new expense to the CSV file
def write_expense(user_id, date, category, amount, note):
    expense_id = get_next_expense_id() 
    with open(EXPENSES_FILE, 'a', newline='') as f: 
        writer = csv.writer(f)
        writer.writerow([expense_id, user_id, date, category, amount, note])

# This function updates an existing expense
def update_expense(expense_id, user_id, date, category, amount, note):
    expenses = []  
    if os.path.exists(EXPENSES_FILE):
        with open(EXPENSES_FILE, 'r') as f:
            reader = csv.reader(f)
            next(reader) 
            for i in reader:
                if i[0] == expense_id and i[1] == user_id:
                    expenses.append([expense_id, user_id, date, category, amount, note])
                else:
                    expenses.append(i)       
        # Write all expenses back to file
        with open(EXPENSES_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['expense_id', 'user_id', 'date', 'category', 'amount', 'note'])
            writer.writerows(expenses)
# This function deletes an expense from the CSV file
def delete_expense(expense_id, user_id):
    expenses = [] 
    if os.path.exists(EXPENSES_FILE):
        with open(EXPENSES_FILE, 'r') as f:
            reader = csv.reader(f)
            next(reader)
            for i in reader:
                if i[0] != expense_id or i[1] != user_id:
                    expenses.append(i)
        with open(EXPENSES_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['expense_id', 'user_id', 'date', 'category', 'amount', 'note'])
            writer.writerows(expenses)
# This function calculates the total amount spent by a user
def calculate_monthly_total(user_id):
    expenses = read_expenses(user_id) 
    total = 0.0
    for i in expenses:
        total = total + float(i['amount']) 
    return total
# This function checks if a user is logged in if'user_id' exists in the session
def is_logged_in():
    return 'user_id' in session

# Routes are URLs that users can visit Home page 
@app.route('/')
def home():
    return render_template('home.html') 

# Signup page - where new users create an account
@app.route('/signup', methods=['GET', 'POST'])
def signup(): 
    if request.method == 'POST':
        user_id = request.form.get('user_id', '').strip()  # Get username, remove spaces
        password = request.form.get('password', '').strip()  # Get password, remove spaces
        if not user_id or not password:
            return render_template('signup.html', error='User ID and password are required')       
        if user_exists(user_id):
            return render_template('signup.html', error='User ID already exists')
        write_user(user_id, password)
        return render_template('signup.html', success='Account created successfully! Please login.')    
      # If user just visited the page (GET request), show the signup form
    return render_template('signup.html')

# Login page - where users log into their account
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_id = request.form.get('user_id', '').strip()
        password = request.form.get('password', '').strip()
        if not user_id or not password:
            return render_template('login.html', error='User ID and password are required')       
        if verify_login(user_id, password):
            session['user_id'] = user_id  
            return redirect(url_for('dashboard')) 
        else:
            return render_template('login.html', error='Invalid credentials')    
    return render_template('login.html')

# Logout - removes user from session and sends them to home page
@app.route('/logout')
def logout():
    session.pop('user_id', None)  # Remove user_id from session
    return redirect(url_for('home')) 

# Dashboard - the main page after login where users see their expenses
@app.route('/dashboard')
def dashboard():
    if not is_logged_in():
        return redirect(url_for('login'))   
    user_id = session['user_id']  
    budget = read_budget(user_id)  
    total_expenses = calculate_monthly_total(user_id) 
    remaining = budget - total_expenses 
    expenses = read_expenses(user_id)  
    today = datetime.now().strftime('%Y-%m-%d')     
    return render_template('dashboard.html', 
                         user_id=user_id,
                         budget=budget,
                         total_expenses=total_expenses,
                         remaining=remaining,
                         expenses=expenses,
                         today=today)

# Set budget - allows user to set or update their monthly budget
@app.route('/set_budget', methods=['POST'])
def set_budget():
    if not is_logged_in():
        return redirect(url_for('login'))   
    user_id = session['user_id']
    budget_str = request.form.get('budget', '0')  
    try:
        budget = float(budget_str) 
        if budget < 0:
            budget = 0.0  
        write_budget(user_id, budget) 
    except:
        pass   
    return redirect(url_for('dashboard')) 

# Add expense - allows user to add a new expense
@app.route('/add_expense', methods=['POST'])
def add_expense():
    if not is_logged_in():
        return redirect(url_for('login'))
    user_id = session['user_id']
    date = request.form.get('date', '').strip()
    category = request.form.get('category', '').strip()
    amount_str = request.form.get('amount', '0').strip()
    note = request.form.get('note', '').strip()
    error = None
    success = None
    if not date or not category or not amount_str:
        error = 'Date, category, and amount are required'
    else:
        try:
            amount = float(amount_str)  
            if amount < 0:
                error = 'Amount must be positive'
            else:
                write_expense(user_id, date, category, amount, note)
                success = 'Expense added successfully!'
        except ValueError:
            error = 'Invalid amount' 
    budget = read_budget(user_id)
    total_expenses = calculate_monthly_total(user_id)
    remaining = budget - total_expenses
    expenses = read_expenses(user_id)
    today = datetime.now().strftime('%Y-%m-%d')
    return render_template(
        'dashboard.html',
        user_id=user_id,
        budget=budget,
        total_expenses=total_expenses,
        remaining=remaining,
        expenses=expenses,
        today=today,
        error=error,
        success=success )

# Edit expense - allows user to edit an existing expense
@app.route('/edit_expense/<expense_id>', methods=['GET', 'POST'])
def edit_expense(expense_id):
    if not is_logged_in():
        return redirect(url_for('login'))   
    user_id = session['user_id']
    expenses = read_expenses(user_id) 
    expense = None   
    for i in expenses:
        if i['expense_id'] == expense_id:
            expense = i
            break  
    if not expense:
        return redirect(url_for('dashboard'))   
    if request.method == 'POST':
        date = request.form.get('date', '').strip()
        category = request.form.get('category', '').strip()
        amount_str = request.form.get('amount', '0').strip()
        note = request.form.get('note', '').strip()
        if not date or not category or not amount_str:
            error = 'Date, category, and amount are required'
        else:
            try:
                amount = float(amount_str)
                if amount < 0:
                    error = 'Amount must be positive'
                else:
                    update_expense(expense_id, user_id, date, category, amount, note) 
                    return redirect(url_for('dashboard')) 
            except:
                error = 'Invalid amount'
        return render_template('edit_expense.html',
                             user_id=user_id,
                             expense=expense,
                             error=error)
    return render_template('edit_expense.html', user_id=user_id, expense=expense)

# Delete expense - allows user to delete an expense
@app.route('/delete_expense/<expense_id>', methods=['POST'])
def delete_expense_route(expense_id):
    if not is_logged_in():
        return redirect(url_for('login'))    
    user_id = session['user_id']
    delete_expense(expense_id, user_id)  
    return redirect(url_for('dashboard')) 

# This runs when the program starts
if __name__ == '__main__':
    check_csv_files()  
    app.run()  # Start the web server