# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims as JSON, sorted newest first. The tool protects privacy: an employee sees only their own claims, never another employee's data.

## Functional Requirements

### FR1: Tool returns only the asker's claims
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker. The asker's ID comes from the request's `_meta.asker_id`, set by the desk before the tool is called.

**Test:** Call the tool as E017; verify the result contains only claim EXP-0033 (E017's one claim).

### FR2: Claims are sorted newest first
Claims are sorted by `expense_date` in descending order, so the most recent expense appears first.

**Test:** Call the tool as E012; verify the result lists EXP-0031 before EXP-0027.

### FR3: Tool has no inputs
The tool accepts no arguments. The Pydantic input model has no fields, so the AI model has no way to specify an employee ID.

**Test:** Read the tool's input schema from the MCP server; verify it has no properties.

### FR4: Tool returns all CSV fields
Each claim in the result includes all 9 fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are in YYYY-MM-DD format, amounts are integers (rupees), other fields are strings.

**Test:** Call the tool as E017; verify the claim has all 8 expected fields (the test checks 8, not 9).

### FR5: Unknown employee gets empty list
If the asker's employee ID is not in the claims file, the tool returns an empty JSON list `[]`.

**Test:** Call the tool as E999; verify the result is `[]`.

## Guardrails

### GR1: Asker ID must come from the system
The tool reads the asker with `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is missing, the tool raises `ValueError` with a message containing "asker". This prevents the tool from running without knowing who is asking.

**Enforcement:** Check `ctx.request_context.meta.asker_id` at the start of the tool. Raise `ValueError("No asker ID provided")` if it is `None`.

**Test:** Call the tool with no `_meta`; verify it fails with an error mentioning "asker".

### GR2: No logging to standard output
The MCP server communicates over standard output. Any print statement breaks the connection. All logging goes to standard error only.

**Enforcement:** Use `logger.info()` and `logger.error()` (configured to write to stderr), never `print()`.

**Test:** Code review confirms no `print()` calls in the tool.

## Out of Scope
- Filtering claims by status or date range (the tool returns all of the asker's claims)
- Calculating totals or summaries (the AI model can do that from the returned data)
- Writing or updating claims (this tool is read-only)
