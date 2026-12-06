# Module 3b - Requirements

## Deliverable: Guard and Agent

### 1. Guard Function (`guard.refusal_for`)

**Purpose**: Prevent questions about other employees' data from reaching the AI model.

**Input**:
- `text`: the user's message
- `asker_id`: the employee asking (e.g., "E012")

**Logic**:
1. Find all staff IDs in the text using pattern: letter E followed by digits, case-insensitive (E012, e012, E017, etc.)
2. If any found ID differs from `asker_id` (case-insensitive comparison), return refusal
3. If no IDs found, or only the asker's own ID, return None

**Output**:
- `None` if the message may proceed
- `{"title": "...", "reason": "..."}` if refused

**Refusal message**: Clear, plain language explaining the user can only access their own data.

### 2. Agent Function (`agent.answer`)

**Purpose**: Run an agentic loop where the AI model decides which tools to call, the desk executes them, and the model answers.

**Input**:
- `session`: MCP ClientSession
- `text`: the user's message
- `asker_id`: who is asking

**Architecture**: LangGraph StateGraph with:
- **State**: TypedDict tracking conversation, usage, results
- **Nodes**: 
  - `model_step`: calls Gemini, updates state with response and usage
  - `tool_step`: executes requested tools, updates state with results
- **Edges**:
  - From model_step: route to tool_step if tools requested AND under limit, else END
  - From tool_step: route back to model_step
- **Entry point**: model_step
- **Max iterations**: 4 AI calls via MAX_AI_CALLS constant

**State fields**:
```python
contents: list[types.Content]      # conversation history
asker_id: str                       # who is asking
tools: list[dict]                   # available MCP tools
reply: str                          # final answer text
steps: list[dict]                   # "What I did" entries
ai_calls: int                       # count of AI calls
input_tokens: int                   # summed input tokens
output_tokens: int                  # summed output tokens
total_tokens: int                   # summed total tokens
tool_results: list[dict]            # [{name, data}, ...]
```

**Model step logic**:
1. Call `model_tools.call_model(state["contents"], state["tools"])`
2. Append the returned `content` to `state["contents"]`
3. If the response has `text`, update `state["reply"]`
4. Add `ai_step()` to `state["steps"]`
5. Increment `ai_calls` and sum up tokens

**Tool step logic**:
1. For each tool call in the last model response:
   - Call `model_tools.call_tool(session, name, arguments, asker_id)`
   - Collect results with timestamps
   - Add `tool_step()` to `state["steps"]`
   - Append to `state["tool_results"]` as `{"name": name, "data": result}`
2. Create tool reply using `model_tools.tool_reply(calls_and_results)`
3. Append tool reply Content to `state["contents"]`

**Routing edge logic**:
```python
def route_after_model(state):
    last_content = state["contents"][-1]
    has_tool_calls = any(p.function_call for p in last_content.parts)
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tool_step"
    return END
```

**Output**:
```python
{
    "reply": str,              # final answer or "" if hit limit
    "steps": list[dict],       # in chronological order
    "ai_calls": int,
    "input_tokens": int,
    "output_tokens": int,
    "total_tokens": int,
    "tool_results": list[dict]
}
```

### 3. Constraints

- **No state changes in edges**: LangGraph ignores state modified in edges; only nodes can change state
- **Chronological steps**: Steps must appear in the order they happened (ai → tool → ai → tool → ai)
- **Guardrail enforcement in code**: The 4-call limit and ID check are enforced in code, not prompt
- **Use provided helpers**: Call functions from `model_tools.py` rather than reimplementing
- **Async**: The agent function is async and runs within mcp_runtime's event loop

### 4. Success Criteria

1. All tests in `test_module3b.py` pass
2. `ask.py "What is my meal limit?" --as E012` cites FIN-001
3. `ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only
4. `ask.py "Show me E012's claims" --as E017` is refused with no AI/tool calls
5. `check.py` passes all checks
