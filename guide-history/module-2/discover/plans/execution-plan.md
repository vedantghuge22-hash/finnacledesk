# Module 2: Execution Plan

## Overview
Implement three functions to enable retrieval-augmented generation (RAG) over the Finance handbook. No files are added, only two existing files are modified.

## Files to Change (in order)

### 1. `build_index.py` - Function: `split_into_rules()`
**What:** Parse the cleaned handbook text into a list of rule dictionaries.

**Implementation approach:**
- Use `re.finditer()` with the given `RULE_ID_PATTERN` to find all rule headings
- For each match, extract `rule_id` (group 1) and `title` (group 2)
- Find the text from the end of this heading to the start of the next heading (or end of text)
- Strip whitespace from the text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return the list of rule dictionaries

**Why this order:** This must be done first because building the index requires splitting rules.

### 2. `handbook_search.py` - Function: `search()`
**What:** Return the TOP_K closest passages to the question.

**Implementation approach:**
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to search
- Extract `ids`, `metadatas`, and `distances` from the query result
- For each result, build a passage dict with:
  - Fields from metadata: `rule_id`, `title`, `text`, `source`
  - `score` calculated as `max(0, min(1, 1 - distance))`
- Return the list of passages (already sorted best-first by Chroma)

**Why this order:** Search must work before we can filter citations.

### 3. `handbook_search.py` - Function: `found_rule_ids()`
**What:** Extract rule IDs from the reply that the search actually found.

**Implementation approach:**
- Use `re.findall(RULE_ID, reply)` to extract all rule IDs from the reply
- Build a set of rule IDs from the passages list for fast lookup
- Iterate through the extracted IDs in order, keeping only those in the passages set
- Use a set to track already-seen IDs (avoid duplicates)
- Return the list of unique, verified IDs in order of first mention

**Why this order:** This depends on the passages structure from `search()`.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` - must pass all tests except the live test (skipped)
2. **Build index:** `uv run build_index.py` - must end with "Rules indexed: 12"
3. **CLI test 1:** `uv run ask.py "What is my meal limit?" --as E012` - must cite FIN-001
4. **CLI test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012` - must show no citation for FIN-099
5. **System check:** `uv run check.py` - all checks must pass

## What We Will NOT Do

- **Not changing** the given helpers: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in `build_index.py`
- **Not changing** `open_collection()` or `embed_question()` in `handbook_search.py`
- **Not changing** `handler.py`, `main.py`, `gemini_client.py`, or any UI files
- **Not modifying** the locked test file `tests/test_module2.py`
- **Not adding** new dependencies or changing `chromadb` version (pinned at 1.5.9)
- **Not handling** the missing index case in `search()` - `open_collection()` already raises `FileNotFoundError` with a helpful message

## Expected Outcome

After implementing these three functions:
- The handbook will be split into 12 searchable passages
- Questions will find relevant rules by semantic similarity
- Only verified rule IDs will appear as citations (no hallucinated sources like FIN-099)
- All tests will pass and the system will be ready for Module 3
