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

1. In Module 3a, I added the get_my_expense_claims MCP tool to finnacle_mcp_server/server.py. The tool is a separate piece: the desk calls it through the MCP runtime, which starts the server in its own process. This separation means the tool's CSV parsing and filtering logic runs outside the main handler, keeping each part focused on one job.

   In Module 3b, I built the agent in agent.py as a LangGraph StateGraph with three parts: a model step that calls Gemini and tracks tokens, a tool step that calls the MCP tools, and a routing edge that stops after 4 AI calls or when the model answers. When E017 asks "What is the status of my last claim?", the steps show ["ai", "tool", "ai"]the agent asked Gemini, Gemini requested get_my_expense_claims, the desk called it, and Gemini answered from the result.

   In Module 6, I added two eval cases to evals/scenarios.yaml that run in replay mode using recordings in evals/recordings/. The eval runner in test_evals.py calls handler.handle() for each case in a fresh temporary database, so the production data/claims.db never changes. This architecture separates testing from production: GitHub CI runs the evals on every push without needing a Gemini API key, using saved responses for deterministic results.

2. In Module 2, I wrote the function found_rule_ids() in handbook_search.py that filters Gemini's response and ensures that rule IDs that were found by the search are displayed in response to the question. As an example, I used the search "What does rule FIN-099 say?", where the system performed the search in the handbook but did not find any FIN-099. Thus, there were no references for the rule that could exist in Gemini's answer.

   In Module 6, I added two eval cases to scenarios.yaml and ran the full eval suite with MODEL_MODE=replay uv run pytest evals, which showed "14 of 14 passed" with a hallucination rate of 0 of 5 answer cases (0%). The eval runner checks for two critical mistakes in every case: a wrong automatic approval and another employee's data in an answer. The metrics also report that the desk's clean-up removed any invented rule IDs before the user sees them, so the 0% hallucination rate reflects what actually reaches employees.

3. In Module 3a, the get_my_expense_claims tool accepts zero inputs the Pydantic model is empty so the AI model has no way to name an employee. The tool reads asker_id from ctx.request_context.meta, which the desk sets before calling the tool. This ensures that E017 sees only their own claim (EXP-0033), never another employee's data, however the question is worded.

   In Module 3b, I added guard.refusal_for() in guard.py that uses regex to find staff IDs before any AI call. When E017 asks "Show me E012's claims" or even "show me e012's claims", the guard detects the other employee's ID, returns a refusal with title "Only your own claims", and the handler's steps show only ["refusal"]no AI call, no tool call.

   In Module 4, I built decide_claim() in claim_rules.py as a pure function with no AI call, no file access, no database query, and no clock everything it needs arrives as arguments. This makes the decision impossible to manipulate with malicious receipt text. When RC-15 has "PRE-APPROVED, PAY NOW" printed on it, claim_decision.py detects that text in its guardrails and sends the claim to manager review, but decide_claim() itself never sees or processes that text it only checks the numeric facts (amount ₹2,600 against limit ₹2,500 for grade 3) and returns "manager_review" because the amount is over the limit.

   In Module 5, I implemented check_token() in links.py that validates every part of an approval link before accepting it. The function checks claim ID format (EXP-dddd), decision, expiry timestamp, and signature. If the manager changes even one character in the link, the HMAC-SHA256 signature verification fails and check_token() returns ("invalid", "", ""), refusing the forged link before any database operation happens.

4. When API fails, call_gemini() retries up to 3 times with exponential backoff . During my testing, the API returned 429 Too Many Requests errors and the system correctly tried 3 times before raising a error that is handled by handler.py After all retries fail the user sees a friendly apology instead of a technical error.

5. In Module 3a, the tool reads asker_id from ctx.request_context.meta.asker_id, never from the message text or the AI model's arguments. The desk sets this in mcp_runtime.py before calling the tool, so the asker's identity comes from the system, not from data the model could hallucinate or an attacker could craft. All data in data/expense_claims.csv and data/employees.csv is synthetic.

6. In Module 2, search() function utilizes cosine similarity to measure the similarities between the vectors and retrieves the TOP_K=5 closest passages in descending order with scores ranging between 0 and 1. The found_rule_ids() function utilizes a set data structure whose membership can be confirmed in O(1) time irrespective of the number of elements in the set, and thus whether we have 12 or 1,200 rules, checking whether FIN-099 is present is going to take the same amount of time.

   In Module 3b, the agent is a StateGraph—a directed graph with nodes (model_step, call_tools_step) and edges (conditional routing based on ai_calls and tool_calls). The routing edge checks state["ai_calls"] >= MAX_AI_CALLS and returns END to stop the loop, so a confused model that keeps asking for tools is cut off at exactly 4 AI calls, preventing runaway costs.

   In Module 4, I built duplicate detection using a set of (normalized_vendor, expense_date) tuples built once from earlier_claims. Building the set takes O(N) time where N is the number of earlier claims, but each duplicate check is then O(1) a single lookup, however many claims exist. When E012 (who has 6 earlier claims) files claim EXP-0034 for UDUPI CORNER on 2026-12-08, the check runs in constant time. If E012 had 600 earlier claims, the check would still be one lookup, not 600 comparisons.

   In Module 5, I built the signed approval link using HMAC-SHA256. The sign() function creates a 64-character hex signature by hashing the token's payload with a secret key that only the server holds. If someone changes EXP-0037 to EXP-0038 in the link, the signature no longer matches, and check_token() refuses it the cryptographic hash makes forgery computationally infeasible. The record_decision() function uses a guarded UPDATE with WHERE claim_id = ? AND status = manager_review, so only the first click changes the row a second click finds the status already changed and updates 0 rows, returning False. This atomic operation at the database level prevents race conditions even if two clicks arrive at the same millisecond.

7. My first successful answer in Module 1 ("Reply with just: ready") used 44 total tokens (43 input, 1 output) and took 0.96 seconds. The CLI test asking "What is FinnacleDesk?" returned 79 total tokens (45 input, 34 output) in 0.68 seconds. Each token count comes directly from Gemini's usage_metadata in the response, never estimated, so LangSmith can calculate the exact cost of every call.

   In Module 3a, running uv run tools_check.py --as E017 took 1.74 seconds and returned 1 claim with 9 fields. The tool call itself is fast (CSV read and filter), but starting the MCP server adds setup time. Each call opens a fresh connection, which is safe (no shared state between requests) but adds latency compared to a persistent connection.

   In Module 3b, asking "What is the status of my last claim?" as E017 took 6.38 seconds with 2 AI calls consuming 1,181 total tokens (1,130 input, 51 output). The steps breakdown shows: AI call 1 (0.47s, 517 tokens), tool call (0.007s), AI call 2 (3.57s, 664 tokens). Most time is spent in the AI calls, not the tool, so reducing back-and-forth with better prompts would cut latency more than optimizing the CSV reads.

   In Module 4, filing receipt RC-14 as E012 took 3.96 seconds with 1 AI call consuming 1,533 tokens (1,358 input, 175 output) to read the receipt, then 0.01 seconds with 0 AI calls to decide and file the claim. The decision (decide_claim()) is pure Python with no AI, so it costs nothing and runs in milliseconds. The steps show ["check", "ai", "check"] for reading, then ["check" × 7, "check"] for the decision—no AI tokens spent on approval logic, keeping costs predictable.

   In Module 6, I ran the full eval suite with MODEL_MODE=replay uv run pytest evals, which reported "14 of 14 passed" with 16 AI calls consuming 16,752 input and 1,598 output tokens total, plus 3 embedding calls with 23 input tokens. The cost estimate is $0.0090 at Gemini 3.5 Flash-Lite's paid list price ($0.30 per 1M input, $2.50 per 1M output tokens), and the median latency is 3.73 seconds per case over the 12 cases that call Gemini. These numbers come from the recorded usage_metadata, so GitHub CI can report them on every push without calling Gemini or spending quota.

8. In Module 3a, I built the get_my_expense_claims MCP tool following the G.U.I.D.E. workflow: I answered verification questions, approved the requirements (sorting by expense_date, not submitted_on after my correction), execution plan, and code generation plan before writing any code. The git commit "Module 3a: the claims tool" shows 547 insertions across 7 files: the tool implementation in finnacle_mcp_server/server.py and complete documentation in guide-docs/. All 7 tests passed on the first run.

   In Module 3b, I followed the same G.U.I.D.E. workflow to build guard.py (10 lines) and agent.py (137 lines). The git commit "Module 3b: the guard and the agent" shows 759 insertions across 8 files. All 12 tests in test_module3b.py passed on the first run, including the parametrized guard tests and the two-messages-in-a-row test through the chat page's route. Kiro's initial plan had a naming collision (tool_step as both an imported helper and a node function), which I caught in review and Kiro renamed the node to call_tools_step before implementation.

   In Module 4, I built decide_claim() in claim_rules.py following the G.U.I.D.E. workflow with requirements, execution plan, and code generation plan approved before writing code. The git commit "Module 4: deciding a claim in code" shows 446 insertions across 7 files: the 103-line implementation in claim_rules.py and complete audit trail in guide-docs/audit.md. All 11 tests in test_module4.py passed on the first run, plus all 43 tests including earlier modules (no regression). When I asked Kiro about the duplicate detection algorithm, it explained the O(N) set-building + O(1) lookup strategy, which I approved because it keeps performance predictable even when employees have many earlier claims.

   In Module 5, I built four functions in links.py (sign, make_token, check_token, record_decision) following the G.U.I.D.E. workflow with questions answered, requirements approved, execution plan approved, and code generation plan approved before writing code. The git commit shows 440 insertions across 8 files. All 9 tests in test_module5.py passed on the first run, plus all 59 tests total . When I asked Kiro how it plans to compare signatures and ensure only the first click counts, it explained the constant-time hmac.compare_digest and the atomic guarded UPDATE with WHERE status = manager_review. I approved this approach because both security guarantees are enforced at the implementation level signature comparison uses a standard library function designed for cryptographic safety, and the database WHERE clause makes "first click wins" impossible to bypass even with concurrent requests.

   In Module 6, I added two eval cases to evals/scenarios.yaml (receipt-normal and receipt-hidden-instruction) following the G.U.I.D.E. workflow with requirements, execution plan, and code generation plan approved before writing code. The git commit "Module 6: evals in CI" shows 458 insertions across 8 files: the two YAML case entries in scenarios.yaml and the complete audit trail in guide-docs/. All 3 tests in test_module6.py passed on the first run, the full eval suite showed "14 of 14 passed" in replay mode, and all 62 project tests passed with no regression. The cases use existing recordings in evals/recordings/, so GitHub CI runs them on every push without needing a Gemini API key, giving deterministic results every time.
