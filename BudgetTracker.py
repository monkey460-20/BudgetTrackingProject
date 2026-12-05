"""
Name: Joel Tsang, Manraj Singh, Sam Ly, Artin Ohanian
ID: 017999839, 018817721, 016723759, 016852004
Class: CS2520.01
Group project

"""

import json
import math
import os
from datetime import datetime

dataFile = "pocketledgerData.json"
warningThreshold = 0.80  # warns when 80% of a category budget is used

defaultCategories = ["Food","Rent","Transportation","Entertainment","Utilities","Health","Shopping","Other",]

# ---------------------------------------------------------------------------
# This is basically where all the data is stored so the program actually remember your budget and stuff


def loadData():
    """Load saved data from disk, or return an empty structure."""
    if os.path.exists(dataFile):
        try:
            with open(dataFile, "r", encoding="utf-8") as f:
                data = json.load(f)
            data.setdefault("transactions", {})
            data.setdefault("budgets", {})
            data.setdefault("nextID", 1)
            if isinstance(data["transactions"], list):
                data["transactions"] = {str(t["id"]): t for t in data["transactions"]}
            if data["transactions"]:
                highest = max(int(k) for k in data["transactions"])
                data["nextID"] = max(data["nextID"], highest + 1)
            return data
        except (ValueError, OSError):
            print("Warning: could not read data file. Starting fresh.")
    return {"transactions": {}, "budgets": {}, "nextID": 1}


def saveData(data):
    """Write data to disk."""
    try:
        with open(dataFile, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError as e:
        print(f"Error: could not save data ({e}).")


# ---------------------------------------------------------------------------
# addTransaction
# delete transaction
# ---------------------------------------------------------------------------
def getTransaction(data, kind):
    """Prompts the user to input the details of a transaction"""
    category = "Income" if kind == "income" else chooseCategory(data)
    amount = getAmount()
    desc = input("Enter description: ").strip()
    date = getDate(
        "Enter date in form of (YYYY-MM-DD or press enter for today): "
    )
    return category, date, amount, desc


# --------------------Input Helpers--------------------
def chooseCategory(data):
    """Let the user pick an existing category or type a new one."""
    used = {
        t["category"]
        for t in data["transactions"].values()
        if t["type"] == "expense"
    }
    categories = sorted(set(defaultCategories) | used | set(data["budgets"]))
    print("\nCategories:")
    for i, name in enumerate(categories, 1):
        print(f"  {i}. {name}")
    while True:
        raw = input("Choose a number or type a new category name: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(categories):
            return categories[int(raw) - 1]
        if raw and not raw.isdigit():
            return raw.title()
        print("Invalid choice. Try again.")


def getAmount():
    while True:
        raw = input("Enter amount: $").strip().replace("$", "").replace(",", "")
        try:
            amt = round(float(raw), 2)
        except ValueError:
            print(f"Please enter a valid number")
            continue
        if not math.isfinite(amt) or amt <= 0:
            print("Please enter a number > 0.")
            continue
        return amt


def getMonth(query):
    while True:
        raw = input(f"Month to view (YYYY-MM, blank for {query}): ").strip()
        if raw == "":
            return (
                datetime.today().strftime("%Y-%m") if query == "current" else ""  # noqa: DTZ002
            )
        try:
            return datetime.strptime(raw, "%Y-%m").strftime("%Y-%m")
        except ValueError:
            print("Use the format YYYY-MM (e.g., 2026-10).")


def getDate(prompt):
    """Prompt for a date in YYYY-MM-DD format. Blank means today."""
    while True:
        raw = input(prompt).strip()
        if raw == "":
            return datetime.now().strftime("%Y-%m-%d")
        try:
            return datetime.strptime(raw, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            print("Use the format YYYY-MM-DD (e.g., 2026-10-29).")


# --------------------Core features--------------------
def monthSpending(data, month, category):
    return sum(
        t["amount"]
        for t in data["transactions"].values()
        if t["type"] == "expense"
        and t["category"] == category
        and t["date"].startswith(month)
    )


def monthlyReport(data):
    """Generate a summary report for a month."""
    print("\n--- Monthly Report ---")
    month = getMonth("current")
    items = [
        t for t in data["transactions"].values() if t["date"].startswith(month)
    ]
    if not items:
        print(f"No transactions recorded for {month}.")
        return

    income = sum(t["amount"] for t in items if t["type"] == "income")
    expenses = sum(t["amount"] for t in items if t["type"] == "expense")
    net = income - expenses

    print(f"\n===== Report for {month} =====")
    print(f"Total income:    ${income:,.2f}")
    print(f"Total expenses:  ${expenses:,.2f}")
    print(f"Net savings:     ${net:,.2f}" + ("  (deficit)" if net < 0 else ""))
    if income > 0:
        print(f"Savings rate:    {net / income * 100:.1f}%")

    by_category = {}
    for t in items:
        if t["type"] == "expense":
            by_category[t["category"]] = (
                by_category.get(t["category"], 0) + t["amount"]
            )

    if by_category:
        print("\nSpending by category:")
        for category, total in sorted(by_category.items(), key=lambda x: -x[1]):
            share = total / expenses * 100
            line = f"  {category:<16} ${total:>10,.2f}  ({share:4.1f}%)"
            budget = data["budgets"].get(category)
            if budget:
                status = "OVER budget" if total > budget else "within budget"
                line += f"  [budget ${budget:,.2f}: {status}]"
            print(line)

        top = max(by_category, key=by_category.get)
        print(f"\nBiggest spending category: {top} (${by_category[top]:,.2f})")


def addTransaction(data, kind):
    """adds transaction to list of transactions"""
    category, date, amount, desc = getTransaction(data, kind)
    transID = data["nextID"]
    data["nextID"] += 1
    data["transactions"][str(transID)] = {
        "id": transID,
        "amount": amount,
        "category": category,
        "type": kind,
        "description": desc,
        "date": date,
    }
    saveData(data)
    print(f"Saved {kind}: ${amount:,.2f} in category '{category}' on {date}.")
    if kind == "expense":
        checkBudgetWarning(data, category, date)


def checkBudgetWarning(data, category, date):
    # no budget means no limit
    budget = data["budgets"].get(category, float("inf"))
    if not budget:
        return
    month = date[:7]
    spent = monthSpending(data, month, category)
    if spent > budget:
        print(f"  !! OVER BUDGET: {category} is at ${spent:,.2f} "
              f"of ${budget:,.2f} for {month} (over by ${spent - budget:,.2f}).")
    elif spent >= budget * warningThreshold:
        pct = spent / budget * 100
        print(f"  ! Heads up: {category} has used {pct:.0f}% of its "
              f"${budget:,.2f} budget for {month}.")


def viewTransactions(data):
    """Show transactions, optionally filtered by month."""
    print("\n--- Transactions ---")
    raw = getMonth("all")
    items = data["transactions"].values()
    if raw:
        items = [t for t in items if t["date"].startswith(raw)]
    if not items:
        print("No transactions found.")
        return
    items = sorted(items, key=lambda t: (t["date"], t["id"]))
    print(
        f"\n{'ID':<5}{'Date':<12}{'Type':<9}{'Category':<16}"
        f"{'Amount':>11}  Description"
    )
    print("-" * 70)
    for t in items:
        sign = "+" if t["type"] == "income" else "-"
        print(
            f"{t['id']:<5}{t['date']:<12}{t['type']:<9}{t['category']:<16}"
            f"{sign + '$' + format(t['amount'], ',.2f'):>11}  {t['description']}"
        )


def deleteTransaction(data):
    """deletes transaction given id"""
    transId = input(
        "Please enter the id of the transaction you would like to delete: "
    )
    if not transId.isdigit() or transId not in data["transactions"]:
        print("Invalid ID")
        return
    t = data["transactions"][transId]
    print(
        f"\n{'ID':<5}{'Date':<12}{'Type':<9}{'Category':<16}"
        f"{'Amount':>11}  Description"
    )
    print("-" * 70)
    sign = "+" if t["type"] == "income" else "-"
    print(
        f"{t['id']:<5}{t['date']:<12}{t['type']:<9}{t['category']:<16}"
        f"{sign + '$' + format(t['amount'], ',.2f'):>11}  {t['description']}"
    )
    confirm = input("Are you sure you would like to delete this transaction? (y/n): ").strip().lower()
    if confirm == "y":
        data["transactions"].pop(transId)
        saveData(data)
        print(f"Transaction id: ({transId}) removed successfully")
    else:
        print(f"Transaction id: ({transId}) not removed.")


def viewBudget(data):
    budgets = data["budgets"]
    if not budgets:
        print("There are currently no budgets set, please set a budget.")
        return
    month = datetime.today().strftime("%Y-%m")
    print(f"\nBudget Progress for {month}\n")
    for category, budget in sorted(budgets.items()):
        spent = monthSpending(data, month, category)
        print(
            f"{category:<16} {progressBar(spent, budget)} ${spent:,.2f} / ${budget:,.2f}"
        )


def setBudget(data):
    cata = chooseCategory(data)
    amount = getAmount()
    data["budgets"][cata] = amount
    saveData(data)


def progressBar(spent, budget, width=20):
    """Return a text progress bar for spending vs. budget."""
    ratio = spent / budget if budget else 0
    filled = min(width, int(ratio * width))
    bar = "#" * filled + "-" * (width - filled)
    flag = " OVER" if ratio > 1 else ""
    return f"[{bar}] {ratio * 100:5.1f}%{flag}"

# --------------------Additional features--------------------

def viewBalance(data):
    income = 0
    expenses = 0

    for t in data["transactions"].values():
        if t["type"] == "income":
            income += t["amount"]
        else:
            expenses += t["amount"]

    print("\n--- Total Balance ---")
    print(f"Total income: ${income:.2f}")
    print(f"Total expenses: ${expenses:.2f}")
    print(f"Remaining balance: ${income - expenses:.2f}")


def searchTransactions(data):
    keyword = input("Enter a keyword: ").strip().lower()
    found = False

    for t in data["transactions"].values():
        if keyword in t["description"].lower() or keyword in t["category"].lower():
            print(f"ID: {t['id']}")
            print(f"Description: {t['description']}")
            print(f"Category: {t['category']}")
            print(f"Amount: ${t['amount']:.2f}")
            print(f"Date: {t['date']}")
            print()
            found = True

    if found == False:
        print("No matching transactions found.")
# --------------------Main menu--------------------
MENU = """
==============================
        POCKETLEDGER
==============================
 1. Add expense
 2. Add income
 3. View transactions
 4. Delete a transaction
 5. Set a monthly budget
 6. View budget progress
 7. Monthly report
 8. View total balance
 9. Search transactions
10. Exit
"""


def main():
    data = loadData()
    print("Welcome to PocketLedger!")

    actions = {
        "1": lambda: addTransaction(data, "expense"),
        "2": lambda: addTransaction(data, "income"),
        "3": lambda: viewTransactions(data),
        "4": lambda: deleteTransaction(data),
        "5": lambda: setBudget(data),
        "6": lambda: viewBudget(data),
        "7": lambda: monthlyReport(data),
        "8": lambda: viewBalance(data),
        "9": lambda: searchTransactions(data),
    }

    while True:
        print(MENU)
        choice = input("Choose an option (1-10): ").strip()
        if choice == "10":
            saveData(data)
            print("Your data has been saved. Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid option. Please enter a number from 1 to 10.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting PocketLedger. Goodbye!")
