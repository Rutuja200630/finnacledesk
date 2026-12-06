# Requirements Verification Questions - Module 3a

## Question 1: Empty Input Model Pattern
The tool must have no inputs to prevent the model from naming an employee. Should the Pydantic input model be:

A. An empty class with `pass` only  
B. A class that explicitly inherits from `BaseModel` with no fields (recommended)  
C. No input model at all, just an empty parameter list  
D. Other (please describe)

**Recommendation:** B - Follow the existing pattern in `search_handbook` where we use a Pydantic model for validation, but with zero fields to enforce no inputs.

**Why:** Consistency with the existing codebase pattern, explicit validation that no arguments are passed, and clear self-documenting code.

[Answer]: B

---

## Question 2: Error Message for Missing Asker
When a call has no asker_id in the meta, what should the error message say?

A. "Missing asker_id in request meta"  
B. "No employee context provided" (recommended)  
C. "Unauthorized: asker not identified"  
D. Other (please describe)

**Recommendation:** A - Direct and technical, matches the security requirement and helps debugging.

**Why:** The test expects "asker" in the error message (lowercase), and being explicit about what's missing helps anyone reading logs understand the issue immediately.

[Answer]: A

---

## Question 3: Return Format for Claims
What should the tool return when an employee has no claims?

A. An empty list `[]` (recommended)  
B. `null`  
C. An object with a message like `{"claims": [], "message": "No claims found"}`  
D. Other (please describe)

**Recommendation:** A - The test expects a list, and an empty list is the natural "no results" for a collection.

**Why:** Simpler for the AI model to handle, matches Python and JSON conventions, and the test `test_an_unknown_employee_gets_no_claims` expects `[]`.

[Answer]: A

---

## Question 4: Fields to Return
Which fields from expense_claims.csv should the tool return?

A. All fields except decided_by (recommended)  
B. All fields including decided_by  
C. Only claim_id, expense_date, amount, status  
D. Other (please describe)

**Recommendation:** A - Return all fields except `decided_by`, which is internal workflow data not needed by employees checking their own claims.

**Why:** The test checks for these specific fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on. The decided_by field is internal and not in that list.

[Answer]: A

---

## Assumptions

1. **CSV file location:** The expense_claims.csv file is at `data/expense_claims.csv` relative to the project root (confirmed by reading existing files).

2. **Date format in CSV matches output:** The CSV already has dates in YYYY-MM-DD format, so no conversion is needed.

3. **Amount field is numeric in CSV:** The CSV has amounts as numbers (e.g., 650, 900), and we'll return them as-is in rupees.

4. **Sorting by newest first:** "Newest first" means sorting by expense_date in descending order (most recent date first).

5. **No authentication beyond asker_id:** The tool trusts that the desk has already authenticated the user and correctly set asker_id in the meta.

6. **Employee_id in claims always matches a valid employee:** We won't validate that the employee exists in employees.csv; if someone has claims, they're valid.
