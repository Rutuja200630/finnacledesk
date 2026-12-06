# Code Generation Plan: Module 3a - Employee Expense Claims Tool

## File: `finnacle_mcp_server/server.py`

### Step 1: Add empty Pydantic input model
- [x] Create `GetMyExpenseClaimsInput(BaseModel)` class after the `SearchHandbookInput` class
- [x] Leave the class body empty with just `pass` (no fields means no inputs allowed)
- [x] Add docstring: "The checked input of get_my_expense_claims (no fields)."

**Why:** Following the existing pattern from `SearchHandbookInput`. An empty Pydantic model validates that the tool receives no arguments, enforcing security so the AI model cannot specify which employee's claims to fetch.

### Step 2: Add the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] The function takes only `ctx: Context`, no other parameters

**Why:** The `@mcp.tool()` decorator registers this function as an MCP tool. Taking only `ctx` (no arguments) prevents the model from passing employee IDs. We return `str` (JSON) to match the existing `search_handbook` pattern.

### Step 3: Write comprehensive docstring for the AI model
- [x] Add docstring that describes:
  - What the tool does (returns the calling employee's expense claims)
  - Input: explicitly state "Takes no input"
  - Output format: "Returns a JSON list of expense claims, newest first"
  - Each field and format: claim_id (string), employee_id (string), expense_date (YYYY-MM-DD), vendor (string), category (string), amount (number in rupees), status (string), submitted_on (YYYY-MM-DD)

**Why:** The AI model reads this docstring to understand when and how to use the tool. Clear field descriptions help the model interpret results correctly.

### Step 4: Read and validate asker_id
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] Check `if not asker_id:`
- [x] If None, raise `ValueError("Missing asker_id in request meta")`
- [x] Add log: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Security guardrail G2. We must refuse calls without authentication. Using the existing `asker_id_from()` helper keeps the pattern consistent. Logging helps with debugging and audit trails.

### Step 5: Read expense_claims.csv
- [x] Import `csv` and `Path` at the top if not already imported
- [x] Calculate path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read with `csv.DictReader` using UTF-8 encoding
- [x] Read all rows into a list: `all_claims = list(csv.DictReader(f))`

**Why:** `DictReader` gives us each row as a dictionary with column names as keys, making filtering easy. Using `Path(__file__).parent.parent` makes the path relative to the server file, which works regardless of where the server runs from.

### Step 6: Filter claims for the asker
- [x] Filter: `my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]`

**Why:** This is the core security requirement (FR1, G1): an employee sees only their own claims. The filter matches employee_id from the CSV to asker_id from the authenticated request.

### Step 7: Sort by expense_date descending (newest first)
- [x] Sort: `my_claims.sort(key=lambda c: c["expense_date"], reverse=True)`

**Why:** FR1 requires newest first. The CSV dates are YYYY-MM-DD strings, which sort correctly lexicographically. `reverse=True` gives us descending order.

### Step 8: Remove decided_by field and convert amount to int
- [x] For each claim in my_claims:
  - Remove the `decided_by` field: `claim.pop("decided_by", None)`
  - Convert amount to int: `claim["amount"] = int(claim["amount"])`

**Why:** The test expects amount as a number (not a string), and `decided_by` is internal workflow data not needed in the response (per requirements Q4).

### Step 9: Return as JSON
- [x] Return: `return json.dumps(my_claims, ensure_ascii=False)`

**Why:** MCP tools return strings. We use `json.dumps` to serialize the list to JSON, matching the `search_handbook` pattern. `ensure_ascii=False` preserves Unicode characters if vendor names have them.

### Step 10: Verify no print statements
- [x] Review the entire function to ensure no `print()` calls
- [x] Confirm only `logger.info()` is used for logging

**Why:** Guardrail G3. The MCP server uses stdout for protocol communication. Any print() would corrupt the JSON-RPC messages and break the connection.

---

## Verification Before Completion

After writing the code:
- [x] Run `uv run pytest tests/test_module3a.py` - all 7 tests must pass
- [x] Run `uv run tools_check.py --as E017` - should show only EXP-0033
- [x] Run `uv run tools_check.py --as E012` - should show EXP-0031, EXP-0027
- [x] Run `uv run check.py` - every line must pass
