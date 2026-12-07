# Module 5: Execution Plan

## Overview
This module implements four functions in `links.py` to enable secure manager approval decisions with signed links and atomic "first click wins" logic. No new files are created; only `links.py` is modified.

## Files to Change

### 1. `links.py`
**What changes:** Fill in the four empty functions with their implementations.

**Functions to implement:**

1. **`sign(payload: str, key: bytes) -> str`**
   - Import `hmac` and `hashlib` at the top of the file
   - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)` to create the signature
   - Return `.hexdigest()` to get the 64 lowercase hex characters

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Build the payload by joining claim_id, decision, and expires_at with dots
   - Call `sign(payload, key)` to get the signature
   - Return payload + "." + signature

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Import `re` at the top of the file for pattern matching
   - Strip whitespace from the token
   - Use regex pattern to validate format: `^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$`
   - If pattern doesn't match, return `("invalid", "", "")`
   - Extract the four parts: claim_id, decision, expiry, provided_signature
   - Recompute the signature by calling `sign()` on the first three parts joined by dots
   - Use `hmac.compare_digest(computed_signature, provided_signature)` to compare
   - If signatures don't match, return `("invalid", "", "")`
   - Check expiry: if `now >= int(expiry)`, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute UPDATE query: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Use parameters: `(new_status, claim_id)`
   - Get the row count with `cursor.rowcount`
   - Return `True` if rowcount is 1, `False` if rowcount is 0
   - Do not call `commit()` - the caller manages the transaction

## Tests to Run

### Unit tests
- `uv run pytest tests/test_module5.py` - verifies all four functions work correctly
- `uv run pytest` - ensures earlier modules' tests still pass

### Integration tests
- `uv run approvals.py list` - shows waiting claims with approval links
- `uv run approvals.py decide "<link>"` - records decision once, refuses second click

### Static analysis
- `uv run check.py` - verifies code quality and security patterns

## What We Will Not Do

- **Not creating new files:** All work is in the existing `links.py`
- **Not modifying given files:** `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` remain unchanged
- **Not changing the token format:** Using the exact format specified in docstrings
- **Not adding logging:** The key must never appear in logs
- **Not adding extra validation:** Only the validation specified in requirements (claim ID pattern, decision values, signature format)
- **Not handling transactions:** `record_decision()` doesn't commit; the caller manages transactions

## Security Considerations

**Why `hmac.compare_digest()`:** This function takes constant time regardless of where the difference is in the two strings. Using `==` would return as soon as the first difference is found, allowing an attacker to measure timing and guess the signature byte by byte.

**Why guarded UPDATE:** Reading the status first and then updating in a separate statement would create a race condition. Two simultaneous clicks could both read 'manager_review', then both update. The WHERE clause in a single UPDATE ensures only the first transaction succeeds.

**Why no commit in `record_decision()`:** The caller (`approvals.py`) manages a transaction that updates both the `claims` table and the `approval_requests` table. If `record_decision()` committed, the caller couldn't roll back both changes together if the second update fails.

## Implementation Order

1. Add imports (`hmac`, `hashlib`, `re`) to `links.py`
2. Implement `sign()` - simplest function, used by others
3. Implement `make_token()` - calls `sign()`
4. Implement `check_token()` - most complex, uses `sign()` for verification
5. Implement `record_decision()` - independent database function
6. Run tests after all four functions are complete
