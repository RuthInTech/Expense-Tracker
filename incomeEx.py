import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt

# Create and connect database
conn = sqlite3.connect("unibudget.db")
cursor = conn.cursor() 

# Create transaction table
cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    amount REAL,
    type TEXT,   -- 'credit' or 'expense'
    category TEXT 
)
""")
conn.commit()

# Function to add a transaction
def add_transaction(amount, trans_type, category):
    curr_date = datetime.now().strftime("%Y-%m-%d")
    cursor.execute(
        "INSERT INTO transactions(date, amount, type, category) VALUES(?,?,?,?)",
        (curr_date, amount, trans_type, category)
    )
    conn.commit()
    print(f"Added {trans_type}: {amount} birr for {category}")

# Add sample transactions
add_transaction(3000, "credit", "allowance")
add_transaction(150, "expense", "food")
add_transaction(50, "expense", "transport")

# Monthly summary
def monthly_summary():
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='credit'")
    total_credit = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='expense'")
    total_expense = cursor.fetchone()[0] or 0

    balance = total_credit - total_expense

    print("Monthly Summary")
    print(f"Total income: {total_credit} birr")
    print(f"Total Expense: {total_expense} birr")
    print(f"Remaining Balance: {balance} birr")

# Expense by category
def category_breakdown():
    cursor.execute("SELECT category, SUM(amount) FROM transactions WHERE type='expense' GROUP BY category")
    rows = cursor.fetchall()
    print("\nExpense by category:")
    for category, total in rows:
        print(f"{category}: {total} birr")

category_breakdown()

# Plot expense chart
def plot_expense():
    cursor.execute("SELECT category, SUM(amount) FROM transactions WHERE type='expense' GROUP BY category")
    rows = cursor.fetchall()

    if not rows:
        print("No expense to plot")
        return 

    categories = [row[0] for row in rows]
    amounts = [row[1] for row in rows]

    plt.pie(amounts, labels=categories, autopct='%1.1f%%')
    plt.title("Expense Breakdown")
    plt.show()

plot_expense()

# Budget alert
def budget_alert():
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='credit'")
    total_credit = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='expense'")
    total_expense = cursor.fetchone()[0] or 0

    if total_credit > 0 and total_expense >= 0.7 * total_credit:
        print("Alert: You have already spent more than 70% of your income this month!")
    else:
        print("You are within your budget.")

budget_alert()

# Menu function
def menu():
    while True:
        print("\n=== UniBudget Menu ===")
        print("1. Add Income")
        print("2. Add Expense")
        print("3. Show Monthly Summary")
        print("4. Show Category Breakdown")
        print("5. Show Expense Chart")
        print("6. Check Budget Alert")
        print("0. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            amt = float(input("Enter amount: "))
            add_transaction(amt, "credit", "income")
        elif choice == "2":
            amt = float(input("Enter amount: "))
            cat = input("Enter category (food, rent, transport, etc.): ")
            add_transaction(amt, "expense", cat)
        elif choice == "3":
            monthly_summary()
        elif choice == "4":
            category_breakdown()
        elif choice == "5":
            plot_expense()
        elif choice == "6":
            budget_alert()
        elif choice == "0":
            print("Goodbye")
            break
        else:
            print("Invalid choice!")

menu()
