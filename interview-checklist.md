# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. In Module 3a, I added the `get_my_expense_claims` MCP tool to `finnacle_mcp_server/server.py`. The tool is a separate piece: the desk calls it through the MCP runtime, which starts the server in its own process. This separation means the tool's CSV parsing and filtering logic runs outside the main handler, keeping each part focused on one job.
2.In Module 2, I wrote the function found_rule_ids() in handbook_search.py that filters Gemini's response and ensures that rule IDs that were found by the search are displayed in response to the question. As an example, I used the search "What does rule FIN-099 say?", where the system performed the search in the handbook but did not find any FIN-099. Thus, there were no references for the rule that could exist in Gemini's answer.
3. In Module 3a, the `get_my_expense_claims` tool accepts zero inputs—the Pydantic model is empty—so the AI model has no way to name an employee. The tool reads `asker_id` from `ctx.request_context.meta`, which the desk sets before calling the tool. This ensures that E017 sees only their own claim (EXP-0033), never another employee's data, however the question is worded.
4. When API fails, call_gemini() retries up to 3 times with exponential backoff . During my testing, the API returned 429 Too Many Requests errors and the system correctly tried 3 times before raising a error that is handled by handler.py After all retries fail the user sees a friendly apology instead of a technical error.
5. In Module 3a, the tool reads `asker_id` from `ctx.request_context.meta.asker_id`, never from the message text or the AI model's arguments. The desk sets this in `mcp_runtime.py` before calling the tool, so the asker's identity comes from the system, not from data the model could hallucinate or an attacker could craft. All data in `data/expense_claims.csv` and `data/employees.csv` is synthetic.
6. In Module 2, search() function utilizes cosine similarity to measure the similarities between the vectors and retrieves the TOP_K=5 closest passages in descending order with scores ranging between 0 and 1. The found_rule_ids() function utilizes a set data structure whose membership can be confirmed in O(1) time irrespective of the number of elements in the set, and thus whether we have 12 or 1,200 rules, checking whether FIN-099 is present is going to take the same amount of time.
7. In Module 3a, running `uv run tools_check.py --as E017` took 1.74 seconds and returned 1 claim with 9 fields. The tool call itself is fast (CSV read and filter), but starting the MCP server adds setup time. Each call opens a fresh connection, which is safe (no shared state between requests) but adds latency compared to a persistent connection.
8. In Module 3a, I built the `get_my_expense_claims` MCP tool following the G.U.I.D.E. workflow: I answered verification questions, approved the requirements (sorting by expense_date, not submitted_on after my correction), execution plan, and code generation plan before writing any code. The git commit "Module 3a: the claims tool" shows 547 insertions across 7 files: the tool implementation in `finnacle_mcp_server/server.py` and complete documentation in `guide-docs/`. All 7 tests passed on the first run.
