# Requirements - Module 2: RAG over the Finance Handbook

## Goal

Implement retrieval-augmented generation (RAG) so FinnacleDesk answers questions using the Finance handbook instead of Gemini's general knowledge. The desk must show only verified sources: rule IDs that the semantic search actually found, never IDs that Gemini invents.

## Functional Requirements

### FR1: Split handbook into searchable rules
**What:** Parse the handbook markdown into individual rules, each identified by its rule ID (like FIN-001), title, and text content.

**How:** The `split_into_rules()` function scans for headings matching `RULE_ID_PATTERN` (e.g., `### **FIN-001 Meals**`), extracts the rule ID and title, and captures all text from that heading until the next heading or end of document.

**Output:** A list of dicts, each containing:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule name (e.g., "Meals")
- `text`: The rule's paragraph content
- `full_content`: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** `test_the_handbook_splits_into_its_12_rules` verifies 12 rules are extracted. `test_each_rule_has_its_id_title_and_text` verifies FIN-001 has title "Meals", contains "2,500", and doesn't include FIN-003's text.

---

### FR2: Find relevant rules by semantic similarity
**What:** Given a question, find the TOP_K (5) most relevant handbook rules using vector similarity search.

**How:** The `search()` function converts the question to a vector using `embed_question()`, queries the Chroma collection via `open_collection()`, and returns passages sorted by relevance (best match first).

**Output:** A list of up to TOP_K passage dicts, each containing:
- `rule_id`, `title`, `text`, `source`: From the passage metadata
- `score`: Similarity score from 0 (unrelated) to 1 (identical meaning), calculated as `1 - cosine_distance` and clamped to [0, 1]

**Test:** `test_the_closest_rule_comes_first` verifies the highest-score passage is first. `test_passages_are_best_first_with_all_their_fields` verifies descending score order, scores in [0, 1], all required fields present, and length ≤ TOP_K.

---

### FR3: Filter citations to verified sources only
**What:** Extract rule IDs that Gemini mentions in its reply, keeping only those that the search actually found.

**How:** The `found_rule_ids()` function scans the reply text for all rule IDs matching the `RULE_ID` pattern (`[A-Z]+-\d{3}`), filters to keep only IDs present in the passages list, and returns them in the order the reply first mentions each one (deduplicated).

**Output:** A list of rule ID strings, in reply-mention order.

**Test:** `test_only_rule_ids_the_search_found_are_kept` verifies that when passages contain FIN-001 and FIN-003, and the reply mentions "FIN-099 and FIN-001", only ["FIN-001"] is returned (FIN-099 is filtered out). `test_a_made_up_rule_is_never_shown_as_a_source` verifies end-to-end that citations exclude invented IDs.

---

## Guardrails

### G1: Reject malformed handbook structure
**Risk:** A handbook with unexpected format could cause incorrect rule extraction, leading to missing rules or wrong text boundaries.

**Enforcement:** `split_into_rules()` raises an error if the handbook structure is unexpected (e.g., a level-3 heading that doesn't match `RULE_ID_PATTERN`). This fails fast rather than silently producing bad data.

**Test:** Manual: Run `uv run build_index.py` with the saved handbook; it must complete without error and report "Rules indexed: 12".

---

### G2: Never show invented rule IDs as sources
**Risk:** If Gemini hallucinates a rule ID like FIN-099, users might think it's a real policy, undermining trust.

**Enforcement:** `found_rule_ids()` acts as a whitelist filter: only IDs present in the search results can be returned. The function never calls an AI and never invents IDs.

**Test:** `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` verify that FIN-099 (not in passages) never appears in citations.

---

### G3: Scores accurately reflect similarity
**Risk:** Invalid scores (negative, >1, or NaN) could confuse confidence calculations or sorting logic.

**Enforcement:** `search()` clamps each score to [0, 1] using `max(0, min(1, 1 - distance))`. Cosine distance from Chroma should be [0, 2], so valid distances produce scores in [0, 1], and any numerical error is bounded.

**Test:** `test_passages_are_best_first_with_all_their_fields` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

---

## Testing Strategy

1. **Unit tests (locked):** `tests/test_module2.py` uses a saved handbook copy, fake embedder, and ephemeral Chroma collection. Tests run without API keys and verify:
   - Parsing: 12 rules, correct structure, text boundaries
   - Search: score calculation, sorting, field completeness
   - Filtering: only found IDs returned

2. **Integration test (live, skipped by default):** `test_live_the_meal_question_finds_fin_001` uses the real index and verifies FIN-001 appears in top 3 results for "What is my meal limit?"

3. **Build verification:** `uv run build_index.py` must complete and report "Rules indexed: 12".

4. **End-to-end CLI tests:**
   - `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099

5. **System checks:** `uv run check.py` verifies environment, endpoints, Gemini API, and handbook index exist.

---

## Summary

This module implements the retrieval layer of RAG: splitting the handbook into searchable chunks (FR1), finding relevant chunks by meaning (FR2), and filtering citations to verified sources (FR3). The guardrails ensure data integrity (G1), prevent hallucinated sources (G2), and maintain valid similarity scores (G3). All existing code remains unchanged; only three functions are implemented.
