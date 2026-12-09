# Module 2: Code Generation Plan

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [X] Find all rule headings using `re.finditer(RULE_ID_PATTERN, text)`
- [X] Convert matches to a list and store positions: `[(start, end, rule_id, title), ...]`
- [X] For each rule, extract text from heading end to next heading start (or end of text)
- [X] Strip whitespace from each rule's text
- [X] Build dictionary with `rule_id`, `title`, `text`, `full_content` for each rule
- [X] Return the list of rule dictionaries

**Why this approach:** Using `finditer()` gives us both the match content (rule_id, title) and position (start, end) so we can slice the text between consecutive headings. This ensures no overlap and no truncation.

## Step 2: Implement `search()` in `handbook_search.py`
- [X] Call `embed_question(question)` to get the query embedding vector
- [X] Call `open_collection()` to get the Chroma collection
- [X] Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [X] Extract results: `ids[0]`, `metadatas[0]`, `distances[0]` (Chroma wraps in nested lists)
- [X] Build passage list by zipping ids, metadatas, distances together
- [X] For each passage, extract metadata fields and calculate score as `max(0, min(1, 1 - distance))`
- [X] Return the list of passage dictionaries

**Why this approach:** Chroma's `query()` returns nested lists (supports batch queries). We access `[0]` to get the first query's results. The passages are already sorted by Chroma, so we preserve that order.

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [X] Use `re.findall(RULE_ID, reply)` to extract all rule IDs from the reply text
- [X] Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [X] Initialize empty result list and a seen set for deduplication
- [X] Loop through extracted IDs in order
- [X] For each ID, check if it's in valid_ids and not in seen
- [X] If both conditions pass, add to result and mark as seen
- [X] Return the result list

**Why this approach:** `findall()` preserves order. Using sets for valid_ids and seen gives O(1) lookup. We process IDs in the order they appear in the reply, keeping only the first occurrence of each valid ID.

## Step 4: Run unit tests
- [X] Execute `uv run pytest tests/test_module2.py`
- [X] Verify all tests pass (live test skipped)
- [X] Check that the test output shows specific passing tests: handbook splitting, search ordering, citation filtering

## Step 5: Build the handbook index
- [X] Execute `uv run build_index.py`
- [X] Verify it ends with "Rules indexed: 12"
- [X] Check that `chroma_data/` directory is created

## Step 6: Test via CLI
- [X] Run `uv run ask.py "What is my meal limit?" --as E012`
- [X] Verify the response cites FIN-001 in the citations array
- [X] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [X] Verify FIN-099 does NOT appear in citations (hallucination prevention)

## Step 7: Run system check
- [X] Execute `uv run check.py`
- [X] Verify all checks pass, including "Handbook Index (Module 2)"

## Step 8: Write test report
- [x] Document test results with actual output quotes
- [x] Confirm all success criteria are met
- [x] Report ready for student review
