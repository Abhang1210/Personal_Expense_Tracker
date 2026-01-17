from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import csv
import os
from datetime import datetime, timedelta

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

CSV_FILE = "Financial_Year_Expense.csv"


def write_expense(date, category, description, amount):
    write_header = not os.path.exists(CSV_FILE) or os.stat(CSV_FILE).st_size == 0
    with open(CSV_FILE, mode="a", newline="") as file:
        writer = csv.writer(file)
        if write_header:
            writer.writerow(["Date", "Category", "Description", "Amount"])
        writer.writerow([date, category, description, amount])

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
    else:
        return None, None

def read_expenses_by_date_range(start_date, end_date):
    if not os.path.exists(CSV_FILE):
        return []
    filtered = []
    with open(CSV_FILE, newline="") as file:
        reader = csv.reader(file)
        next(reader)  # Skip header
        for row in reader:
            try:
                row_date = datetime.strptime(row[0], "%Y-%m-%d").date()
                if start_date <= row_date <= end_date:
                    filtered.append(row)
            except Exception:
                continue
    return filtered


@app.get("/", response_class=HTMLResponse)
def index(request: Request, filter: str = "TODAY"):
    start_date, end_date = get_date_range(filter)
    expenses = read_expenses_by_date_range(start_date, end_date) if start_date else []
    return templates.TemplateResponse("index.html", {
        "request": request,
        "expenses": expenses,
        "selected_filter": filter
    })

@app.post("/add")
def add_expense(
    description: str = Form(...),
    amount: float = Form(...),
    category: str = Form(...),
    date: str = Form(None)
):
    if not date:
        date = datetime.now().date()
    write_expense(date, category, description, amount)
    return RedirectResponse("/", status_code=303)
