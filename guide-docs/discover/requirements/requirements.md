# Module 2: Requirements

## Goal

Implement **retrieval-augmented generation (RAG)** so FinnacleDesk answers Finance questions from the company handbook instead of Gemini's general knowledge. This means:
1. Split the handbook into searchable passages (one per rule)
2. Find passages closest to the question using semantic similarity
3. Show only the rule IDs Gemini cites that the search actually found

## Functional Requirements

### FR1: Split handbook into rules
**What:** `split_into_rules(text)` in `build_index.py` parses the cleaned handbook text and returns a list of rule dictionaries, one per rule, in handbook order.

**Each rule has:**
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's content from the end of its heading to the start of the next heading, stripped of leading/trailing whitespace
- `full_content`: The text that gets embedded, formatted as `"{rule_id} {title}\n\n{text}"`

**How it's tested:** Test verifies 12 rules are found, each has all four fields, and FIN-001's text contains "2,500" but not "FIN-003" (proving rules don't overlap).

### FR2: Search handbook by semantic similarity
**What:** `search(question)` in `handbook_search.py` takes a question string and returns the TOP_K (5) most relevant passages from the handbook, ordered best match first.

**Each passage has:**
- `rule_id`, `title`, `text`, `source`: From the passage's metadata in Chroma
- `score`: A float from 0 to 1, calculated as `max(0, min(1, 1 - distance))` where distance is the cosine distance Chroma returns

**How it's tested:** Test with fake embedder verifies the closest passage comes first, all passages are sorted by score descending, scores are in 0-1 range, and all required fields are present.

### FR3: Filter citations to verified rule IDs
**What:** `found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs from Gemini's reply text, keeps only those that appear in the passages list (meaning the search found them), and returns them in the order the reply first mentions them, with no duplicates.

**How it's tested:** Test verifies that FIN-099 (made-up) is filtered out when passages contain only FIN-001 and FIN-003, even when FIN-001 appears twice in the reply. Integration test verifies that when handler receives a reply mentioning both FIN-001 and FIN-099, only FIN-001 appears in citations.

## Guardrails

### G1: No hallucinated sources
**Risk:** Gemini might cite rule IDs that don't exist or weren't in the search results.

**Mitigation:** `found_rule_ids()` uses plain Python (no AI call) with regex to extract rule IDs, then filters to only those present in the passages list. A made-up rule like FIN-099 never appears as a source, even if Gemini mentions it.

**Enforcement:** Test explicitly checks that FIN-099 is excluded from citations. The function returns an empty list if no valid rule IDs are found.

### G2: No data loss in rule splitting
**Risk:** Rules could overlap (one rule swallowing the next) or get truncated (stopping too early).

**Mitigation:** Each rule's text runs from the end of its heading to the start of the next `###` heading (or end of file). The regex `RULE_ID_PATTERN` precisely identifies rule boundaries.

**Enforcement:** Test verifies FIN-001's text contains its own content ("2,500") but not the next rule's ID ("FIN-003").

### G3: Score accuracy
**Risk:** Invalid scores (negative, >1, or NaN) could break downstream logic or mislead users.

**Mitigation:** Scores are clamped to [0, 1] using `max(0, min(1, 1 - distance))`. Even if Chroma returns unexpected distances, scores stay valid.

**Enforcement:** Test verifies all scores are in 0-1 range. High similarity (same vector) produces score near 1.0.

## How Requirements Will Be Tested

1. **Unit tests** (`tests/test_module2.py`): 
   - Verify 12 rules are split correctly with no overlap
   - Verify search returns passages sorted by score with all fields
   - Verify only found rule IDs are kept, in reply order
   - Integration test verifies FIN-099 filtering in full handler flow

2. **Build test** (`uv run build_index.py`): Must end with "Rules indexed: 12"

3. **CLI tests** (`uv run ask.py`):
   - "What is my meal limit?" must cite FIN-001
   - "What does rule FIN-099 say?" must show no citation for FIN-099

4. **System check** (`uv run check.py`): All checks must pass, including handbook index existence

All tests use the saved handbook copy so no API key is needed except for the live test (skipped by default).
