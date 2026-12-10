# Module 4 Audit Trail

## Start, 2026-12-10T10:36:49Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Created guide-state.md and audit.md. Read the existing code: claim_rules.py has the empty decide_claim() with its contract, claim_decision.py calls it and adds guardrails, tests/test_module4.py has 11 locked tests covering all three rules.

**Decision:** Starting Module 4. Next stage is Requirements.


## Requirements, 2026-12-10T10:40:11Z
**Student said:** "approved and continue"
**Done:** Moving to Requirements stage.
**Decision:** Approved to proceed with requirements questions.


## Requirements Approval, 2026-12-10T10:50:17Z
**Student said:** "Approved and continue"
**Done:** Requirements document written and approved.
**Decision:** Proceeding to Execution Plan stage.


## Execution Plan Approval, 2026-12-10T10:51:41Z
**Student said:** "Approved and continue"
**Done:** Execution plan written and approved.
**Decision:** Proceeding to Code Generation Plan stage.


## Code Generation Plan Question, 2026-12-10T10:54:01Z
**Student said:** "How do you plan to find duplicates, and how fast is that when there are many earlier claims?"
**Done:** Explained the O(N) set-building + O(1) lookup strategy vs O(N) naive loop approach.
**Decision:** Student approved the approach.

## Code Generation Plan Approval, 2026-12-10T10:54:01Z
**Student said:** "Approved and continue"
**Done:** Code generation plan approved.
**Decision:** Proceeding to Code and Test Run stage.


## Code and Test Run Complete, 2026-12-10T11:05:59Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 4: deciding a claim in code\"."
**Done:** Implemented decide_claim() with all three rules. All 11 unit tests pass, all 43 tests pass, end-to-end test shows AUTO-001 approval, check.py passes all 8 checks.
**Decision:** Proceeding to Finish stage with git operations.


## Finish, 2026-12-10T11:06:44Z
**Student said:** Requested git add -A, key check, show staged files, and commit.
**Done:** 
- Key check with `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` found no keys (exit code 1, no matches)
- Staged files: claim_rules.py and 6 guide-docs files
- Committed with message "Module 4: deciding a claim in code" (commit 8bcd864)
- Working directory is clean
**Decision:** Module 4 complete. The decide_claim() function enforces three finance rules in pure Python code that cannot be fooled by malicious receipt text.

## Summary

**What was built:** 
- `decide_claim()` in `claim_rules.py`: a pure function that decides expense claims using three rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection)
- Duplicate detection uses O(N) set-building + O(1) lookup for performance with many earlier claims
- Conservative approval: anything unclear goes to manager_review, never to approval

**Tests passed:**
- All 11 unit tests in test_module4.py
- All 43 tests including earlier modules (no regression)
- End-to-end test: RC-14 filed as E012 approved with AUTO-001
- All 8 checks in check.py passed

**Files changed:**
- claim_rules.py (implementation)
- 6 guide-docs files (audit trail and planning documents)

**Module 4 complete.**
