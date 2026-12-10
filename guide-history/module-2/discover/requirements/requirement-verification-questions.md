# Module 2: Requirement Verification Questions

## Question 1: Rule text boundaries
When splitting the handbook into rules, where should each rule's text end?

**Options:**
- A. At the next heading that starts with ### (recommended)
- B. At any blank line
- C. At the end of the first paragraph only
- D. Other (please describe)

**Why A is recommended:** The handbook structure uses `###` headings for each rule. A rule's content is everything between its heading and the next heading, ensuring complete rule text without overlap.

[Answer]: A,  From the end of its heading to the next rule heading, or to the end of the handbook.

---

## Question 2: Score clamping
Chroma returns cosine distance (0 to 1). The score we show is `1 - distance`. Should we clamp negative scores to 0?

**Options:**
- A. Yes, clamp between 0 and 1 using `max(0, min(1, score))` (recommended)
- B. No, allow negative scores
- C. Raise an error if score is out of range
- D. Other (please describe)

**Why A is recommended:** The requirement states "score from 0 to 1". Cosine distance should be 0-2, but clamping handles any edge cases gracefully.

[Answer]: A, 1 minus the cosine distance, kept between 0 and 1.

## Question 3: Rule ID extraction order
When extracting rule IDs from Gemini's reply, what order should they appear in the result?

**Options:**
- A. The order they first appear in the reply (recommended)
- B. Alphabetically (FIN-001, FIN-003, FIN-007...)
- C. By their search scores (best match first)
- D. Other (please describe)

**Why A is recommended:** The requirement says "in the order the reply first names them". This preserves the natural flow of Gemini's answer.

[Answer]: A, The order they first appear in the reply 

---

## Question 4: Duplicate rule IDs in reply
If Gemini mentions FIN-001 multiple times, should it appear once or multiple times in the citations?

**Options:**
- A. Once only (recommended)
- B. Multiple times, preserving duplicates
- C. Once, but track the count
- D. Other (please describe)

**Why A is recommended:** Citations are a unique set of sources. The order of first mention is preserved, but each rule appears once.

[Answer]: A, Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call.

---

## Question 5: Empty or whitespace-only text
Should `split_into_rules()` skip rules that have only whitespace after their heading?

**Options:**
- A. No, include them with empty/whitespace text as-is (recommended)
- B. Yes, skip them entirely
- C. Raise an error
- D. Other (please describe)

**Why A is recommended:** The handbook shouldn't have empty rules, but if it does, the embedding and storage can handle it. Tests verify 12 rules are found.

**[Answer]: A, No, include them with empty/whitespace text as-is

---

## Question 6: Case sensitivity for rule ID matching
When searching for rule IDs in the reply, should the match be case-sensitive?

**Options:**
- A. Yes, exact match required: FIN-001 only (recommended)
- B. No, accept fin-001 or Fin-001
- C. Match the pattern but normalize to uppercase
- D. Other (please describe)

**Why A is recommended:** The handbook uses uppercase (FIN-001), and the given RULE_ID pattern in `handbook_search.py` is `\b[A-Z]+-\d{3}\b`, which is case-sensitive.

**[Answer]: A, Yes, an exact match, as the given RULE_ID pattern in handbook_search.py does.

## Assumptions

Based on the code I've read, I'm assuming:

1. **The handbook format is stable**: Each rule starts with `### **RULE-ID Title**` as the RULE_ID_PATTERN expects.

2. **Chroma query returns results sorted best-first**: The collection.query() with n_results=TOP_K returns passages in descending similarity order.

3. **The cleaned handbook has no nested headings**: After `clean_markdown()`, each rule is a top-level `###` heading with text until the next `###`.

4. **Empty passages list means no citations**: If the search returns no passages or they're all filtered out, citations should be omitted from the response.

5. **Rule IDs in reply are separated by word boundaries**: The regex `\b[A-Z]+-\d{3}\b` will correctly match rule IDs without matching partial strings like "AFIN-001" or "FIN-001X".

Please confirm these assumptions or let me know if any need adjustment.
