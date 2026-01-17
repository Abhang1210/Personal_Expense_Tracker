import csv
from datetime import datetime, timedelta
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

FileName = "Financial_Year_Expense.csv"

# Function to add an expense
def add_expense():
    description = input("Enter description: ")
    amount = float(input("Enter amount: "))
    category = input("Enter the Category of Expense: ")
    date = input("Enter the date in YYYY-MM-DD: or press Enter For Today: ")
    if not date:
        date = datetime.now().date()
    else:
        date = datetime.strptime(date, "%Y-%m-%d").date()

    write_header = not os.path.exists(FileName) or os.stat(FileName).st_size == 0

    with open(FileName, mode='a', newline="") as file:
        writer = csv.writer(file)
        if write_header:
            writer.writerow(["Date", "Category", "Description", "Amount"])
        writer.writerow([date, category, description, amount])
    print("Expense Added Successfully")

# Function to show all expenses
def all_expense():
    total = 0
    try:
        with open(FileName, mode='r', newline="") as file:
            rows = csv.reader(file)
            print("Date\t\tCategory\t\tDescription\t\tAmount")
            print("---------------------------------------------------------")
            for i, row in enumerate(rows):
                if i == 0:
                    continue
                try:
                    amount = float(row[3].strip())
                except ValueError:
                    print(f"Warning: Skipping invalid amount in row {i + 1}: {row[3]}")
                    continue
                print(f"{row[0]}\t\t{row[1]}\t\t{row[2]}\t\t{row[3]}")
                total += amount
            print("\nThe Total Expense is:", total)
    except FileNotFoundError:
        print("No Expense Found! Try adding one.")

# Get date range based on option
def get_date_range(option):
    today = datetime.now().date()
    if option == "TODAY":
        return today, today
    elif option == "YESTERDAY":
        return today - timedelta(days=1), today - timedelta(days=1)
    elif option == "LAST_7_DAYS":
        return today - timedelta(days=7), today - timedelta(days=1)
    elif option == "LAST_14_DAYS":
        return today - timedelta(days=14), today - timedelta(days=1)
    elif option == "THIS_MONTH":
        return today.replace(day=1), today
    elif option == "LAST_30_DAYS":
        return today - timedelta(days=30), today - timedelta(days=1)
    elif option == "LAST_MONTH":
        first_day_last_month = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
        last_day_last_month = today.replace(day=1) - timedelta(days=1)
        return first_day_last_month, last_day_last_month
    elif option == "THIS_WEEK_SUN":
        start_date = today - timedelta(days=today.weekday() + 1)
        return start_date, today
    elif option == "THIS_WEEK_MON":
        start_date = today - timedelta(days=today.weekday())
        return start_date, today
    elif option == "LAST_WEEK_SUN_SAT":
        end_date = today - timedelta(days=today.weekday() + 2)
        start_date = end_date - timedelta(days=6)
        return start_date, end_date
    elif option == "LAST_WEEK_MON_SUN":
        end_date = today - timedelta(days=today.weekday() + 1)
        start_date = end_date - timedelta(days=6)
        return start_date, end_date

# Get expenses as dataframe
def get_expense_df(start_date, end_date):
    try:
        transaction_df = pd.read_csv(FileName)
        transaction_df["Date"] = pd.to_datetime(transaction_df["Date"]).dt.date
        transaction_df["Amount"] = pd.to_numeric(transaction_df["Amount"], errors='coerce')
        Option = (transaction_df["Date"] >= start_date) & (transaction_df["Date"] <= end_date)
        month_transaction_df = transaction_df[Option]
        return month_transaction_df.dropna(subset=["Amount"])
    except FileNotFoundError:
        print("No Expense File Found! Try adding one.")
        return pd.DataFrame()

# Get pivoted daily total expense
def days_expense_df():
    try:
        df = get_expense_df(*get_date_range("option"))
        if df.empty:
            return pd.DataFrame()
        pivot_table = pd.pivot_table(df, values="Amount", index="Date", aggfunc=np.sum)
        return pivot_table
    except FileNotFoundError:
        print("No Expense File Found! Try adding one.")
        return pd.DataFrame()

# Show plot and list
def show_expense_plot(transaction_df):
    if transaction_df.empty:
        print("No Data to Show.")
        return

    # Group by date and sum
    transaction_df["Date"] = pd.to_datetime(transaction_df["Date"])
    transaction_df = transaction_df.sort_values("Date")
    daily_total_df = transaction_df.groupby("Date")["Amount"].sum().reset_index()

    total_expense = daily_total_df["Amount"].sum()

    print("\nExpenses List:")
    print("Date\t\tTotal Amount")
    print("----------------------------")
    for _, row in daily_total_df.iterrows():
        print(f"{row['Date'].date()}\t{row['Amount']}")
    print("\nThe Total Expense is:", total_expense)

    # Plot
    plt.figure(figsize=(10, 5))
    plt.plot(daily_total_df["Date"], daily_total_df["Amount"], marker='o', color='teal')
    plt.title("Daily Total Expenses")
    plt.xlabel("Date")
    plt.ylabel("Amount")
    plt.xticks(rotation=45)
    plt.grid(True)

    # Show total box
    plt.text(0.95, 0.95, f"Total: {total_expense}",
             transform=plt.gca().transAxes,
             fontsize=12,
             verticalalignment='top',
             horizontalalignment='right',
             bbox=dict(boxstyle='round,pad=0.4', facecolor='lightyellow', edgecolor='black'))

    plt.tight_layout()
    plt.show()

# Main Menu
def main():
    while True:
        print("\n========Personal Expense Tracker=======")
        print("\n 1. Add Expense \n 2. View Expense \n 3. Total Expense \n 4. Today Expense\n 5. Yesterday Expense\n 6. Last 7 Days Expense\n 7. Last 14 Days Expense\n 8. This Month Expense\n 9. Last 30 Days\n 10. Last Month\n 11. This Week Sunday\n 12. This Week Monday\n 13. Last Week Sun-Sat\n 14. Last Week Mon-Sun\n 15. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_expense()
        elif choice == "2":
            all_expense()
        elif choice == "3":
            df = get_expense_df(datetime(2000, 1, 1).date(), datetime.now().date())
            show_expense_plot(df)
        elif choice == "4":
            start_date, end_date = get_date_range("TODAY")
            df = get_expense_df(start_date, end_date)
            show_expense_plot(df)
        elif choice == "5":
            start_date, end_date = get_date_range("YESTERDAY")
            df = get_expense_df(start_date, end_date)
            show_expense_plot(df)
        elif choice == "6":
            start_date, end_date = get_date_range("LAST_7_DAYS")
            df = get_expense_df(start_date, end_date)
            show_expense_plot(df)
        elif choice == "7":
            start_date, end_date = get_date_range("LAST_14_DAYS")
            df = get_expense_df(start_date, end_date)
            show_expense_plot(df)
        elif choice == "8":
            start_date, end_date = get_date_range("THIS_MONTH")
            df = get_expense_df(start_date, end_date)
            show_expense_plot(df)
        elif choice == "9":
            start_date, end_date = get_date_range("LAST_30_DAYS")
            df = get_expense_df(start_date, end_date)
            show_expense_plot(df)
        elif choice == "10":
            start_date, end_date = get_date_range("LAST_MONTH")
            df = get_expense_df(start_date, end_date)
            show_expense_plot(df)
        elif choice == "11":
            start_date, end_date = get_date_range("THIS_WEEK_SUN")
            df = get_expense_df(start_date, end_date)
            show_expense_plot(df)
        elif choice == "12":
            start_date, end_date = get_date_range("THIS_WEEK_MON")
            df = get_expense_df(start_date, end_date)
            show_expense_plot(df)
        elif choice == "13":
            start_date, end_date = get_date_range("LAST_WEEK_SUN_SAT")
            df = get_expense_df(start_date, end_date)
            show_expense_plot(df)
        elif choice == "14":
            start_date, end_date = get_date_range("LAST_WEEK_MON_SUN")
            df = get_expense_df(start_date, end_date)
            show_expense_plot(df)
        elif choice == "15":
            break
        else:
            print("Only Enter Value From Above")

if __name__ == "__main__":
    main()
