from flask import Flask, request, redirect, jsonify
from tracker import total_figures, tax_year, week_figures, entries, add_entry, db, add_cost, costs
from datetime import date
from agent import answer_question

app = Flask(__name__)

STYLE = "<style>body { font-family: Arial, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 16px; line-height: 1.6; background: #f4f6f8; color: #1f2933; } h1 { color: #1f3b57; } a { color: #1a7f5a; font-weight: bold; } .cards { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 24px; } .card { flex: 1; min-width: 150px; background: white; border-radius: 10px; padding: 16px; box-shadow: 0 1px 4px rgba(0,0,0,0.1); } .label { font-size: 14px; color: #6b7280; } .value { font-size: 24px; font-weight: bold; }</style>"
STYLE = STYLE + "<style>table { width: 100%; border-collapse: collapse; background: white; box-shadow: 0 1px 4px rgba(0,0,0,0.1); } th, td { padding: 10px 14px; text-align: left; border-bottom: 1px solid #e5e7eb; } th { background: #1f3b57; color: white; }</style>"
STYLE = STYLE + "<style>.row { display: flex; align-items: center; gap: 10px; margin: 6px 0; } .wk { width: 70px; font-size: 14px; } .track { flex: 1; background: #e5e7eb; border-radius: 4px; height: 18px; } .bar { background: #1a7f5a; height: 18px; border-radius: 4px; } .amt { width: 70px; text-align: right; font-size: 14px; }</style>"
STYLE = STYLE + "<style>.addform { background: white; padding: 16px; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.1); display: flex; flex-wrap: wrap; gap: 10px; align-items: center; } input { padding: 6px; border: 1px solid #ccc; border-radius: 6px; width: 130px; } button { background: #1a7f5a; color: white; border: none; padding: 8px 18px; border-radius: 6px; font-weight: bold; cursor: pointer; }</style>"
STYLE = STYLE + "<style>.top { display: flex; justify-content: space-between; align-items: center; } .who { text-align: right; font-size: 14px; color: #6b7280; }</style>"

ROBOT = """
<style>
#robot-btn { position: fixed; bottom: 20px; right: 20px; width: 60px; height: 60px; border-radius: 50%; background: #1f3b57; font-size: 30px; padding: 0; box-shadow: 0 2px 8px rgba(0,0,0,0.3); }
#chat { display: none; position: fixed; bottom: 90px; right: 20px; width: 320px; max-width: 90%; background: white; border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,0.25); padding: 12px; }
#messages { height: 260px; overflow-y: auto; font-size: 14px; margin-bottom: 8px; }
.bot { background: #eef2f7; padding: 8px; border-radius: 8px; margin: 6px 0; }
.me { background: #1a7f5a; color: white; padding: 8px; border-radius: 8px; margin: 6px 0; text-align: right; }
#question { width: 190px; }
.chat-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
#close-btn { background: none; color: #6b7280; font-size: 18px; padding: 0 6px; }
</style>
<button id="robot-btn" onclick="toggleChat()">🤖</button>
<div id="chat">
  <div class="chat-top"><b>Assistant</b><button id="close-btn" onclick="toggleChat()">✕</button></div>
  <div id="messages">
    <div class="bot">Hi, I'm your assistant. This page shows your income, expenses, profit and estimated tax for this tax year, a chart of profit by week, and every week in a table. Ask me things like: what did I earn in week 34? or what are my totals?</div>
  </div>
  <input id="question" placeholder="Ask a question" onkeydown="if (event.key === 'Enter') sendQuestion()">
  <button onclick="sendQuestion()">Send</button>
</div>
<script>
function toggleChat() {
  const chat = document.getElementById("chat");
  if (chat.style.display === "block") {
    chat.style.display = "none";
  } else {
    chat.style.display = "block";
  }
}

async function sendQuestion() {
  const box = document.getElementById("question");
  const question = box.value;
  if (question === "") {
    return;
  }
  addMessage(question, "me");
  box.value = "";
  const form = new FormData();
  form.append("question", question);
  const response = await fetch("/ask", { method: "POST", body: form });
  const data = await response.json();
  addMessage(data.answer, "bot");
}

function addMessage(text, who) {
  const div = document.createElement("div");
  div.className = who;
  div.textContent = text;
  const messages = document.getElementById("messages");
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
}
</script>
"""

@app.route("/")
def home():
    income, expenses, profit, tax = total_figures()
    profile = db.execute("SELECT name, ni_number FROM profile").fetchone()
    page = STYLE + '<div class="top">' + f"<h1>Tax year {tax_year}</h1>"
    if profile:
        page = page + f'<div class="who"><b>{profile[0]}</b><br>NI: {profile[1]}</div>'
    page = page + "</div>"
    page = page + '<div class="cards">'
    page = page + f'<div class="card"><div class="label">Income</div><div class="value">£{income:.2f}</div></div>'
    page = page + f'<div class="card"><div class="label">Expenses</div><div class="value">£{expenses:.2f}</div></div>'
    page = page + f'<div class="card"><div class="label">Profit</div><div class="value">£{profit:.2f}</div></div>'
    page = page + f'<div class="card"><div class="label">Tax (est)</div><div class="value">£{tax:.2f}</div></div>'
    page = page + '</div>'
    costs_total = 0
    for c in costs:
        if c["tax_year"] == tax_year:
            costs_total = costs_total + c["amount"]
    page = page + f'<p><a href="/costs">Yearly costs (£{costs_total:.2f})</a></p>'
    page = page + '<h2>Add an entry</h2><form method="post" action="/add" class="addform">Date <input type="date" name="date" required> Income <input type="number" step="0.01" min="0" name="income" required> Expenses <input type="number" step="0.01" min="0" name="expenses" required> <button type="submit">Save</button></form>'
    page = page + '<h2>Add a yearly cost</h2><form method="post" action="/add-cost" class="addform">Name <input name="name" placeholder="e.g. Insurance" required> Amount <input type="number" step="0.01" min="0" name="amount" required> <button type="submit">Save</button></form>'

    weeks = []
    for e in entries:
        if e["tax_year"] == tax_year and e["week"] not in weeks:
            weeks.append(e["week"])
    weeks.sort()

    best = 1
    for w in weeks:
        w_income, w_expenses, w_profit = week_figures(w)
        if w_profit > best:
            best = w_profit

    page = page + "<h2>Profit by week</h2>"
    for w in weeks:
        w_income, w_expenses, w_profit = week_figures(w)
        width = max(w_profit, 0) / best * 100
        page = page + f'<div class="row"><span class="wk">Week {w}</span><div class="track"><div class="bar" style="width: {width:.0f}%"></div></div><span class="amt">£{w_profit:.0f}</span></div>'
    page = page + "<h2>All weeks</h2>"

    page = page + "<table><tr><th>Week</th><th>Income</th><th>Expenses</th><th>Profit</th></tr>"
    for w in weeks:
        w_income, w_expenses, w_profit = week_figures(w)
        page = page + f'<tr><td><a href="/week/{w}">Week {w}</a></td><td>£{w_income:.2f}</td><td>£{w_expenses:.2f}</td><td>£{w_profit:.2f}</td></tr>'
    page = page + "</table>"
    page = page + ROBOT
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

@app.route("/add", methods=["POST"])
def add():
    entry_date = date.fromisoformat(request.form["date"])
    income = float(request.form["income"])
    expenses = float(request.form["expenses"])
    add_entry(entry_date, income, expenses)
    return redirect("/")

@app.route("/ask", methods=["POST"])
def ask():
    question = request.form["question"]
    answer = answer_question(question, web=True)
    return jsonify({"answer": answer})

@app.route("/add-cost", methods=["POST"])
def add_cost_page():
    add_cost(request.form["name"], float(request.form["amount"]))
    return redirect("/")

@app.route("/costs")
def costs_page():
    page = STYLE + "<h1>Yearly costs</h1>"
    page = page + "<table><tr><th>Cost</th><th>Amount</th></tr>"
    total = 0
    for c in costs:
        if c["tax_year"] == tax_year:
            page = page + f"<tr><td>{c['name']}</td><td>£{c['amount']:.2f}</td></tr>"
            total = total + c["amount"]
    page = page + f"<tr><th>Total</th><th>£{total:.2f}</th></tr></table>"
    page = page + '<p><a href="/">Back to the dashboard</a></p>'
    return page

app.run(debug=True)