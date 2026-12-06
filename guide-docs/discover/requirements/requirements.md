# Requirements: Module 3a - Employee Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims. This tool enforces data privacy by ensuring employees can only see their own claims, never anyone else's.

## Functional Requirements

### FR1: Return Employee's Own Claims Only
The tool returns all expense claims for the requesting employee, sorted by expense_date with newest first. Each claim includes: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (in rupees), status, and submitted_on (YYYY-MM-DD).

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012's claims are ordered EXP-0031, EXP-0027.

### FR2: Zero Tool Inputs
The tool accepts no arguments at all. A Pydantic BaseModel with no fields validates that the tool call has empty arguments.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

### FR3: Read Asker from System Meta
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary.

**Test:** `test_a_call_with_no_asker_is_refused` verifies that a call without asker_id in meta fails with an error containing "asker".

### FR4: Handle Unknown or No Claims
When the asker has no claims (unknown employee or no expenses yet), return an empty list `[]`.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies E999 gets `[]`.

### FR5: Tool Description for AI Model
The tool's docstring describes what it returns, each field's format (dates as YYYY-MM-DD, amounts in rupees), and explicitly states it takes no input.

**Test:** Manual verification in the code that the docstring is complete.

## Guardrails

### G1: Security - No Employee Selection by Model
**Violation:** The AI model can specify which employee's claims to return.  
**Prevention:** The tool has zero input parameters. The employee ID comes only from the request meta, set by the desk's authentication system, never from tool arguments the model writes.  
**Enforcement:** Pydantic input model with no fields raises validation error if arguments are passed. The `test_the_tool_takes_no_inputs` test verifies this.

### G2: Security - Refuse Calls Without Authentication
**Violation:** A tool call with no asker_id succeeds, potentially exposing data.  
**Prevention:** When `asker_id` is None, raise an error immediately with message "Missing asker_id in request meta".  
**Enforcement:** Explicit check at the start of the tool. The `test_a_call_with_no_asker_is_refused` test verifies this.

### G3: Operational - Log to stderr Only
**Violation:** Logging to stdout breaks the MCP protocol (server and client communicate over stdout).  
**Prevention:** Use only `logger.info()` which writes to stderr, never `print()`.  
**Enforcement:** Code review and manual testing that the tool responds correctly.

## Testing Summary
- Unit tests: `uv run pytest tests/test_module3a.py` - all 7 tests must pass
- Integration tests: `uv run tools_check.py --as E017` and `--as E012` verify correct filtering
- Linting: `uv run check.py` verifies code quality
