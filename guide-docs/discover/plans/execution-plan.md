# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Change:** Add the `get_my_expense_claims` tool after the `search_handbook` tool (after line 44, where the comment indicates).

**What I'll add:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- A helper function to read and filter the expense claims CSV
- The `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Gets the asker ID from `ctx.request_context.meta`
  - Raises `ValueError` if no asker ID is present
  - Calls the helper to load and filter claims
  - Returns JSON with the asker's claims, sorted by `expense_date` descending (newest first)

## Tests to Run

### Existing test file (locked)
`tests/test_module3a.py` - 7 tests that verify:
- The tool exists
- An employee sees only their own claims
- Claims are sorted newest first
- Each claim has all required fields
- The tool accepts no inputs
- Calls without an asker are refused
- Unknown employees get an empty list

**I will not modify this file.** It's locked and already complete.

### Success criteria checks
1. `uv run pytest tests/test_module3a.py` - all tests must pass
2. `uv run tools_check.py --as E017` - should list only EXP-0033
3. `uv run tools_check.py --as E012` - should list only E012's claims (EXP-0031, EXP-0027)
4. `uv run check.py` - all checks must pass

## What I Will Not Do

- **No changes to `mcp_runtime.py`** - it already passes `asker_id` in `_meta` correctly
- **No changes to `tests/test_module3a.py`** - it's locked
- **No changes to data files** - `data/expense_claims.csv` and `data/employees.csv` are given
- **No changes to `handler.py` or `main.py`** - this tool isn't integrated with the agent yet (that's Module 3b)
- **No filtering by status or date** - the tool returns all claims for the asker
- **No calculation or aggregation** - the tool returns raw claim data only

## Order of Work

1. Create the empty Pydantic input model
2. Write the CSV reader helper function
3. Write the `get_my_expense_claims` tool function
4. Run all tests and verify success criteria
