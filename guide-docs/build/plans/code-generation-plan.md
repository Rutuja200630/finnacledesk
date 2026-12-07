# Module 5: Code Generation Plan

## Step 1: Add required imports to links.py
- [x] Add `import hmac` at the top
- [x] Add `import hashlib` at the top  
- [x] Add `import re` at the top
- [x] Keep the existing `import sqlite3`

## Step 2: Implement the sign() function
- [x] Replace the `raise NotImplementedError()` line
- [x] Create HMAC object: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return `.hexdigest()` to get 64 lowercase hex characters
- [x] Verify the function signature matches: `sign(payload: str, key: bytes) -> str`

## Step 3: Implement the make_token() function
- [x] Replace the `raise NotImplementedError()` line
- [x] Build payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`
- [x] Verify the function signature matches: `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`

## Step 4: Implement the check_token() function
- [x] Replace the `raise NotImplementedError()` line
- [x] Strip whitespace from token: `token = token.strip()`
- [x] Define regex pattern: `pattern = re.compile(r'^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$')`
- [x] Match the pattern: `match = pattern.match(token)`
- [x] If no match, return `("invalid", "", "")`
- [x] Extract parts: `claim_id, decision, expiry_str, provided_sig = match.groups()`
- [x] Build payload from first three parts: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `computed_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(computed_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Convert expiry to int and check: `if now >= int(expiry_str): return ("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`
- [x] Verify the function signature matches: `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`

## Step 5: Implement the record_decision() function
- [x] Replace the `raise NotImplementedError()` line
- [x] Build SQL query: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Execute with parameters: `cursor = conn.execute(sql, (new_status, claim_id))`
- [x] Get the row count: `rowcount = cursor.rowcount`
- [x] Return `rowcount == 1` (True if one row updated, False if zero rows)
- [x] Verify no commit is called
- [x] Verify the function signature matches: `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`

## Step 6: Run Module 5 tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all 7 tests pass
- [x] Check for any import errors or syntax errors

## Step 7: Run all tests
- [x] Run `uv run pytest`
- [x] Verify all tests from earlier modules still pass
- [x] Confirm no regressions introduced

## Step 8: Run integration tests
- [x] Run `uv run approvals.py list` to see if there are waiting claims
- [x] If no waiting claims, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Run `uv run approvals.py list` again and copy an Approve link
- [x] Run `uv run approvals.py decide "<approve-link>"` and verify output is "Decision recorded: approved"
- [x] Run the same decide command again and verify output is "Decision already recorded"

## Step 9: Run static analysis
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any issues found

## Implementation Notes

**Why this order:** We implement `sign()` first because both `make_token()` and `check_token()` depend on it. The `record_decision()` function is independent and can be implemented last.

**Security reminder:** Always use `hmac.compare_digest()` for signature comparison, never `==`. This prevents timing attacks where an attacker could measure how long the comparison takes to guess parts of the signature.

**Transaction reminder:** The `record_decision()` function must NOT call `conn.commit()`. The caller (`approvals.py`) manages the transaction and commits both the claims table update and the approval_requests table update together.

**Testing strategy:** We test in three layers - unit tests verify each function works correctly in isolation, integration tests verify the functions work together through the CLI, and static analysis verifies code quality and security patterns.
