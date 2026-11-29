import json
import os
from datetime import datetime
import math

dataFile = "pocketledgerData.json"
warningThreshold = 0.80  # warns when 80% of a category budget is used

defaultCategories = ["Food", "Rent", "Transportation", "Entertainment","Utilities", "Health", "Shopping", "Other"]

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
            return data
        except (json.JSONDecodeError, OSError):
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
def printCatgeory():
    """Prompts the user to input the details of a transaction"""
    defaultCategoriesLength = len(defaultCategories)
    print("==============================")
    print("       CHOOSE  CATEGORY       ")
    print("==============================")
    for i in range(defaultCategoriesLength):
        print(f" {i+1}. {defaultCategories[i]}")
    category = input(f"\nChoose a category (1-{defaultCategoriesLength}): ")

    if(category.isdigit() and (int(category)-1) in range(defaultCategoriesLength)):
        category = defaultCategories[int(category)-1]
    else:
        print(f"Please enter a valid number from (1-{defaultCategoriesLength})")
        return printCatgeory()
    
    amount = input("Enter amount spent/earned: ")
    try:
        amount = round(float(amount),2)
    except ValueError:
        print(f"Please enter a valid number")
        return printCatgeory()
    
    desc = input("Enter description: ")

    date = input("Enter date in form of (MM-DD-YYYY): ")
    try:
        date = datetime.strptime(date,"%m-%d-%Y").strftime("%m-%d-%Y")
    except ValueError:
        print("Invalid date, defaulting to today's date.")
        date = datetime.today().strftime("%m-%d-%Y")
    return category,date,amount,desc



def addTransaction(data, type):
    """adds transaction to list of transactions"""
    category, date, amount, desc = printCatgeory()
    if(category == 0):
        return
    data["nextID"]+=1
    id = data["nextID"]
    data["transactions"][id] = ({'id': id, 'amount': amount,'category': category,'type': type,'description': desc,'date': date})
    saveData(data)

def deleteTransaction(data):
    """ deletes transaction given id """
    id_list = [key for dict in data['transactions'] for key in dict]
    id = input("Please enter the id of the transaction you would like to delete: ")
    if(not id.isdigit() or id not in id_list):
        print("Invalid ID")
        return
    t = data['transactions'][id]
    print(f"\n{'ID':<5}{'Date':<12}{'Type':<9}{'Category':<16}"
              f"{'Amount':>11}  Description")
    print("-" * 70)
    sign = "+" if t["type"] == "income" else "-"
    print(f"{t['id']:<5}{t['date']:<12}{t['type']:<9}{t['category']:<16}"
          f"{sign + '$' + format(t['amount'], ',.2f'):>11}  {t['description']}")
    confirm = input("Are you you would like to delete this transaction? (y/n): ")
    if(confirm == 'y'):
        data['transactions'].pop(id)
        print(f"Transaction id: ({id}) removed successfully")
    else:
        print(f"Transaction id: ({id}) not removed.")
    saveData(data)
        
#--------------------Input Helpers--------------------
def chooseCategory(data):
    """Let the user pick an existing category or type a new one."""
    used = {t["category"] for t in data["transactions"] if t["type"] == "expense"}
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

def viewTransactions(data):
    """Show transactions, optionally filtered by month."""
    print("\n--- Transactions ---")
    raw = input("Month to view (YYYY-MM, blank for all): ").strip()
    items = data["transactions"]
    if raw:
        items = [t for t in items if t["date"].startswith(raw)]
    if not items:
        print("No transactions found.")
        return
    items = sorted(items.items(), key=lambda t: (t[1]['date'],t[1]['id']))
    print(f"\n{'ID':<5}{'Date':<12}{'Type':<9}{'Category':<16}"
          f"{'Amount':>11}  Description")
    print("-" * 70)
    for t in items:
        t=t[1]
        sign = "+" if t["type"] == "income" else "-"
        print(f"{t['id']:<5}{t['date']:<12}{t['type']:<9}{t['category']:<16}"
              f"{sign + '$' + format(t['amount'], ',.2f'):>11}  {t['description']}")


#--------------------Core features--------------------
def monthlyReport(data):
    """Generate a summary report for a month."""
    print("\n--- Monthly Report ---")
    month = getMonth("Month (YYYY-MM, blank for current): ")
    items = [t for t in data["transactions"] if t["date"].startswith(month)]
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
            by_category[t["category"]] = by_category.get(t["category"], 0) + t["amount"]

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

#--------------------Main menu--------------------
MENU = '''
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
 8. Exit
'''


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
    }

    while True:
        print(MENU)
        choice = input("Choose an option (1-8): ").strip()
        if choice == "8":
            saveData(data)
            print("Your data has been saved. Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid option. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting PocketLedger. Goodbye!")