# PocketLedger

PocketLedger is a command-line budget tracker written in Python. It gives a user one place to record income and expenses, review transaction history, set spending limits, and understand monthly spending. Data is stored locally in JSON so it persists between runs.

This README captures the direction discussed by the team and highlights decisions that still need to be finalized.

## Project goals

- Make everyday transaction entry quick and understandable.
- Keep all data local in a human-readable JSON file.
- Give useful monthly summaries without requiring external packages.
- Warn users before they exceed a budget, not only afterward.
- Keep transaction identifiers stable so records can be safely viewed and deleted.

## User flow

### Starting the program

When PocketLedger starts, it loads the user's saved transactions and budgets from `pocketledgerData.json`. If the user has not run the program before, it starts with an empty ledger. The user is then shown the main menu:

1. Add an expense
2. Add income
3. View transactions
4. Delete a transaction
5. Set a monthly budget
6. View budget progress
7. View a monthly report
8. Save and exit

### Logging a transaction

Adding a transaction is the central user flow:

1. The user chooses **Add an expense** or **Add income** from the main menu.
2. The user enters the amount, category, optional description, and date.
3. PocketLedger validates the entries and asks again when an entry is invalid.
4. PocketLedger assigns a unique ID and records whether the transaction is income or an expense.
5. The transaction is saved to `pocketledgerData.json` immediately.
6. The user sees a confirmation and returns to the main menu.

The user does not need to manually manage the JSON file. All other features read the saved transactions and either filter, total, display, or delete them.

### Reviewing and deleting transactions

The user can view all saved transactions or select a month to view. Transactions are displayed in chronological order with their IDs and details. To delete a transaction, the user enters its ID, reviews the matching transaction, and confirms the deletion. A confirmed deletion is saved immediately.

### Budgets and reports

The user can set budgets, review budget progress, and generate a report for a selected month. These features calculate their results from the saved expense and income transactions; they do not create a separate transaction history.

### Leaving the program

Choosing **Save and exit** saves the current data and closes PocketLedger. Invalid input should display a helpful message and return the user to the relevant prompt or main menu rather than crashing.

## Features

### Transaction management

Each transaction contains:

- a unique numeric ID;
- an amount;
- a category;
- a type (`income` or `expense`);
- an optional description; and
- a date.

Users should be able to:

- add income and expense transactions;
- choose from the default categories;
- view every transaction or filter transactions by month;
- view transactions in chronological order;
- delete a transaction by ID after seeing it and confirming the deletion.

Default categories are Food, Rent, Transportation, Entertainment, Utilities, Health, Shopping, and Other.

### Budgets and warnings

Users should be able to:

- set a spending budget for a category;
- view the amount and percentage used for each budget;
- see whether a category is within or over budget; and
- receive a warning after reaching 80% of a category's budget.

Only expense transactions count toward budget usage.

### Monthly reporting

For a selected month, PocketLedger should show:

- total income;
- total expenses;
- net savings or deficit;
- savings rate when income is greater than zero;
- expense totals and percentage shares by category;
- each category's budget status; and
- the largest spending category.

### Local persistence

Data is loaded from `pocketledgerData.json` at startup and saved after changes and when exiting normally. A missing file should initialize an empty ledger.

The intended JSON model is:

```json
{
  "transactions": {
    "1": {
      "id": 1,
      "amount": 42.5,
      "category": "Food",
      "type": "expense",
      "description": "Groceries",
      "date": "2026-11-28"
    }
  },
  "budgets": {},
  "nextID": 2
}
```

`transactions` is a dictionary keyed by the string form of the transaction ID. The ID is also stored inside the transaction for convenient display. Deleting a transaction must not renumber later transactions, and deleted IDs must not be reused. `nextID` is the next available ID: adding a transaction uses it and then increments it.

## Input and validation rules

The following rules are the proposed common contract for all features:

- Store dates as ISO `YYYY-MM-DD`, even if a friendlier format is accepted at the prompt. This keeps month filtering and chronological sorting reliable.
- Store amounts as positive numbers rounded to two decimal places. The transaction type determines whether the amount is income or expense.
- Reject zero, negative, nonnumeric, or non-finite amounts.
- Validate transaction type against `income` and `expense`.
- Use string IDs when indexing `data["transactions"]`, because JSON object keys are strings after loading.
- Treat an empty description as valid.
- Confirm a deletion before changing or saving data.

## Implementation status

| Area | Current state |
| --- | --- |
| JSON load/save | Implemented; error handling needs a finalized policy |
| Add transaction | Partially implemented; ID, category, and date behavior need alignment with the data contract |
| View transactions | Partially implemented; dictionary iteration and month filtering need fixes |
| Delete transaction | Partially implemented; ID lookup needs to match dictionary storage |
| Category selection | Implemented separately but not consistently used by transaction entry |
| Monthly report | Partially implemented; dictionary iteration and date helpers need fixes |
| Set budget | Not implemented |
| View budget progress | Not implemented |
| 80% budget warning | Not implemented |
| Shared amount/date/month helpers | Not implemented |
| Automated tests | Not implemented |

## Decisions still to confirm

These points were not fully settled in the team discussion and should be agreed on before the related features are completed:

1. **Budget scope:** Are budgets different for every month, or is one category budget reused every month? Calling the feature a “monthly budget” suggests data such as `budgets["2026-11"]["Food"]`, while the current report code assumes `budgets["Food"]`.
2. **Custom categories:** Should users be able to type a new category, or only choose from the eight defaults? A category helper currently supports custom values, while transaction entry currently permits defaults only.
3. **Budget replacement:** If a budget already exists for a category and month, should setting it again replace it after confirmation?
4. **Warning behavior:** Should the 80% warning appear immediately after adding an expense, only in the budget view, or both? Should an over-budget state use a separate message?
5. **Bad data files:** If JSON is malformed, should the program stop and preserve the file, create a backup and start fresh, or only print a warning? Silently continuing with empty data risks overwriting the user's records.
6. **Future dates:** Should transactions dated in the future be accepted?
7. **Income categories:** Should income use the same categories as expenses, a smaller list such as Salary/Gift/Other, or no category?

## Recommended implementation order

1. Finalize the open data-model decisions, especially budget scope and date format.
2. Centralize amount, date, month, category, and ID validation helpers.
3. Make add, view, and delete transaction operations conform to the same transaction dictionary model.
4. Implement monthly spending totals as a reusable calculation.
5. Build set-budget, budget-progress, and warning features on that calculation.
6. Update the monthly report to use the shared calculations.
7. Add tests for persistence, IDs, date filtering, totals, deletion, and budget thresholds.
8. Run an end-to-end terminal test and record the required five-minute project video.

## Running the project

PocketLedger requires Python 3 and uses only the standard library.

```bash
python3 BudgetTracker.py
```

The program creates `pocketledgerData.json` in the current working directory when data is saved.
