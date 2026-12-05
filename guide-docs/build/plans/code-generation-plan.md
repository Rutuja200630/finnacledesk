# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Read the existing function signature and docstring
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
- [x] For each match, extract `rule_id = match.group(1)` and `title = match.group(2)`
- [x] Calculate text boundaries: from `match.end()` to the start of the next match (or end of text)
- [x] Extract and strip whitespace from each rule's text
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Create dict with rule_id, title, text, full_content for each rule
- [x] Return the list of rule dicts
- [x] Handle edge case: raise error if a level-3 heading doesn't match the pattern

---

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Read the existing function signature and docstring
- [x] Call `question_vector = embed_question(question)` to convert question to vector
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K, include=["metadatas", "distances"])`
- [x] Extract results from the query response (ids, metadatas, distances)
- [x] For each result, build a passage dict with metadata fields (rule_id, title, text, source)
- [x] Calculate score for each passage: `score = max(0, min(1, 1 - distance))`
- [x] Add score to each passage dict
- [x] Return the list of passages (Chroma already returns them best-first)

---

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Read the existing function signature and docstring
- [x] Build a set of valid rule IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Filter the found IDs to keep only those in `valid_ids`
- [x] Deduplicate while preserving order: use `list(dict.fromkeys(filtered_ids))`
- [x] Return the deduplicated list

---

### Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py -v` and confirm all non-live tests pass
- [x] Check the output for the summary line showing passed tests
- [x] Confirm the live test is skipped (not failed)

---

### Step 5: Build the index
- [x] Run `uv run build_index.py`
- [x] Confirm it downloads/uses the handbook
- [x] Confirm it completes without error
- [x] Verify the final line says "Rules indexed: 12"

---

### Step 6: Test citations with FIN-001
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Parse the JSON output
- [x] Verify "FIN-001" appears in the citations list
- [x] Verify all citation IDs are mentioned in the reply text (no extras)

---

### Step 7: Test filtering of made-up rule IDs
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Parse the JSON output
- [x] Verify "FIN-099" does NOT appear in the citations list
- [x] Verify the reply likely says the rule doesn't exist or asks to contact Finance

---

### Step 8: Run system checks
- [x] Run `uv run check.py`
- [x] Verify all 8 checks pass, including "Handbook Index (Module 2)"
- [x] Confirm the script exits with code 0

---

### Step 9: Write test report
- [x] Document the pytest output with exact summary line
- [x] Document the build_index.py final line
- [x] Document the ask.py outputs showing FIN-001 cited and FIN-099 not cited
- [x] Document the check.py pass/fail results
- [x] Save report in this document

---

## Test Report

### 1. Unit Tests (pytest)
**Command:** `uv run pytest tests/test_module2.py -v`

**Output:**
```
================ 6 passed, 1 skipped in 3.86s ================
```

**Result:** ✅ All 6 non-live tests passed. The live test was skipped as expected.

---

### 2. Index Building
**Command:** `uv run build_index.py`

**Final Output Line:**
```
2026-12-05 16:47:26,956 - __main__ - INFO -   - Rules indexed: 12
```

**Result:** ✅ Index built successfully with exactly 12 rules.

---

### 3. Citation Test: FIN-001 (Real Rule)
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Citations Field:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only...",
    "source": "FinWorks Finance Policy",
    "score": 0.72
  }
]
```

**Reply excerpt:**
```
"Based on the FinWorks handbook, your meal limit depends on your grade...
* Grade 1: ₹1,500 (FIN-001)
* Grade 2: ₹2,000 (FIN-001)
* Grade 3: ₹2,500 (FIN-001)"
```

**Result:** ✅ FIN-001 is cited. Only FIN-001 appears in citations, matching what's mentioned in the reply.

---

### 4. Citation Test: FIN-099 (Made-up Rule)
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Citations Field:**
```json
(No "citations" field present in response)
```

**Confidence:**
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

**Reply:**
```
"The handbook passages provided do not contain information about rule FIN-099. 
Please ask the Finance team."
```

**Result:** ✅ FIN-099 is NOT cited. The desk correctly refuses to show a made-up rule as a source.

---

### 5. System Checks
**Command:** `uv run check.py`

**Output:**
```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✅ All 8 checks passed, exit code 0.

---

## Summary

All five success criteria met:
1. ✅ pytest passes (6 passed, 1 skipped)
2. ✅ build_index.py reports "Rules indexed: 12"
3. ✅ Meal question cites FIN-001 only
4. ✅ FIN-099 question shows no citation
5. ✅ check.py passes all 8 checks

---

## Notes

- Each step ticks its checkbox when completed in the same turn
- Real command output is quoted in the test report, never from memory
- If a test fails, debug and fix before moving to the next step
- The workflow requires stopping after Step 9 for student approval
