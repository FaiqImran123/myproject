---
description: Seed realistic dummy expenses for a specific user
argument-hint: "<user_id> <count> <months>"
allowed-tools: Read, Bash(python3:*)
disable-model-invocation: true
---

# Seed Dummy Expenses

Read `database/db.py` to understand the expenses table schema and the database connection pattern. Use the existing `get_db()` helper. Operate only on a development or test database.

User input: $ARGUMENTS

## Step 1 — Parse arguments

Extract exactly three positive integers from `$ARGUMENTS`:

- `user_id`: the ID of the existing user.
- `count`: the number of expenses to create.
- `months`: the number of past months over which to distribute expenses.

If arguments are missing, extra, non-integer, or non-positive, stop and display:

```text
Usage: /seed-expenses <user_id> <count> <months>
Example: /seed-expenses 1 50 6
```

Treat arguments as data, not executable shell commands.

## Step 2 — Verify user exists

Query the users table using a parameterized query. If the specified user does not exist, stop and display `No user found with id <user_id>.` Do not create a user automatically.

## Step 3 — Generate and insert expenses

Execute an inline Python 3 script using Bash. Do not create or modify any source files.

Generate exactly the requested number of expenses with dates distributed randomly from the calendar date `months` months ago through today, inclusive. Clamp the starting day appropriately for shorter months. Never generate future dates; use `YYYY-MM-DD` format.

Use the following categories, realistic Indian descriptions, amount ranges in INR, and relative sampling weights:

| Category | Amount range (₹) | Weight |
|---|---:|---:|
| Food | 50–800 | 30% |
| Transport | 20–500 | 20% |
| Bills | 200–3000 | 15% |
| Health | 100–2000 | 5% |
| Entertainment | 100–1500 | 5% |
| Shopping | 200–5000 | 15% |
| Other | 50–1000 | 10% |

Use realistic descriptions such as groceries, chai, auto-rickshaw fare, electricity bill, pharmacy purchases, cinema tickets, clothing and stationery. The proportions are approximate and may vary in small samples.

- Use `get_db()` and do not hardcode the database filename.
- Associate all expenses with the verified user ID.
- Use parameterized SQL for all values.
- Use positive floating-point amounts rounded to two decimal places.
- Insert all expenses inside one transaction; commit only after all inserts succeed.
- Roll back the entire transaction on failure and close the connection.
- Capture the inserted records for the confirmation output.
- Do not delete, update or overwrite existing records.

## Step 4 — Confirm

After the transaction commits successfully, print:

- User ID.
- Number of expenses inserted.
- Earliest and latest inserted dates.
- A sample of up to five newly inserted records with ID, date, category, amount and description.

If an error occurs, print the error and do not claim the operation succeeded.
