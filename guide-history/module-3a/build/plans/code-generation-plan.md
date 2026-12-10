# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Create an empty Pydantic input model `GetMyExpenseClaimsInput` with `pass` as its body, to enforce that the tool accepts no arguments.

- [x] **Step 2:** Write a helper function `_load_expense_claims(employee_id: str) -> list[dict]` that:
  - Opens `data/expense_claims.csv` using Python's `csv.DictReader`
  - Filters rows where `employee_id` matches the parameter
  - Converts the `amount` field from string to integer for each claim
  - Sorts the filtered claims by `expense_date` in descending order
  - Returns the list of claim dictionaries

- [x] **Step 3:** Write the `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context) -> str` that:
  - Has no input parameters (no way for the model to specify an employee)
  - Reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`
  - Raises `ValueError("No asker ID provided")` if `asker_id` is `None`
  - Calls `_load_expense_claims(asker_id)` to get the filtered claims
  - Logs the call with `logger.info()` (which writes to stderr)
  - Returns the claims as JSON using `json.dumps(claims, ensure_ascii=False)`

- [x] **Step 4:** Write the tool's docstring (the description the AI model sees) that states:
  - What it returns: a JSON list of the asker's expense claims
  - The fields in each claim and their formats (expense_date as YYYY-MM-DD, amount in rupees as integer)
  - That it takes no input

- [x] **Step 5:** Add the input model validation using FastMCP's pattern (like `search_handbook` does with `SearchHandbookInput`), but with the empty model to enforce zero inputs.

- [x] **Step 6:** Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass.

- [x] **Step 7:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033.

- [x] **Step 8:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order.

- [x] **Step 9:** Run `uv run check.py` and verify all checks pass.

## Notes

- The helper function reads the CSV each time the tool is called. This is simple and correct for a small data file (6 rows). A production system might cache the data, but that's out of scope.
- The sorting key is `expense_date`, which is a string in YYYY-MM-DD format. String comparison works correctly for this format because dates sort lexicographically.
- I'll follow the exact pattern of `search_handbook`: how it uses `@mcp.tool()`, how it reads the asker, how it logs, and how it returns JSON.
