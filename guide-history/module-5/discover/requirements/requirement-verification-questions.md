# Module 5: Requirement Verification Questions

## Question 1: Token expiry boundary behavior
When checking if a token has expired, should a token be rejected when `now` equals `expires_at`, or only when `now` is strictly greater than `expires_at`?

**Options:**
- A. Reject when `now >= expires_at` (token is expired at the exact expiry moment)
- B. Reject when `now > expires_at` (token is still valid at the exact expiry moment)
- C. Use a grace period (e.g., 60 seconds after expiry)
- D. Other (please describe)

**Recommended:** A - This matches common security practice where tokens expire at the exact moment specified.

[Answer]: D at or after the expiry it is expired

---

## Question 2: Invalid token validation order
When a token has multiple problems (wrong format, bad signature, and expired), which outcome should `check_token()` return?

**Options:**
- A. Return "invalid" for any format or signature problem, even if also expired
- B. Return "expired" if the token is expired, even if signature is wrong
- C. Return the first problem found in order: format, signature, then expiry
- D. Other (please describe)

**Recommended:** A - Security best practice is to reject malformed or forged tokens immediately without revealing timing information about expiry.

[Answer]: A

---

## Question 3: Claim ID format validation
Should `check_token()` validate that claim_id matches the pattern `EXP-\d+` (like EXP-0035), or just check that it's present and not empty?

**Options:**
- A. Validate the full pattern: must be EXP- followed by one or more digits
- B. Only check that claim_id is not empty
- C. No validation needed - any string is acceptable
- D. Other (please describe)

**Recommended:** A - The docstring specifies "claim IDs look like EXP-0035", and the test pattern shows this exact format.

[Answer]: A

---

## Question 4: Signature hex character validation
The signature should be 64 hexadecimal characters. Should we accept uppercase hex letters (A-F) or only lowercase (a-f)?

**Options:**
- A. Only lowercase (a-f) - signature must be exactly 64 characters from [0-9a-f]
- B. Accept both uppercase and lowercase
- C. Convert to lowercase before comparison
- D. Other (please describe)

**Recommended:** A - The docstring specifies "64 lower-case hexadecimal characters" and the sign() function should output lowercase.

[Answer]: A

---

## Question 5: Database transaction behavior in record_decision()
Since `record_decision()` doesn't commit and `approvals.py` manages the transaction, should `record_decision()` handle any database errors, or let them propagate?

**Options:**
- A. Let all database errors propagate to the caller
- B. Catch and log database errors, return False
- C. Catch specific errors (e.g., constraint violations) and return False
- D. Other (please describe)

**Recommended:** A - The caller owns the transaction and should handle rollback. Clean error propagation makes debugging easier.

[Answer]: A

---

## Assumptions

1. **Token whitespace handling:** The token string may have leading/trailing whitespace from user copy-paste. We'll strip it in `check_token()` before validation.

2. **Decision values:** The decision field in tokens will only be "approve" or "reject" (lowercase), matching the DECISIONS dictionary in approvals.py.

3. **Expiry timestamp format:** The expiry in the token is a Unix timestamp (seconds since 1970 UTC) as an integer, not a floating-point number.

4. **Status values in database:** The only valid initial status for manager decisions is 'manager_review'. Claims with any other status should not be changed.

5. **Thread safety:** While the guarded UPDATE provides atomicity, we assume SQLite's locking handles concurrent access at the connection level as configured by approvals.py.
