import requests
from dotenv import load_dotenv
import os
from tracker import week_figures, day_figures, total_figures, add_entry, today, week, tax_year, missing_dates, ask_yearly_costs, add_cost, costs

load_dotenv()
gemini_key = os.getenv("GEMINI_API_KEY")

def ask_gemini(question):
    url1 = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent"
    headers = {"x-goog-api-key": gemini_key}
    body = {"contents": [{"parts": [{"text" : question}]}]}
    response = requests.post(url1, headers=headers, json=body)
    data = response.json()
    answer = data["candidates"][0]["content"]["parts"][0]["text"]
    return answer

def answer_question(question, web=False):
    choose = ("Today is " + today.strftime("%A %Y-%m-%d") + ". This is week " + str(week) + " of the tax year. "
              "Pick the tool for the question. Tools: "
              "week N (figures for tax-year week N), "
              "day YYYY-MM-DD (figures for one date), "
              "total (totals and tax estimate for this tax year), "
              "add followed by today's income and expenses as two numbers (for example: add 280 25). Income is money earned. Expenses are money spent or costs such as fuel, parking or food. Never add expenses to income. Money the user paid is never income. "
              "cost followed by the cost name and the yearly amount (for example: cost insurance 1200). Yearly costs are once-a-year bills such as insurance, MOT, road tax or council licence. "
              "costs (list this tax year's yearly costs and their total). "
              "help (questions about you, this page, or what you can do, such as who are you or can I add income here). "
              "none (anything else). "
              "Reply with the tool only, like: week 27, day 2026-10-13, total, add 280 25, cost insurance 1200, costs, help, none. "
              "Question: " + question)
    tool = ask_gemini(choose).strip().lower()
   # print("Tool chosen:", tool)
    try:
        parts = tool.split()

        if parts[0] == "week":
            income, expenses, profit = week_figures(int(parts[1]))
            answer = f"Week {parts[1]}: income £{income:.2f}, expenses £{expenses:.2f}, profit £{profit:.2f}."
        elif parts[0] == "day":
            income, expenses, profit = day_figures(parts[1])
            answer = f"{parts[1]}: income £{income:.2f}, expenses £{expenses:.2f}, profit £{profit:.2f}."
        elif parts[0] == "total":
            income, expenses, profit, tax = total_figures()
            answer = f"Tax year {tax_year} so far: income £{income:.2f}, expenses £{expenses:.2f}, profit £{profit:.2f}, estimated tax £{tax:.2f}."
        
        elif parts[0] in ["add", "cost"] and web:
            answer = "To add an entry or a yearly cost, please use the form on this page."
        
        elif parts[0] == "add":
            income = abs(float(parts[1]))
            expenses = abs(float(parts[2]))
            sure = input(f"Save today: income £{income:.2f}, expenses £{expenses:.2f}? (yes/no): ")
            if sure.lower() in ["yes", "y"]:
                entry = add_entry(today, income, expenses)
                answer = f"Saved. Today's profit: £{entry['profit']:.2f}."
            else:
                answer = "Not saved."
        elif parts[0] == "cost":
            cost_text, amount_text = tool.rsplit(" ", 1)
            cost_name = cost_text[5:]
            cost_amount = abs(float(amount_text))
            sure = input(f"Save yearly cost: {cost_name} £{cost_amount:.2f}? (yes/no): ")
            if sure.lower() in ["yes", "y"]:
                add_cost(cost_name, cost_amount)
                answer = f"Saved yearly cost: {cost_name} £{cost_amount:.2f}."
            else:
                answer = "Not saved."
        elif parts[0] == "costs":
            total = 0
            for c in costs:
                if c["tax_year"] == tax_year:
                    print(f"{c['name']}: £{c['amount']:.2f}")
                    total = total + c["amount"]
            answer = f"Total yearly costs for tax year {tax_year}: £{total:.2f} in total."
        elif parts[0] == "help":
            if web:
                answer = "I'm your income tracker assistant. Ask me about any day, any week, your totals and estimated tax, or your yearly costs. To add income and expenses, use the Add an entry form on this page."
            else:
                answer = "I'm your income tracker assistant. Ask me about any day, any week, your totals and estimated tax, or your yearly costs. To add a day, just tell me, for example: I made 280 today and spent 25 on fuel."
        else:
            answer = "I can only answer about your income records."
    except (ValueError, IndexError):
        answer = "Sorry, I didn't catch that. Please ask again."
    return answer
if __name__ == "__main__":
    print("Hi, I’m your income tracker assistant.")
    print("Add today’s income and expenses, or see a day, a week, or your totals and tax so far \n For example: I made 280 today and spent 25 on fuel")
    ask_yearly_costs()

    for missing_day in missing_dates():
        while True:
            reply = input(f"No entry for {missing_day}. Type income and expenses like 102 12, or 0 0 if you did not work: ")
            numbers = reply.split()
            try:
                day_income = abs(float(numbers[0]))
                day_expenses = abs(float(numbers[1]))
                break
            except (ValueError, IndexError):
                print("Please type two numbers, like 102 12.")
        add_entry(missing_day, day_income, day_expenses)

    while True:
        question = input("\nWhat would you like to do? (x to exit): ")
        if question == "x":
            break
        answer = answer_question(question)
        print("Agent:", answer)
