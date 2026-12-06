# Execution Plan: Module 3a - Employee Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Action:** Add the `get_my_expense_claims` tool after the `search_handbook` tool (after line 44, the comment marking where to add it).

**Changes:**
1. Create a Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields (empty class body with `pass`)
2. Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
   - Takes only `ctx: Context` as parameter (no other inputs)
   - Has a comprehensive docstring describing what it returns and that it takes no input
   - Reads `asker_id` using `asker_id_from(ctx)`
   - Raises an error if asker_id is None
   - Reads and parses `data/expense_claims.csv`
   - Filters claims where `employee_id == asker_id`
   - Sorts by `expense_date` descending (newest first)
   - Returns all fields except `decided_by` as JSON

**Why this file:** This is the MCP server that exposes tools to the AI model. The module prompt specifies adding the tool here.

## Tests to Run

### 1. Unit Tests
**Command:** `uv run pytest tests/test_module3a.py`  
**Expected:** All 7 tests pass
- `test_the_tool_exists` - verifies the tool is registered
- `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
- `test_claims_come_newest_first` - E012's claims ordered correctly
- `test_each_claim_has_the_described_fields` - all required fields present
- `test_the_tool_takes_no_inputs` - input schema has no properties
- `test_a_call_with_no_asker_is_refused` - error when no asker_id
- `test_an_unknown_employee_gets_no_claims` - E999 returns []

### 2. Integration Tests
**Command:** `uv run tools_check.py --as E017`  
**Expected:** Shows 1 claim (EXP-0033 only)

**Command:** `uv run tools_check.py --as E012`  
**Expected:** Shows 2 claims (EXP-0031, EXP-0027) for E012 only

### 3. Code Quality
**Command:** `uv run check.py`  
**Expected:** Every line passes

## What We Will NOT Do

1. **Not changing mcp_runtime.py** - It already correctly passes asker_id in the meta; no changes needed.

2. **Not changing test_module3a.py** - The tests are locked and must not be modified.

3. **Not changing the data files** - expense_claims.csv and employees.csv are given data.

4. **Not adding a handler in handler.py yet** - Module 3b will build the agent that decides when to call this tool.

5. **Not testing through the chat UI** - The chat page can't use this tool until module 3b adds the agent routing.

6. **Not adding extra validations** - We won't validate that the employee exists in employees.csv or that claim data is well-formed; we trust the CSV data.

## Implementation Order

1. Add the empty Pydantic input model
2. Add the tool function with its decorator
3. Write the docstring for the AI model
4. Implement asker_id reading and validation
5. Implement CSV reading and filtering
6. Implement sorting by date descending
7. Format and return as JSON
8. Run all tests and verify
