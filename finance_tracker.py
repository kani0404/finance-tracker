import csv
from datetime import date, datetime
import pandas as pd
import matplotlib.pyplot as plt
import questionary
import os

file = "expenses.csv"
budget_file = "budget.txt"

if not os.path.exists(file):
    with open(file, "w"):
        pass

def load_data():
    try:
        data = pd.read_csv(file, header=None)
        data.columns = ["Amount", "Category", "Date"]
        data["Amount"] = pd.to_numeric(data["Amount"], errors="coerce")
        data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
        return data
    except:
        return pd.DataFrame(columns=["Amount","Category","Date"])

def add_expense():
    while True:
        try:
            amount = float(input("Enter amount: "))
            if amount > 0:
                break
        except:
            print("Invalid amount")

    categories = ["Food","Travel","Shopping","Bills","Entertainment","Health","Education","Other"]

    category = questionary.select(
        "Select Category",
        choices=categories
    ).ask()

    today = date.today().isoformat()

    with open(file,"a",newline="") as f:
        writer = csv.writer(f)
        writer.writerow([amount,category,today])

    print("Expense added!")

def view_expenses():
    data = load_data()
    if data.empty:
        print("No data")
    else:
        print(data)

def total_expense():
    data = load_data()
    print("Total:",data["Amount"].sum())

def category_totals():
    data = load_data()
    totals = data.groupby("Category")["Amount"].sum()
    print(totals)

def bar_chart():
    data = load_data()
    totals = data.groupby("Category")["Amount"].sum()
    totals.plot(kind="bar")
    plt.title("Category Expense")
    plt.show()

def pie_chart():
    data = load_data()
    totals = data.groupby("Category")["Amount"].sum()
    totals.plot(kind="pie",autopct="%1.1f%%")
    plt.title("Expense Distribution")
    plt.show()

def monthly_report():
    month=int(input("Enter month: "))
    year=int(input("Enter year: "))

    data=load_data()
    filtered=data[(data["Date"].dt.month==month)&(data["Date"].dt.year==year)]

    print("Total:",filtered["Amount"].sum())

def set_budget():
    b=float(input("Enter monthly budget: "))
    with open(budget_file,"w") as f:
        f.write(str(b))
    print("Budget saved")

def check_budget():
    try:
        with open(budget_file) as f:
            budget=float(f.read())
    except:
        print("No budget set")
        return

    data=load_data()
    m=datetime.now().month
    y=datetime.now().year

    filtered=data[(data["Date"].dt.month==m)&(data["Date"].dt.year==y)]
    total=filtered["Amount"].sum()

    print("Monthly total:",total)

    if total>budget:
        print("⚠ Budget exceeded")

def dashboard():
    data=load_data()
    total=data["Amount"].sum()
    top=data.groupby("Category")["Amount"].sum().idxmax()

    print("Total:",total)
    print("Top category:",top)
    print("Recent:")
    print(data.tail())

while True:

    print("\n1 Add Expense")
    print("2 View Expenses")
    print("3 Total Expense")
    print("4 Category Totals")
    print("5 Bar Chart")
    print("6 Pie Chart")
    print("7 Monthly Report")
    print("8 Set Budget")
    print("9 Check Budget")
    print("10 Dashboard")
    print("11 Run Web Dashboard")
    print("12 Exit")

    choice=input("Enter choice: ")

    if choice=="1":
        add_expense()
    elif choice=="2":
        view_expenses()
    elif choice=="3":
        total_expense()
    elif choice=="4":
        category_totals()
    elif choice=="5":
        bar_chart()
    elif choice=="6":
        pie_chart()
    elif choice=="7":
        monthly_report()
    elif choice=="8":
        set_budget()
    elif choice=="9":
        check_budget()
    elif choice=="10":
        dashboard()
    elif choice=="11":
        os.system("streamlit run finance_web.py")
    elif choice=="12":
        break