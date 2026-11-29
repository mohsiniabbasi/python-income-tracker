from flask import Flask
from tracker import total_figures, tax_year, week_figures, entries

app = Flask(__name__)

STYLE = "<style>body { font-family: Arial, sans-serif; max-width: 700px; margin: 40px auto; padding: 0 16px; line-height: 1.8; } h1 { color: #1f3b57; } a { color: #1a7f5a; font-weight: bold; }</style>"

@app.route("/")
def home():
    income, expenses, profit, tax = total_figures()
    page = STYLE + f"<h1>Tax year {tax_year}</h1>"
    page = page + f"<p>Income £{income:.2f} | Expenses £{expenses:.2f} | Profit £{profit:.2f} | Tax (est) £{tax:.2f}</p>"

    weeks = []
    for e in entries:
        if e["tax_year"] == tax_year and e["week"] not in weeks:
            weeks.append(e["week"])
    weeks.sort()

    for w in weeks:
        page = page + f'<a href="/week/{w}">Week {w}</a><br>'
    return page

@app.route("/week/<int:week_number>")
def week_page(week_number):
    income, expenses, profit = week_figures(week_number)
    page = STYLE + f"<h1>Week {week_number}</h1>"
    page = page + f"<p>Income £{income:.2f} | Expenses £{expenses:.2f} | Profit £{profit:.2f}</p>"

    for e in entries:
        if e["tax_year"] == tax_year and e["week"] == week_number:
            page = page + f"{e['date']}: income £{e['income']:.2f}, expenses £{e['expenses']:.2f}, profit £{e['profit']:.2f}<br>"

    page = page + '<p><a href="/">Back to all weeks</a></p>'
    return page

app.run(debug=True)