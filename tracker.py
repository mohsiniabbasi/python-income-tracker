from datetime import datetime, date, timedelta
import sqlite3
import os

PERSONAL_ALLOWANCE = 12570
BASIC_RATE = 0.20
NI_RATE = 0.06
BASIC_BAND = 37700
HIGHER_RATE = 0.40
NI_HIGHER_RATE = 0.02

def ask_amount(question):

    while True:
        try:
            amount = float(input(question))
            return amount
        except ValueError:
            print("Invalid input. Please numbers only.")

def week_figures(week_number):
    week_income = 0
    week_expenses = 0
    for e in entries:
        if e["week"] == week_number and e["tax_year"] == tax_year:
            week_income = week_income + e["income"]
            week_expenses = week_expenses + e["expenses"]
    week_profit = week_income - week_expenses
    return week_income, week_expenses, week_profit

def show_week(week_number):
    week_income, week_expenses, week_profit = week_figures(week_number)
    print(f"Week number {week_number} Income: £{week_income:.2f}, Expenses: £{week_expenses:.2f}, Profit: £{week_profit:.2f}")

def work_out_tax(total_profit, week):
    allowance_so_far = PERSONAL_ALLOWANCE * week / 52
    taxable = total_profit - allowance_so_far
    if taxable < 0:
        taxable = 0
    basic_band_so_far = BASIC_BAND * week / 52
    if taxable <= basic_band_so_far:
        tax_estimate = taxable * (BASIC_RATE + NI_RATE)
    else:
        basic_tax = basic_band_so_far * (BASIC_RATE + NI_RATE)
        higher_tax = (taxable - basic_band_so_far) * (HIGHER_RATE + NI_HIGHER_RATE)
        tax_estimate = basic_tax + higher_tax
    return tax_estimate

def total_figures():
    total_income = 0
    total_expenses = 0
    for e in entries:
        if e["tax_year"] == tax_year:
            total_income = total_income + e["income"]
            total_expenses = total_expenses + e["expenses"]
    total_costs = 0
    for c in costs:
        if c["tax_year"] == tax_year:
            total_costs = total_costs + c["amount"]
    total_profit = total_income - total_expenses - total_costs
    tax_estimate = work_out_tax(total_profit, week)

    return total_income, total_expenses, total_profit, tax_estimate

def show_total():
    total_income, total_expenses, total_profit, tax_estimate = total_figures()
    print(f"Tax Year {tax_year} so far: Income: £{total_income:.2f}, Expenses: £{total_expenses:.2f}, Profit: £{total_profit:.2f}, Tax Estimate: £{tax_estimate:.2f}")
    
def day_figures(chosen_date):
    day_income = 0
    day_expenses = 0
    for e in entries:
        if e["date"] == chosen_date:
            day_income = day_income + e["income"]
            day_expenses = day_expenses + e["expenses"]
    day_profit = day_income - day_expenses
    return day_income, day_expenses, day_profit

def show_day(chosen_date):
    day_income, day_expenses, day_profit = day_figures(chosen_date)
    print(f"Date {chosen_date} Income: £{day_income:.2f}, Expenses: £{day_expenses:.2f}, Profit: £{day_profit:.2f}")

def show_all_weeks():
    weeks= []
    for e in entries:
        if e["week"] not in weeks:
            weeks.append(e["week"])
    weeks.sort()
    if len(weeks) == 0:
        print("No entries found. Choose 1 to add one.")
    for w in weeks:
        show_week(w)

def month_label(date_text):
    month = date_text[:7]
    if date_text[5:7] == "04":
        day = int(date_text[8:10])
        if day < 6:
            month = month + " (1-5)"
        else:            
            month = month + " (6-30)"
    return month

def show_all_months():
    months= []
    for e in entries:
        if month_label(e["date"]) not in months:
            months.append(month_label(e["date"]))
    months.sort()
    if months == []:
        print("No entries found. Choose 1 to add one.")
    for m in months:
        show_month(m)

def show_month(month):
    month_income = 0
    month_expenses = 0
    for e in entries:
        if month_label(e["date"]) == month:
            month_income = month_income + e["income"]
            month_expenses = month_expenses + e["expenses"]
    month_profit = month_income - month_expenses
    print(f"Month {month} Income: £{month_income:.2f}, Expenses: £{month_expenses:.2f}, Profit: £{month_profit:.2f}")

def add_entry(entry_date, income, expenses):
    entry_week, entry_tax_year = week_and_tax_year(entry_date)
    profit = income - expenses
    entry = {"date": str(entry_date), "week": entry_week, "tax_year": entry_tax_year, "income": income, "expenses": expenses, "profit": profit}
    entries.append(entry)
    db.execute("INSERT INTO entries (date, week, tax_year, income, expenses, profit) VALUES (?, ?, ?, ?, ?, ?)", (str(entry_date), entry_week, entry_tax_year, income, expenses, profit))
    db.commit()
    return entry

def add_cost(cost_name, cost_amount):
    cost = {"tax_year": tax_year, "name": cost_name, "amount": cost_amount}
    costs.append(cost)
    db.execute("INSERT INTO costs (tax_year, name, amount) VALUES (?, ?, ?)", (tax_year, cost_name, cost_amount))
    db.commit()
    return cost

def show_costs():
    this_year = []
    for c in costs:
        if c["tax_year"] == tax_year:
            this_year.append(c)
    if this_year == []:
        print("No costs recorded for this tax year. Choose 6 to add one")
    number = 1
    for c in this_year:
        print(f"{number}. {c['name']}: £{c['amount']:.2f}")
        number = number + 1
    return this_year

def delete_cost(this_year, pick):
    if pick < 1 or pick > len(this_year):
        print("No cost with that number.")
        return
    cost = this_year[pick - 1]
    costs.remove(cost)
    db.execute("DELETE FROM costs WHERE tax_year = ? AND name = ? AND amount = ?", (cost["tax_year"], cost["name"], cost["amount"]))
    db.commit()
    print(f"Deleted cost '{cost['name']}.")
    
def ask_yearly_costs():
    for c in costs:
        if c["tax_year"] == tax_year:
            return
    print(f"No costs recorded for this tax year {tax_year} yet.")
    last_year = []
    for c in costs:
        if c["tax_year"] == tax_year - 1:
            last_year.append(c["name"])
    for cost_name in last_year:
        cost_amount = ask_amount(f"{cost_name} this year (0 if you no longer have it): £")
        if cost_amount > 0:
            add_cost(cost_name, cost_amount)
    if last_year != []:
        print("Now add any new costs for this tax year.")
    while True:
        choice = input(f"Type a cost and amount, like Insurance 1200, or done to finish: ")
        if choice.lower() == "done":
            break
        try:
            cost_name, cost_amount = choice.rsplit(" ", 1)
            add_cost(cost_name, abs(float(cost_amount)))
        except ValueError:
            print("Please type a name then a number, like Road tax 190.")

def week_and_tax_year(any_date):
  
    #tax_year_start = date(2026, 4, 6)
    if any_date >= date(any_date.year, 4, 6):
        tax_year_start = date(any_date.year, 4, 6)
    else:
        tax_year_start = date(any_date.year - 1, 4, 6)
    days = (any_date - tax_year_start).days
    week = days // 7 + 1
    tax_year = tax_year_start.year
    return week, tax_year

def missing_dates():
    saved_dates = []
    for e in entries:
        if e["tax_year"] == tax_year:
            saved_dates.append(e["date"])

    saved_dates.sort()
    if saved_dates == []:
        return []
    check_date = date.fromisoformat(saved_dates[0])
    missing = []
    while check_date < today:
        if str(check_date) not in saved_dates:
            missing.append(check_date)
        check_date = check_date + timedelta(days=1)
    return missing

today = datetime.now().date()
week, tax_year = week_and_tax_year(today)

db = sqlite3.connect(os.getenv("TRACKER_DB", "tracker.db"), check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS entries (date TEXT, week INTEGER, tax_year INTEGER, income REAL, expenses REAL, profit REAL)")
db.execute("CREATE TABLE IF NOT EXISTS costs (tax_year INTEGER, name TEXT, amount REAL)")
db.execute("CREATE TABLE IF NOT EXISTS profile (name TEXT, ni_number TEXT)")
db.commit()

entries = []
for row in db.execute("SELECT date, week, tax_year, income, expenses, profit FROM entries"):
    entries.append({"date": row[0], "week": row[1], "tax_year": row[2], "income": row[3], "expenses": row[4], "profit": row[5]})

costs = []
for row in db.execute("SELECT tax_year, name, amount FROM costs"):
    costs.append({"tax_year": row[0], "name": row[1], "amount": row[2]})

if __name__ == "__main__":
    ask_yearly_costs()
    while True:
        show_total()
        print("1--- Add today's income and expenses: ")
        print("2--- Which week number you want to see: ")
        print("3--- Enter a date (yyyy-mm-dd) to see that day's figures: ")
        print("4--- Show all weeks: ")
        print("5--- Show all months: ")
        print("6--- Add a yearly cost: ")
        print("7--- Show yearly costs: ")
        print("8--- Delete a yearly cost: ")
        print("x--- Exit: ")
        choice = input("Choose: ")
        if choice == "1":
            daily_income = ask_amount("Enter your today's income: £")
            daily_expenses = ask_amount("Enter your today's expenses: £")
            entry = add_entry(today, daily_income, daily_expenses)
            print(f"Date: {today}, Week: {week}, Daily Profit: £{entry['profit']:.2f}")
            
            print("Entry saved to the database")
            print("This week so far: ")
            show_week(week)

        elif choice == "2":
            choose = int(ask_amount("Enter the week number : "))
            show_week(choose)
        elif choice == "3":
            chosen_date = input("Enter a date (yyyy-mm-dd): ")
            show_day(chosen_date)
        elif choice == "4":
            show_all_weeks()
        elif choice == "5":
            show_all_months()
        elif choice == "6":
            cost_name = input("Enter the name of the expense: ")
            cost_amount = ask_amount("Enter the amount of the expense: £")
            cost = add_cost(cost_name, cost_amount)
            print(f"Cost '{cost_name}' of £{cost_amount:.2f} added for tax year {tax_year}.")
        elif choice == "7":
            show_costs()
        elif choice == "8":
            this_year = show_costs()
            if this_year != []:
                pick = int(ask_amount("Enter the number of the cost to delete: "))
                delete_cost(this_year, pick)
        elif choice == "x":
            break
        else:
            print("Invalid choice. Please select 1, 2, 3, 4, 5, 6, 7, 8, x.")