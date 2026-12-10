# Requirement Verification Questions - Module 3a

## Question 1: Return format for dates
The expense_claims.csv has two date fields: `expense_date` and `submitted_on`. Should both be returned in the JSON output?

**Options:**
- A) Return both fields, both as YYYY-MM-DD format
- B) Return only expense_date
- C) Return only submitted_on
- D) Other (please describe)

**Recommended:** A - Return both fields, both as YYYY-MM-DD format
**Reason:** The tests check for `expense_date`, and both dates give useful information (when the expense happened vs. when it was claimed).

[Answer]: A, YYYY-MM-DD, as in the file.

## Question 2: Return format for amounts
The CSV stores amounts as plain numbers (650, 900, 1840). Should the tool return them as numbers or formatted strings?

**Options:**
- A) Return as numbers (integers) for the AI to work with
- B) Return as formatted strings like "₹650" or "650 INR"
- C) Return as floating-point numbers
- D) Other (please describe)

**Recommended:** A - Return as numbers (integers)
**Reason:** The description says "amounts in rupees", and numbers are easier for the AI model to compare or sum.

[Answer]: A, As whole numbers, as they are in the file, with no ₹ sign.

## Question 3: Fields to return
The CSV has 9 fields total. Should all fields be returned, or only a subset?

**Options:**
- A) Return all fields from the CSV
- B) Exclude internal fields like decided_by (the auto-approval ID)
- C) Return only: claim_id, expense_date, vendor, category, amount, status
- D) Other (please describe)

**Recommended:** A - Return all fields from the CSV
**Reason:** The test checks for all 8 fields listed in its assertion, including `submitted_on`. Returning everything gives the AI maximum context.

[Answer]: A, Return all fields from the CSV

## Question 4: Empty result behavior
When an employee has no claims (or the employee_id doesn't exist), what should the tool return?

**Options:**
- A) Return an empty list `[]`
- B) Return an error message
- C) Return null
- D) Other (please describe)

**Recommended:** A - Return an empty list `[]`
**Reason:** The test `test_an_unknown_employee_gets_no_claims` expects `[]`. This is clean and consistent.

[Answer]: A, An empty list, as the test expects.

## Question 5: Error handling for missing asker
When there's no asker_id in _meta, should the tool raise a RuntimeError or a different exception type?

**Options:**
- A) Raise ValueError with message mentioning "asker"
- B) Raise RuntimeError with message mentioning "asker"
- C) Return an error in the JSON result instead of raising
- D) Other (please describe)

**Recommended:** A - Raise ValueError
**Reason:** ValueError is semantically correct (the required value is missing), and the test only checks that the error message contains "asker".

[Answer]: A, Raise ValueError with message mentioning "asker"

## Assumptions

1. **CSV file location:** The tool will read `data/expense_claims.csv` relative to the project root (where the MCP server runs).

2. **CSV parsing:** Standard Python `csv.DictReader` will correctly parse the file.

3. **Sorting:** "Newest first" means sorting by `expense_date` in descending order (most recent expense first).

4. **Field names:** The JSON output will use the exact field names from the CSV header, with no transformation.

5. **No validation on CSV data:** The tool assumes the CSV is well-formed and doesn't validate data types or check for missing values.
