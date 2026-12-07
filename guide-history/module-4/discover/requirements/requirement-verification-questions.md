# Module 4: Requirements Verification Questions

## Question 1: Date comparison boundary
When checking if a claim is within 30 days, should we use:
- **A. Strict less-than-or-equal** (expense_date + 30 days >= today, so 30 days old passes, 31 fails) ✓ Recommended
- B. Strict less-than only (expense_date + 30 days > today, so 29 days passes, 30 fails)
- C. Use max_age_days as "must be strictly less than 30 days"
- D. Other (please describe)

**Why:** The docstring says "30 days passes, 31 fails" and the test confirms this. I recommend option A: the age in days is `(today - expense_date).days`, and it passes when age <= 30.

[Answer]:A

---

## Question 2: Vendor normalization details
When normalizing vendor names for duplicate detection, should we:
- **A. Strip leading/trailing spaces, collapse internal spaces to single spaces, convert to uppercase** ✓ Recommended
- B. Remove all spaces entirely
- C. Only strip leading/trailing, keep internal spaces as-is
- D. Other (please describe)

**Why:** The docstring shows "Cafe  Aroma" matching "CAFE AROMA", which means we collapse multiple spaces to one and ignore case. This is the safest approach for catching real duplicates without being too strict.

[Answer]:A

---

## Question 3: Order of refusal rules
The docstring says duplicates are checked after the meal limit and deadline. If a claim fails multiple rules, should we:
- **A. Report the first failed rule in order: meal limit, then deadline, then duplicate** 
- B. Report duplicate (FIN-008) first if it's a duplicate, even if other rules also fail ✓ Recommended
- C. Report all failures and choose the most severe
- D. Other (please describe)

**Why:** The docstring says "refused with decided_by FIN-008 if a duplicate, else FIN-003 if past the deadline", and the test confirms a duplicate wins over the deadline. This means we check duplicates first and refuse immediately if found, otherwise check the deadline. The meal limit sends to manager review (not refusal) so it doesn't compete.

[Answer]: B

---

## Question 4: Empty vendor or date handling
If earlier_claims contains a claim with an empty vendor or missing expense_date, should we:
- **A. Skip it when building the duplicate set** ✓ Recommended
- B. Treat empty string as a valid vendor and compare it
- C. Raise an error
- D. Other (please describe)

**Why:** An empty vendor or missing date can't meaningfully match a valid claim. Skipping such entries is the safest: we won't falsely refuse a claim, and if the current claim has an empty vendor, it won't match the empty ones in the set either (or we can handle that separately).

[Answer]: A

---

## Question 5: Checks array structure
Each check should record rule_id, name, checked (what was compared), and passed. Should the "checked" string:
- **A. Show the actual values compared with context, like "₹2,500 against limit ₹2,500 for grade 3"** ✓ Recommended
- B. Show only the values: "2500 vs 2500"
- C. Show a generic message: "meal limit check for grade 3"
- D. Other (please describe)

**Why:** The test says `assert check["checked"] and isinstance(check["passed"], bool)`, so it must be a non-empty string. Looking at `claim_decision.py`, the checks are shown to users, so clear, readable strings with context (like the currency symbol and what grade) are most useful. This also matches the style in `claim_decision.py`.

[Answer]:A

---

## Assumptions

Based on the docstring, tests, and existing code, I'm assuming:

1. **The `claim` dict always has all required keys** (`employee_id`, `grade`, `vendor`, `expense_date`, `amount`), because `claim_decision.py` builds it from validated data.

2. **`expense_date` in both `claim` and `earlier_claims` is a string "YYYY-MM-DD"**, which we convert to `date` for comparison. The tests pass strings, and Python's `date.fromisoformat()` handles this cleanly.

3. **`amount` in `claim` is a number** (int or float), not a string, because the tests pass raw numbers and `claim_decision.py` converts it with `float()`.

4. **`earlier_claims` contains only this employee's claims**, not all claims in the system. The docstring says "this employee's claims already on file", and `claim_decision.py` calls `get_claims_for(claim["employee_id"])`.

5. **A claim with grade "" or a grade not on the rule card goes to manager review**, never approval, because we can't verify it's under the limit.

6. **The function returns immediately on the first refusal** (duplicate or deadline), so the checks array may be incomplete if we stop early. However, looking at the tests, all three checks are always present. I'll generate all three checks before deciding, so the checks array is always complete for transparency.

Please confirm these assumptions or let me know if anything should be different.
