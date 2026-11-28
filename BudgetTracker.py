import json
import os
from datetime import datetime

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
            data.setdefault("transactions", [])
            data.setdefault("budgets", {})
            data.setdefault("nextID", 1)
            return data
        except (json.JSONDecodeError, OSError):
            print("Warning: could not read data file. Starting fresh.")
    return {"transactions": [], "budgets": {}, "nextID": 1}


def saveData(data):
    """Write data to disk."""
    try:
        with open(dataFile, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError as e:
        print(f"Error: could not save data ({e}).")

##--------------------Input Helpers#--------------------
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