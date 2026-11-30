import sqlite3
import random
from datetime import date, timedelta
from tracker import week_and_tax_year

demo = sqlite3.connect("demo.db")
demo.execute("CREATE TABLE IF NOT EXISTS entries (date TEXT, week INTEGER, tax_year INTEGER, income REAL, expenses REAL, profit REAL)")
demo.execute("CREATE TABLE IF NOT EXISTS costs (tax_year INTEGER, name TEXT, amount REAL)")
demo.execute("CREATE TABLE IF NOT EXISTS profile (name TEXT, ni_number TEXT)")
demo.execute("DELETE FROM profile")
demo.execute("INSERT INTO profile (name, ni_number) VALUES (?, ?)", ("Sam Carter", "QQ 12 34 56 C"))
demo.execute("DELETE FROM entries")
demo.execute("DELETE FROM costs")

day = date(2026, 4, 6)
while day < date.today():
    if day.weekday() != 6:
        income = random.randint(150, 320)
        expenses = round(income * 0.25)
        week, tax_year = week_and_tax_year(day)
        demo.execute("INSERT INTO entries (date, week, tax_year, income, expenses, profit) VALUES (?, ?, ?, ?, ?, ?)", (str(day), week, tax_year, income, expenses, income - expenses))
    day = day + timedelta(days=1)

demo.execute("INSERT INTO costs (tax_year, name, amount) VALUES (?, ?, ?)", (2026, "Insurance", 1400))
demo.execute("INSERT INTO costs (tax_year, name, amount) VALUES (?, ?, ?)", (2026, "Council licence", 280))
demo.execute("INSERT INTO costs (tax_year, name, amount) VALUES (?, ?, ?)", (2026, "Road tax", 195))
demo.execute("INSERT INTO costs (tax_year, name, amount) VALUES (?, ?, ?)", (2026, "MOT", 55))
demo.commit()
print("demo.db is ready")