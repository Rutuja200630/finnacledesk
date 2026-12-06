# Module 4: Execution Plan

## Files to change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function body. This is the only application code change for this module.

**What will be added:**
- Vendor normalization helper (inline, inside the function): strips spaces, collapses multiple spaces to one, converts to uppercase
- Duplicate set construction: build a set of `(normalized_vendor, date_object)` tuples from `earlier_claims` 
- Three rule checks:
  1. FIN-001: check if amount is within the meal limit for the grade
  2. FIN-003: check if the expense date is within 30 days
  3. FIN-008: check if (normalized_vendor, expense_date) is in the duplicate set
- Decision logic: determine if approved, refused, or manager_review based on the three checks
- Checks array construction: build the return value with all three checks documented

**What will NOT be changed:**
- The function signature (it's given in the docstring)
- The docstring (it's the contract)
- The import statement (only `datetime.date` is needed, already imported)

## Tests

### Existing tests (locked, will not change)
`tests/test_module4.py` contains 11 tests that cover:
- All three rules passing → approved
- Exactly at limit → passes
- One rupee over limit → manager review
- Different limits by grade
- Unknown grade → manager review
- 30 days old → passes
- 31 days old → refused
- Duplicate detection with vendor normalization
- Same vendor, different date → not a duplicate
- Duplicate takes priority over deadline failure
- Checks array has non-empty "checked" strings

### Additional tests (optional)
No additional tests are needed. The locked tests are comprehensive. If I want to add tests for edge cases (e.g., empty vendor in earlier_claims, future expense date, negative amount), I would create a new file `tests/test_module4_extra.py`, but this is not required for the module.

## What will NOT be done

1. **No changes to given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` remain unchanged.

2. **No changes to tests/test_module4.py:** This file is locked.

3. **No configuration changes:** No changes to the rule card CSV, employees CSV, or any data files.

4. **No UI changes:** The chat page already works; this module only fills in the decision logic.

5. **No additional guardrails in decide_claim():** The desk's additional guardrails (AUTO-001 checks for category, receipt text, and total limit) are already implemented in `claim_decision.py` and are outside the scope of this module.

## Order of work

1. Read `claim_rules.py` to understand the current state
2. Write the code generation plan with detailed steps
3. Implement `decide_claim()` following the plan
4. Run `uv run pytest tests/test_module4.py` to verify the implementation
5. Run `uv run pytest` to ensure earlier tests still pass
6. Run `uv run check.py` for code quality
7. Test the full flow: file RC-14.png as E012 and confirm approval

## Verification

**Unit tests:** `uv run pytest tests/test_module4.py` must show all tests passed.

**Integration test:** Filing RC-14.png as E012 through `ask.py` must result in "Approved automatically (AUTO-001)".

**Code quality:** `uv run check.py` must pass with no failures.

**Regression:** `uv run pytest` must pass all tests, including those from earlier modules.
