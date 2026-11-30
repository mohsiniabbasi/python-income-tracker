# UK Self-Employed Workers' Income Tracker

Record your daily income and expenses, see how much you have earned every week, and get an estimate of the tax you owe so far.

Built for UK self-employed workers (taxi and private-hire drivers, couriers, trades) who get paid daily and want to know where they stand before the Self Assessment deadline, not after it.

There are three ways to use it:

- **Menu mode** (`tracker.py`): a numbered menu, standard library only.
- **Assistant mode** (`agent.py`): ask in plain English, e.g. *"I made 280 today and spent 25 on fuel"* or *"what did I earn last Tuesday?"*
- **Dashboard** (`dashboard.py`): a web app in your browser with your totals, a weekly profit chart, forms to add entries and yearly costs, and a built-in AI assistant.

![Dashboard](screenshots/home.png)

*Screenshots use made-up demo data (see [Demo mode](#demo-mode)), never real figures.*

## The dashboard

- **Figure cards**: income, expenses, profit and estimated tax for the tax year so far
- **Profit by week**: a bar chart built from plain HTML; the best week gets a full bar, the others are scaled to it
- **All weeks**: a table of every week; click a week to see its days
- **Add an entry**: a form that saves a day straight into the database
- **Yearly costs**: a form to add insurance, MOT and so on, and a page listing them with the total
- **Name and NI number** at the top right, read from the database, never from the code
- **AI assistant**: click 🤖 at the bottom right and ask *"what are my totals?"* or *"what did I earn in week 23?"*. It uses the same brain as the terminal assistant.

![AI assistant](screenshots/assistant.jpg)

| Yearly costs page | A week's days |
|---|---|
| ![Yearly costs](screenshots/costs.png) | ![Week page](screenshots/week.png) |

## Features

- Add your income and expenses for the day; more than one entry per day is allowed (e.g. a morning and an evening shift)
- **Missing-days catch-up**: when the assistant starts, it asks for every day since your first entry that has no record (`0 0` = didn't work)
- See the totals for any week of the tax year, or any day by date (`yyyy-mm-dd`)
- List every week and every month with income, expenses and profit
- **Yearly costs** (insurance, MOT, road tax, council licence): add, list and delete them; they come off your profit for that tax year
- Running totals for the current tax year, shown every time the menu opens
- **Estimated tax so far**, including the higher rate above £50,270
- Safe input: letters, empty replies or one number instead of two ask again instead of crashing
- **Yearly costs by chat**: tell the assistant *"my insurance cost 1200"* to save one (after a yes/no check), or ask *"what are my yearly costs?"*
- First run of a tax year asks for your yearly costs; the next year reuses last year's names and asks only the amounts
- Everything is stored in a local **SQLite database** (`tracker.db`), so nothing is lost when you close the program

## How the assistant works

The assistant is a **grounded tool-calling agent**, not a chatbot:

1. Gemini reads your question and picks **one tool**: add an entry, a day, a week, the totals, add a yearly cost, list yearly costs, or help (questions about the assistant itself).
2. **Python** works out the numbers from your own saved entries. The AI never does the maths.
3. You get a one-line answer built only from that data.

Guardrails:

- It refuses anything that isn't about your records ("I can only answer about your income records")
- Negative amounts are turned positive
- Nothing is saved until you confirm with `yes`
- If the AI's reply doesn't match a tool, it asks you again
- In the web pop-up it only answers questions; adding is done with the forms, so nothing is ever saved without you pressing Save

**One brain, two doors.** The question-answering code lives in one function, `answer_question()` in `agent.py`. The terminal assistant calls it, and the dashboard calls it through a Flask route (`/ask`) that returns JSON to a small piece of JavaScript in the page. Both always give the same answers, and the Gemini key stays on your computer; the browser never sees it.

## How it works

- **Weeks follow the UK tax year** (6 April – 5 April). Week 1 starts on 6 April, and the tax year is worked out automatically from the date.
- **April is split in two**: 1–5 April belongs to the previous tax year and 6–30 April to the new one, so the monthly list shows `2027-04 (1-5)` and `2027-04 (6-30)`.
- **Each entry stores its tax year**, so week 28 of one year is never mixed with week 28 of the next.
- **Storage (Version 3): SQLite.** Two tables, `entries` (date, week, tax_year, income, expenses, profit) and `costs` (tax_year, name, amount). Adding a day inserts one row instead of rewriting a whole file. Values are passed with `?` placeholders, never pasted into the SQL text. Deleting a cost matches tax year, name **and** amount, so two costs with the same name are never removed together.
- **Tax estimate (2026–27, England)**: the Personal Allowance (£12,570) and the basic-rate band (£37,700) are spread across the weeks so far. Profit in the basic band is charged at 26% (20% Income Tax + 6% Class 4 NI). Profit above the band is charged at 42% (40% + 2%).

## How to run

Requires Python 3.

**Menu mode** (nothing to install):

```
python tracker.py
```

```
1--- Add today's income and expenses
2--- Which week number you want to see
3--- Enter a date (yyyy-mm-dd) to see that day's figures
4--- Show all weeks
5--- Show all months
6--- Add a yearly cost
7--- Show yearly costs
8--- Delete a yearly cost
x--- Exit
```

**Assistant mode** needs a free Gemini API key:

```
python -m pip install requests python-dotenv
```

Create a file called `.env` next to `agent.py` containing:

```
GEMINI_API_KEY=your-key-here
```

Then run:

```
python agent.py
```

**Dashboard** needs Flask (plus the assistant setup above for the 🤖 pop-up):

```
python -m pip install flask
python dashboard.py
```

Then open `http://127.0.0.1:5000` in your browser. It runs only on your own computer and stays on while that terminal is open (Ctrl+C stops it). It uses the same functions as the menu and the assistant, so all three always show the same numbers. The dashboard reads the database when it starts: if you change the data outside it, restart it.

## Demo mode

Try the dashboard without your own figures. This makes `demo.db` with made-up days from 6 April to yesterday (Sundays off, expenses about 25% of income), four yearly costs, and a made-up person whose NI number uses HMRC's example format (`QQ 12 34 56 C`), never a real one:

```
python make_demo_db.py
```

Then start the dashboard on it (PowerShell):

```
$env:TRACKER_DB = 'demo.db'; python dashboard.py
```

`TRACKER_DB` tells the app which database to open; without it, it opens your real `tracker.db`. The setting lasts until that terminal is closed. The script empties the demo tables first, so it is safe to run again.

## Upgrading from the JSON version

Earlier versions saved to `entries.json` and `entries-costs.json`. To move that data into `tracker.db`, run this **once**. Running it twice copies everything twice.

```
python copy_to_db.py
```

## Run the tests

8 tests with `pytest`. Each one runs a function on fixed data and checks it against an answer worked out by hand:

- **Months**: the April split, including the edge days 5 and 6 April
- **Weeks**: 6 April is week 1 of the new tax year; 5 April is week 53 of the old one
- **Missing days**: a fake diary with a gap returns exactly the missing dates
- **Tax**: full-year profit of £30,000, £50,270 (the exact edge of the higher-rate band) and £60,000

```
python -m pip install pytest
python -m pytest
```

## Privacy

Your figures are saved in `tracker.db` on your own computer only. The database and your `.env` key are listed in `.gitignore`, so they are never uploaded to GitHub. In assistant mode, only your question and today's date are sent to Gemini. Your saved figures are not, because Python writes the answer. Your name and NI number are kept in the database too, never in the code. The screenshots in this README use demo data only.

## Limitations

The tax figure is an **estimate, not a tax return**. It does not include the 45% additional rate, the Personal Allowance taper above £100,000, or Scottish rates. Yearly costs come off in full while the allowance is spread across the weeks, so the estimate is low early in the tax year.

## Roadmap

- A settings page to enter your own name and NI number (today only the demo has one)
- Monthly pages on the dashboard
- Show each week's days in date order
- Show each yearly cost by name in the web assistant's answer (today it gives the total)

## What I learned

Functions with parameters and return values, `while` loops and menus, `if/elif/else`, input validation with `try/except`, lists and dictionaries, dates with `datetime` and `timedelta`, saving and loading JSON, moving the data into **SQLite** (`CREATE TABLE`, `INSERT`, `SELECT`, `DELETE ... WHERE`, `commit`), calling an AI API with `requests`, a web dashboard with **Flask** (routes, values in the address like `/week/<int:week_number>`, HTML and CSS, forms with **GET vs POST**, `redirect`, returning **JSON** with `jsonify`), a little **JavaScript** (`fetch`, `async`/`await`) for the chat pop-up, moving shared code into one function and guarding scripts with `if __name__ == "__main__":`, a SQLite thread setting (`check_same_thread=False`), choosing a database with an environment variable, making safe demo data with `random`, keeping secrets in `.env`, testing with `pytest`, and using Git and GitHub from the command line.

## Author

Mohsan Abasi, Pivot Bureau (Dewsbury, UK)
