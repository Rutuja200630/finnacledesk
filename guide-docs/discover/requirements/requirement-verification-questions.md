# Requirements Verification Questions - Module 2

## Questions

### Q1: Handling malformed handbook headings
If the handbook has a heading that doesn't match `RULE_ID_PATTERN` (e.g., a plain `### Introduction` without a rule ID), should it be:

**Options:**
- A) Skipped entirely (not included in any rule)
- B) Treated as part of the previous rule's text
- C) Logged as a warning but processing continues
- D) Other (please describe)

**Recommended:** A - Skip it. The pattern is explicit, and tests expect exactly 12 rules from the saved handbook.

**Reason:** The tests verify 12 rules with valid IDs. Any non-matching heading is likely a section header, not a rule.

[Answer]: Raise an error and stop 

---

### Q2: Handling empty rule text
If a rule heading is immediately followed by another rule heading (no text between them), should:

**Options:**
- A) The rule be included with empty text ("")
- B) The rule be skipped
- C) An error be raised
- D) Other (please describe)

**Recommended:** A - Include it with empty text, let the embedding handle it.

**Reason:** The rule exists; embedding an empty passage won't break Chroma, and tests don't prohibit it.

[Answer]: A

---

### Q3: Score boundary handling
When calculating score = 1 - distance, if the distance is somehow > 1 (numerical error) or < 0, should we:

**Options:**
- A) Clamp to [0, 1] range (max(0, min(1, score)))
- B) Leave as-is and let the value be outside [0, 1]
- C) Raise an error
- D) Other (please describe)

**Recommended:** A - Clamp to [0, 1]. The spec says "kept between 0 and 1."

**Reason:** Cosine distance should be [0, 2], but numerical issues happen. Tests verify scores are in [0, 1].

[Answer]: A

---

### Q4: Order of rule IDs in found_rule_ids()
"In the order the reply first names them" - if a rule ID appears multiple times in the reply, should:

**Options:**
- A) It appear only once in the result, at the position of its first mention
- B) It appear multiple times
- C) The order be arbitrary as long as all found IDs are included
- D) Other (please describe)

**Recommended:** A - Once, at first mention position.

**Reason:** "First names them" implies the order of first appearance, and duplicate sources make no sense.

[Answer]: Best first, in the order Chroma returns them

---

### Q5: Case sensitivity for rule IDs
When scanning the reply for rule IDs (like "FIN-001"), should matching be:

**Options:**
- A) Case-sensitive: only "FIN-001" matches, not "fin-001"
- B) Case-insensitive: "fin-001" and "FIN-001" both match
- C) Normalize before comparison
- D) Other (please describe)

**Recommended:** A - Case-sensitive. The pattern is `[A-Z]+-\d{3}`.

**Reason:** The handbook uses uppercase consistently, and the regex requires uppercase letters.

[Answer]: an exact match, as the given RULE_ID pattern in handbook_search.py does

---

### Q6: Multiple rule IDs in one heading
If a heading somehow contained two IDs like "### FIN-001 FIN-002 Combined", should:

**Options:**
- A) Use the first ID (FIN-001) and ignore the rest
- B) Use the last ID
- C) This won't happen with the given handbook, so don't handle it
- D) Other (please describe)

**Recommended:** C - The pattern matches the structure "### **ID Title**", so this won't happen.

**Reason:** The saved handbook is well-formed, and tests don't require handling malformed headings.

[Answer]: C

---

## Assumptions

1. **The saved handbook is well-formed:** Every rule follows the pattern exactly, and there are exactly 12 rules as the tests expect.

2. **Chroma returns valid distances:** The cosine distance will be in [0, 2], though we'll clamp scores to [0, 1] for safety.

3. **TOP_K is small enough:** With 12 rules total, TOP_K=5 won't exceed the collection size.

4. **UTF-8 encoding:** All text processing assumes UTF-8, matching the existing code.

5. **Rule IDs are unique:** No two rules share the same ID in the handbook.

6. **Gemini's reply is text:** The reply from Gemini is plain text (not structured JSON), so we scan it with the RULE_ID regex.
