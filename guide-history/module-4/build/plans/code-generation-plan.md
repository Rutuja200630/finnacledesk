# Module 4: Code Generation Plan

## Steps to implement decide_claim()

- [x] **Step 1: Extract inputs from the claim dict**
  - Get `grade`, `vendor`, `expense_date` (string), and `amount` from the `claim` dict
  - Convert `expense_date` from string to `date` object using `date.fromisoformat(claim["expense_date"])`
  - This makes the values easier to work with in the subsequent steps

- [x] **Step 2: Build the duplicate detection set**
  - Define a helper function `normalize_vendor(v)` that strips leading/trailing spaces, collapses multiple spaces to one using `" ".join(v.split())`, and converts to uppercase
  - Build a set of `(normalized_vendor, date_object)` tuples from `earlier_claims`
  - Use a set comprehension: `{(normalize_vendor(c["vendor"]), date.fromisoformat(c["expense_date"])) for c in earlier_claims if c.get("vendor") and c.get("expense_date")}`
  - The `if` clause skips any earlier claims with missing vendor or date, so they don't cause errors or false matches

- [x] **Step 3: Check FIN-001 meal limit**
  - Get the meal limit for the grade from `rules["meal_limit"].get(grade)`
  - If the grade is not in the dict (returns `None`), the check fails
  - Otherwise, check if `amount <= limit`
  - Create the check dict with rule_id "FIN-001", name "Meal expense within limit for grade", checked string showing the amount, limit, and grade (using ₹ symbol), and passed boolean
  - Example checked string: `"₹2,500 against limit ₹2,500 for grade 3"` or `"₹1,800 for grade '' (no limit found)"` if grade is empty

- [x] **Step 4: Check FIN-003 deadline**
  - Calculate the age in days: `(today - expense_date).days`
  - Check if `age <= rules["max_age_days"]` (which is 30)
  - Create the check dict with rule_id "FIN-003", name "Expense within 30-day deadline", checked string showing the age and the limit, and passed boolean
  - Example checked string: `"30 days old, within 30-day limit"` or `"31 days old, exceeds 30-day limit"`

- [x] **Step 5: Check FIN-008 duplicate**
  - Normalize the current claim's vendor using the same helper function
  - Check if `(normalized_vendor, expense_date)` is in the duplicate set
  - Create the check dict with rule_id "FIN-008", name "Not a duplicate", checked string showing the vendor and date being checked, and passed boolean (`True` if NOT a duplicate)
  - Example checked string: `"Cafe Aroma on 2026-12-07: not a duplicate"` or `"Cafe Aroma on 2026-12-07: duplicate found"`

- [x] **Step 6: Store all three checks in a list**
  - Collect the three check dicts into a list: `checks = [check_fin001, check_fin003, check_fin008]`
  - This ensures the checks array is always complete, even if we decide on a refusal early

- [x] **Step 7: Determine the decision and decided_by**
  - Check duplicates first: if `not checks[2]["passed"]`, return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
  - Then check deadline: if `not checks[1]["passed"]`, return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
  - Then check meal limit: if `not checks[0]["passed"]`, return `{"decision": "manager_review", "decided_by": "", "checks": checks}`
  - Finally, if all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`
  - This order ensures duplicates win over deadline (as the test requires), and anything unclear goes to manager review, never approval

- [x] **Step 8: Format the checked strings with currency symbol**
  - Use a helper function `rupees(amount)` that formats the amount with the ₹ symbol: `f"₹{amount:,.0f}"` if the amount is a whole number, else `f"₹{amount:,.2f}"`
  - Apply this to the meal limit check's "checked" string
  - This matches the style in `claim_decision.py` and makes the checks readable for users

- [x] **Step 9: Run the tests**
  - Execute `uv run pytest tests/test_module4.py -v` to see detailed test results
  - Verify all 11 tests pass
  - If any test fails, examine the failure message, identify which rule or logic is wrong, and fix it

- [x] **Step 10: Run all tests for regression**
  - Execute `uv run pytest -v` to ensure earlier modules' tests still pass
  - This confirms the change to `claim_rules.py` doesn't break anything

- [x] **Step 11: Run code quality check**
  - Execute `uv run check.py` to verify code style, formatting, and quality
  - Fix any issues reported (unused imports, line length, etc.)

- [x] **Step 12: Test the full flow with RC-14.png**
  - Run `uv run ask.py --receipt receipts/RC-14.png --as E012` to file the receipt
  - Then run `uv run ask.py "Yes, file it" --as E012` to confirm
  - Verify the response includes "Approved automatically (AUTO-001)"
  - This confirms the implementation works end-to-end through the chat API

## Implementation notes

- **Vendor normalization:** `" ".join(vendor.split())` is a Python idiom that splits on any whitespace (collapsing multiple spaces, tabs, newlines) and rejoins with single spaces. Combined with `.strip().upper()`, it handles all the normalization requirements.

- **Date comparison safety:** Converting strings to `date` objects with `date.fromisoformat()` ensures we compare dates correctly. If a date string is malformed, the function will raise `ValueError`, which is appropriate: malformed data should fail loudly, not silently.

- **Duplicate set performance:** Building the set once at the start is O(n) where n is the number of earlier claims. Each duplicate check is then O(1). This is much faster than iterating through the list for each claim, especially if an employee has many earlier claims.

- **Checks array completeness:** Even though we return early on refusal, we build all three checks before deciding. This gives complete transparency: users and managers can see what was checked and what passed or failed, even for refused claims.

- **Currency formatting:** Using the ₹ symbol (Indian Rupee) makes the amounts clear and matches the domain (this is an Indian finance system). The format `{amount:,.0f}` adds thousands separators (e.g., "2,500") for readability.
