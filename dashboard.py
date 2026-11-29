from flask import Flask
from tracker import total_figures, tax_year

app = Flask(__name__)

@app.route("/")
def home():
    income, expenses, profit, tax = total_figures()
    return f"Tax year {tax_year} so far: income £{income:.2f}, expenses £{expenses:.2f}, profit £{profit:.2f}, estimated tax £{tax:.2f}"

app.run(debug=True)