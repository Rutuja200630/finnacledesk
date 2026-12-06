"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Extract inputs from the claim dict
    grade = claim["grade"]
    vendor = claim["vendor"]
    expense_date = date.fromisoformat(claim["expense_date"])
    amount = claim["amount"]
    
    # Step 2: Build the duplicate detection set
    def normalize_vendor(v):
        """Normalize vendor: strip spaces, collapse multiple spaces to one, uppercase."""
        return " ".join(v.split()).upper()
    
    duplicate_set = {
        (normalize_vendor(c["vendor"]), date.fromisoformat(c["expense_date"]))
        for c in earlier_claims
        if c.get("vendor") and c.get("expense_date")
    }
    
    # Step 8: Helper for currency formatting
    def rupees(amt):
        """Format amount with rupee symbol."""
        return f"₹{amt:,.0f}" if float(amt).is_integer() else f"₹{amt:,.2f}"
    
    # Step 3: Check FIN-001 meal limit
    limit = rules["meal_limit"].get(grade)
    if limit is not None:
        fin001_passed = amount <= limit
        fin001_checked = f"{rupees(amount)} against limit {rupees(limit)} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"{rupees(amount)} for grade '{grade}' (no limit found)"
    
    check_fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal expense within limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 4: Check FIN-003 deadline
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"{age_days} days old, {'within' if fin003_passed else 'exceeds'} {max_age}-day limit"
    
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Expense within 30-day deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Step 5: Check FIN-008 duplicate
    normalized_vendor = normalize_vendor(vendor)
    is_duplicate = (normalized_vendor, expense_date) in duplicate_set
    fin008_passed = not is_duplicate
    fin008_checked = f"{vendor} on {expense_date}: {'duplicate found' if is_duplicate else 'not a duplicate'}"
    
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Step 6: Store all three checks in a list
    checks = [check_fin001, check_fin003, check_fin008]
    
    # Step 7: Determine the decision and decided_by
    # Check duplicates first (FIN-008 wins over deadline)
    if not checks[2]["passed"]:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    
    # Then check deadline
    if not checks[1]["passed"]:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    
    # Then check meal limit (goes to manager review, not refusal)
    if not checks[0]["passed"]:
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    
    # All three passed
    return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
