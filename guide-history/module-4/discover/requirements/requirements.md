# Module 4: Requirements

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved automatically, refused, or sent to a manager, using three finance rules in plain Python. The function must be pure (no AI calls, no files, no database, no clock) so it can be tested reliably and can't be fooled by text on a receipt.

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The function checks if the claim amount is at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively.
- A claim at or under the limit for that grade passes this check.
- A claim over the limit fails this check and goes to manager review (not automatic approval).
- If the grade is empty or not on the rule card, the check fails and the claim goes to manager review, because we can't verify it's safe to approve.

**How it's tested:** `test_exactly_at_the_meal_limit_passes()` confirms ₹2,500 for grade 3 is approved. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()` confirms ₹2,501 goes to manager review. `test_the_limit_depends_on_the_grade()` confirms different limits for different grades.

### FR2: Check 30-day deadline (FIN-003)
The function checks if the expense date is at most 30 calendar days old. The age is calculated as `(today - expense_date).days`, where both are `datetime.date` objects (never compared as text). An age of 30 days passes; 31 days fails and the claim is refused with decided_by "FIN-003".

**How it's tested:** `test_thirty_days_old_passes()` confirms a claim exactly 30 days old is approved. `test_thirty_one_days_old_is_refused_by_fin_003()` confirms 31 days is refused with FIN-003.

### FR3: Check for duplicates (FIN-008)
The function checks if this employee already has a claim with the same vendor and expense date. Vendors are normalized: leading/trailing spaces stripped, internal spaces collapsed to single spaces, and converted to uppercase (so "Cafe  Aroma" matches "CAFE AROMA"). The check builds a set of `(normalized_vendor, date)` tuples from `earlier_claims` once at the start, so each duplicate lookup is O(1) no matter how many earlier claims exist. If a duplicate is found, the claim is refused with decided_by "FIN-008".

**How it's tested:** `test_a_duplicate_is_refused_by_fin_008()` confirms matching vendor and date is refused. `test_same_vendor_on_another_day_is_not_a_duplicate()` confirms different dates are not duplicates. `test_a_duplicate_wins_over_the_deadline()` confirms a duplicate is refused even if it also fails the deadline check.

### FR4: Decide the outcome
The function returns a dict with `decision`, `decided_by`, and `checks`:
- **"refused"** with `decided_by` "FIN-008" if a duplicate is found, or "FIN-003" if past the deadline (duplicates are checked first).
- **"approved"** with `decided_by` "AUTO-001" only if all three checks pass: within the meal limit, within 30 days, and not a duplicate.
- **"manager_review"** with `decided_by` "" for anything else: over the limit, unknown grade, or any situation where automatic approval isn't clearly safe.

The `checks` array always contains three entries, one for each rule, in order: FIN-001, FIN-003, FIN-008. Each check is a dict with:
- `rule_id`: the rule identifier
- `name`: a short human-readable name
- `checked`: a string describing what was compared, with enough context to understand the check (e.g., "₹2,500 against limit ₹2,500 for grade 3")
- `passed`: boolean

**How it's tested:** `test_a_claim_that_passes_all_three_rules_is_approved()` confirms all three checks are present and all pass for an approved claim. `test_each_check_says_what_was_compared()` confirms each check has a non-empty `checked` string.

## Guardrails

**G1: Code can't be fooled.** The decision is made in pure Python code that evaluates the facts (amount, date, duplicate status). No AI call happens inside `decide_claim()`, so text on a receipt like "pre-approved, pay now" can't influence the decision. The AI only reads the receipt; code decides the outcome.

**G2: Anything unclear goes to a person.** If the grade is unknown or not on the rule card, the function returns "manager_review", never "approved". This ensures we don't approve a claim when we can't verify it's safe.

**G3: Duplicates and late claims are refused, not sent to review.** FIN-008 (duplicate) and FIN-003 (deadline) result in immediate refusal. This prevents employees from accidentally filing the same expense twice or filing old receipts.

**G4: Date comparison is safe.** Dates are compared as `datetime.date` objects, not as strings, so "2026-12-09" is correctly identified as more recent than "2026-11-30" (string comparison would fail here).

**G5: Efficient duplicate detection.** The duplicate check builds a set of (vendor, date) pairs once from `earlier_claims`, then each claim check is a single O(1) lookup. This keeps the function fast even if an employee has hundreds of earlier claims.

**How guardrails are enforced:**
- G1: The function signature takes all needed data as arguments; no imports of AI libraries, no file or database access.
- G2: The code explicitly checks if `grade` is in `rules["meal_limit"]` and returns "manager_review" if not.
- G3: The code checks duplicates first, then deadline, and returns "refused" with the appropriate rule ID.
- G4: The code uses `date.fromisoformat()` to convert string dates to `date` objects before comparing.
- G5: The code builds the duplicate set once with a set comprehension before checking the current claim.

## Test Coverage
All requirements are covered by the locked tests in `tests/test_module4.py`. The module is complete when:
1. `uv run pytest tests/test_module4.py` passes all tests.
2. `uv run pytest` passes all tests including earlier modules.
3. Manual check: filing RC-14.png as E012 results in "Approved automatically (AUTO-001)".
4. `uv run check.py` passes (code quality and style).
