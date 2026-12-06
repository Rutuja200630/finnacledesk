# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**What changes:** Fill the `split_into_rules(text)` function (currently raises NotImplementedError).

**Why:** This function parses the cleaned handbook markdown into individual rule passages that can be embedded and stored in Chroma.

**How:**
- Use `RULE_ID_PATTERN.finditer()` to find all headings matching `### **[A-Z]+-\d{3} Title**`
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from the end of this heading to the start of the next heading (or end of document)
- Strip whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, full_content

**Edge cases handled:**
- Empty text between headings: Include the rule with empty string
- Malformed headings (non-matching level-3 headings): Raise an error to fail fast

---

### 2. `handbook_search.py` - Implement `search()`
**What changes:** Fill the `search(question)` function (currently raises NotImplementedError).

**Why:** This function performs the semantic search to find relevant handbook rules for a given question.

**How:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K, include=["metadatas", "distances"])`
- For each result, extract metadata fields (rule_id, title, text, source) and calculate score = max(0, min(1, 1 - distance))
- Return list of passage dicts sorted best first (Chroma already returns them in order)

**Edge cases handled:**
- Score clamping: Ensure all scores are in [0, 1] even if distance has numerical errors
- Empty results: Return empty list if no passages found

---

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What changes:** Fill the `found_rule_ids(reply, passages)` function (currently raises NotImplementedError).

**Why:** This function filters Gemini's cited rule IDs to only those that the search actually found, preventing hallucinated sources.

**How:**
- Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- Filter to keep only IDs in the valid set
- Deduplicate while preserving order (use dict.fromkeys() or manual list building)
- Return the filtered, deduplicated list

**Edge cases handled:**
- Duplicate mentions: Each ID appears only once, at first mention position
- Case sensitivity: Use exact regex match (uppercase only)
- Made-up IDs: Filtered out by the valid set check

---

## Tests to Write

**No new test files needed.** The locked tests in `tests/test_module2.py` already cover all requirements:
- `test_the_handbook_splits_into_its_12_rules` - Verifies 12 rules extracted
- `test_each_rule_has_its_id_title_and_text` - Verifies structure and text boundaries
- `test_the_closest_rule_comes_first` - Verifies search scoring
- `test_passages_are_best_first_with_all_their_fields` - Verifies search output format
- `test_only_rule_ids_the_search_found_are_kept` - Verifies filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source` - Verifies end-to-end filtering
- `test_live_the_meal_question_finds_fin_001` - Live integration test (skipped by default)

---

## What Will NOT Be Done

1. **No changes to given helpers:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, `download_handbook()`, `clean_markdown()` remain unchanged.

2. **No changes to handler.py:** The search integration, citation building, and confidence scoring logic is already implemented.

3. **No changes to UI or server:** `main.py` and `ui/` are complete from Module 1.

4. **No changes to locked tests:** `tests/test_module2.py` is read-only.

5. **No dependency changes:** `chromadb==1.5.9` is pinned and correct.

6. **No .env changes:** Keys remain in `.env` and are never printed.

---

## Implementation Order

1. **First:** `split_into_rules()` - Foundation for everything else
2. **Second:** `search()` - Enables handbook search
3. **Third:** `found_rule_ids()` - Completes the citation filtering

This order allows incremental testing: after step 1, we can build the index; after step 2, we can search it; after step 3, the full flow works end-to-end.

---

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module2.py` - All tests pass except live test
2. Run `uv run build_index.py` - Completes with "Rules indexed: 12"
3. Run `uv run ask.py "What is my meal limit?" --as E012` - Cites FIN-001
4. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - No citation for FIN-099
5. Run `uv run check.py` - All checks pass
