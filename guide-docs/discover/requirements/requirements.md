# Module 5: Requirements - Signed Links and "First Click Wins"

## Goal

Implement four functions in `links.py` that enable secure manager approval decisions. Each Approve or Reject link carries an HMAC-SHA256 signature that prevents forgery. A manager's decision is recorded exactly once, even if they click the same link multiple times or click both links.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign(payload, key)` function creates a cryptographic signature of the payload string using HMAC-SHA256 with the provided secret key.

**Behavior:**
- Input: payload (string), key (bytes)
- Output: 64 lowercase hexadecimal characters representing the HMAC-SHA256 digest
- The payload is encoded as UTF-8 before signing

**How tested:** `test_the_signature_is_hmac_sha256_in_hex()` verifies that the same payload with the same key produces a consistent signature, different payloads produce different signatures, and the output is exactly 64 hex characters in [0-9a-f].

### FR2: Token Generation
The `make_token(claim_id, decision, expires_at, key)` function builds a signed token in the format: `claim_id.decision.expires_at.signature`

**Behavior:**
- Concatenates claim_id, decision, and expires_at with dots
- Calls `sign()` on this concatenated string
- Appends the signature as the fourth dot-separated component
- Returns the complete token string

**How tested:** `test_a_good_link_works()` verifies the token has exactly three dots (four parts) and starts with the correct claim_id and decision.

### FR3: Token Validation
The `check_token(token, key, now)` function validates a token's format, signature, and expiry.

**Behavior:**
- Strips leading/trailing whitespace from the token
- Validates format: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is 1-12 digits, signature is exactly 64 lowercase hex characters [0-9a-f]
- Verifies signature by recomputing HMAC-SHA256 of the first three parts and comparing with `hmac.compare_digest()` (never `==`)
- Checks expiry: token is expired if `now >= expires_at`
- Returns `("ok", claim_id, decision)` if all checks pass
- Returns `("invalid", "", "")` for format or signature problems
- Returns `("expired", claim_id, decision)` if token is valid but expired

**How tested:**
- `test_a_changed_letter_is_refused()` verifies any character change in any part returns "invalid"
- `test_a_link_signed_with_another_key_is_refused()` verifies signature validation
- `test_a_badly_formed_token_is_refused()` verifies format validation
- `test_an_expired_link_is_refused()` verifies expiry check with `now >= expires_at`

### FR4: Atomic Decision Recording
The `record_decision(conn, claim_id, new_status)` function records the manager's decision only if the claim is still waiting for review.

**Behavior:**
- Executes one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- The WHERE clause ensures only claims still in 'manager_review' status are updated
- Returns `True` if exactly one row was updated (this click was first)
- Returns `False` if zero rows were updated (decision already recorded)
- Does not commit the transaction; the caller manages commit/rollback

**How tested:**
- `test_the_first_click_records_the_decision()` verifies the first call returns True and updates the database
- `test_a_second_click_changes_nothing()` verifies the second call returns False and status remains unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()` verifies claims with other statuses are never modified

## Guardrails

### G1: Signature Timing-Attack Protection
**What must never happen:** An attacker should not be able to guess parts of the secret key by measuring how long signature comparison takes.

**How code enforces it:** Always use `hmac.compare_digest()` to compare signatures, never `==`. This function takes constant time regardless of where the difference occurs, preventing timing analysis.

### G2: Race Condition Protection
**What must never happen:** Two simultaneous clicks on Approve and Reject (or the same link twice) must not both succeed.

**How code enforces it:** The `record_decision()` function uses one guarded UPDATE statement with `WHERE status = 'manager_review'` in the condition. The first transaction to commit changes the status, so the second transaction's WHERE clause no longer matches and updates zero rows. This is atomic at the database level.

### G3: Link Forgery Prevention
**What must never happen:** An attacker should not be able to create a valid approval link without the secret key, or modify an existing link to approve a different claim.

**How code enforces it:** Every token includes an HMAC-SHA256 signature computed over claim_id, decision, and expiry. Any change to these values invalidates the signature, and without the secret key (stored in `data/approval.key` with owner-only permissions), the signature cannot be recomputed.

### G4: Expired Link Protection
**What must never happen:** A link that has reached or passed its expiry time must not be accepted.

**How code enforces it:** The `check_token()` function compares `now >= expires_at` and returns "expired" outcome. The calling code in `approvals.py` refuses expired tokens before attempting to record any decision.

### G5: Key Confidentiality
**What must never happen:** The secret key must never appear in logs, commits, or error messages.

**How code enforces it:** The key is passed as a function argument and never printed, logged, or stored by `links.py`. The key file `data/approval.key` is already in `.gitignore`. Code only handles the key in memory during signature operations.

## Testing Summary

**Unit tests in `tests/test_module5.py`:** Seven tests verify signature generation, token creation, validation logic (format, signature, expiry), and atomic decision recording.

**Integration test:** `uv run approvals.py list` shows approval links, then `uv run approvals.py decide "<link>"` records the decision once and refuses the second click.

**Static analysis:** `uv run check.py` verifies code quality and security patterns.
