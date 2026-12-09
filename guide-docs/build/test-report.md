# Module 2: Test Report

## Test Execution Summary

All tests passed successfully. The three implemented functions enable retrieval-augmented generation over the Finance handbook with verified citations.

## Unit Tests (`uv run pytest tests/test_module2.py`)

**Result:** 6 passed, 1 skipped

**Output:**
```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Vedant\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.28s =========================
```

**What passed:**
- Handbook splits into 12 rules
- Each rule has rule_id, title, text with no overlap
- Search returns passages sorted by score (best first)
- Scores are in 0-1 range
- Only found rule IDs are kept (FIN-099 filtered out)
- Handler integration correctly prevents hallucinated sources

## Index Build (`uv run build_index.py`)

**Result:** SUCCESS - Rules indexed: 12

**Final output:**
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

The index successfully:
- Downloaded and cleaned the handbook
- Split it into 12 rules using `split_into_rules()`
- Generated embeddings for each rule
- Stored them in ChromaDB with cosine distance metric

## CLI Test 1: Real question (`uv run ask.py "What is my meal limit?" --as E012`)

**Result:** FIN-001 cited correctly

**Citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only, during business travel...",
    "source": "FinWorks Finance Policy",
    "score": 0.72
  }
]
```

**Confidence:**
```json
"confidence": {
  "level": "verified",
  "score": 0.72
}
```

The reply correctly references FIN-001 and only FIN-001 appears in citations.

## CLI Test 2: Hallucinated rule (`uv run ask.py "What does rule FIN-099 say?" --as E012`)

**Result:** NO citations for FIN-099 (prevention successful)

**Reply:**
```
"The provided handbook passages do not cover rule FIN-099. Please ask the Finance team."
```

**Citations field:** Not present (correctly omitted when no valid rules are cited)

**Confidence:**
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

The system correctly:
- Searched the handbook (found no FIN-099)
- Gemini responded appropriately
- No hallucinated rule ID appears as a source

## System Check (`uv run check.py`)

**Result:** 8/8 checks passed

**Output:**
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

All checks passed including:
- Environment settings
- Chat page and API endpoints
- Gemini API connectivity
- LangSmith tracing
- Handler function
- **Handbook Index (Module 2)** ✓

## Success Criteria Verification

1. ✅ `uv run pytest tests/test_module2.py` passes (the live test is skipped)
   - Quote: "6 passed, 1 skipped in 1.28s"

2. ✅ `uv run build_index.py` ends with "Rules indexed: 12"
   - Quote: "Rules indexed: 12"

3. ✅ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
   - Quote: `"id": "FIN-001"` in citations array

4. ✅ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
   - Quote: No `citations` field in response, confidence level is "unsure"

5. ✅ `uv run check.py` passes every line
   - Quote: "8/8 checks passed"

## Implementation Summary

**Three functions implemented:**

1. **`split_into_rules()`** - Parses handbook into 12 rule dictionaries using regex to find headings and slice text between them

2. **`search()`** - Returns TOP_K passages by embedding the question, querying ChromaDB, and calculating scores as `1 - distance`

3. **`found_rule_ids()`** - Filters reply's rule IDs to only those found in passages, preserving order and removing duplicates

**Key achievement:** Hallucination prevention works - made-up rule IDs like FIN-099 never appear as sources, ensuring the Finance team can trust every citation.
