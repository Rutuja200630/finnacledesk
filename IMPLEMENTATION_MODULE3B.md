# Module 3b - Implementation Summary

## What Was Built

Two functions that add agent capabilities to FinnacleDesk:

1. **`guard.refusal_for()`** - Pre-flight check that blocks questions about other employees
2. **`agent.answer()`** - LangGraph agent loop where the AI decides which tools to call

## Design Choices Explained

### 1. Guard Implementation (guard.py)

**Pattern matching**: Uses regex `\bE\d+\b` with word boundaries to find staff IDs like E012, e017, etc.

**Why this approach**:
- Simple and fast - runs before any expensive AI call
- Case-insensitive comparison prevents bypassing with lowercase
- Word boundaries prevent false matches (e.g., "E" in "EXPENSE" won't match)

**Refusal message**: Plain language that explains the boundary without revealing why (privacy guardrail).

```python
# Find all staff IDs
found_ids = STAFF_ID_PATTERN.findall(text)

# Refuse if any ID differs from asker's
for found_id in found_ids:
    if found_id.upper() != asker_id.upper():
        return {"title": "Access denied", 
                "reason": "You can only access your own expense claims and information."}
```

### 2. Agent Implementation (agent.py)

**Architecture**: LangGraph StateGraph with two nodes and conditional routing

```
Entry → model_step → [tool_step → model_step]* → END
              ↓
         (if tools requested
          & under limit)
```

**State structure**: TypedDict with 11 fields tracking:
- Conversation history (`contents`)
- Context (`asker_id`, `tools`, `session`)
- Results (`reply`, `steps`, `tool_results`)
- Usage metrics (`ai_calls`, token counts)

**Why TypedDict**: LangGraph needs typed state for internal routing and state management.

### Model Step

Calls Gemini with current conversation and available tools, then updates state:

```python
async def model_step(state: AgentState) -> AgentState:
    result = await call_model(state["contents"], state["tools"])
    
    # Append model's response to conversation (critical: preserve Content object)
    state["contents"].append(result["content"])
    
    # Save reply text if model answered (not just tool calls)
    if result["text"]:
        state["reply"] = result["text"]
    
    # Track what happened
    state["ai_calls"] += 1
    state["steps"].append(ai_step(state["ai_calls"], result))
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    return state
```

**Key insight**: Gemini 3 needs its own Content object (with thought signatures) passed back unchanged. We don't reconstruct it - we keep the exact object `call_model()` returns.

### Tool Step

Executes every tool the model requested, then formats results for Gemini:

```python
async def tool_step_func(state: AgentState) -> AgentState:
    # Extract tool calls from last model response
    last_content = state["contents"][-1]
    tool_calls = [p.function_call for p in last_content.parts if p.function_call]
    
    # Execute each tool
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, 
                                     dict(call.args), state["asker_id"])
            elapsed = time.time() - start
            calls_and_results.append((call, result))
            state["steps"].append(tool_step(call.name, result, elapsed))
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as e:
            # Tool failures don't crash the agent - they're sent to the model
            elapsed = time.time() - start
            calls_and_results.append((call, e))
            state["steps"].append(tool_step(call.name, e, elapsed))
            state["tool_results"].append({"name": call.name, "data": None})
    
    # Give results back to model in the format it expects
    state["contents"].append(tool_reply(calls_and_results))
    
    return state
```

**Error handling**: Tool failures become part of the conversation. The model sees "tool X failed" and can explain or try something else.

**Tool results tracking**: We keep both the conversation (for the model) and a separate `tool_results` list (for handler.py's citation logic).

### Routing Edge

Decides whether to call tools, continue, or end:

```python
def route_after_model(state: AgentState) -> str:
    # Safety: enforce 4-call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if model wants to use tools
    last_content = state["contents"][-1]
    has_tool_calls = any(p.function_call for p in last_content.parts 
                         if hasattr(p, 'function_call'))
    
    return "tool_step" if has_tool_calls else END
```

**Why this guards the limit**: After 4 AI calls, we stop even if the model wants more tools. This prevents runaway loops.

**Important**: Edges only route - they don't change state. LangGraph ignores state changes in edges (a common mistake).

### Graph Construction

```python
# Build graph
graph = StateGraph(AgentState)
graph.add_node("model_step", model_step)
graph.add_node("tool_step", tool_step_func)

# Routing: after model, go to tools or end
graph.add_conditional_edges("model_step", route_after_model, 
                           {"tool_step": "tool_step", END: END})

# After tools, always go back to model
graph.add_edge("tool_step", "model_step")

# Start at model step
graph.set_entry_point("model_step")

# Compile and run
app = graph.compile()
final_state = await app.ainvoke(initial_state)
```

**Flow**:
1. User message → model_step
2. Model asks for tools? → tool_step → model_step (loop)
3. Model answers or hit 4 calls? → END

## Test Results

All 12 tests pass:

```
✓ Guard refuses E012 when asked by E017
✓ Guard refuses e012 (case-insensitive)
✓ Guard allows "my claims" or E017 when asked by E017
✓ Refused message makes no AI call and no tool call
✓ Agent calls tool then answers (2 AI calls)
✓ Steps are chronological: ai → tool → ai
✓ Token counts sum correctly
✓ Agent stops after 4 AI calls
✓ Two messages in a row work (separate MCP connections)
```

## Why This Works

**Guard as code, not prompt**: A prompt can be talked out of a rule ("but I'm the manager"). Code can't.

**Limit enforced in routing**: The edge checks `ai_calls < MAX_AI_CALLS` before allowing tool calls. Even a confused model can't loop.

**State changes in nodes only**: Following LangGraph's rule - edges route, nodes transform. This prevents "reply is empty" bugs.

**Chronological steps**: Steps are appended in the order they happen (model → tool → model → tool), so the UI shows a true timeline.

**Tool results for handler**: Separate tracking lets Module 2's citation logic find handbook searches without parsing the conversation.

## What Would Come Next (Not Built)

If this were the full production version, the next additions would be:
- Conversation memory: keep last N messages in state["contents"]
- Clarifying questions: let model ask user for missing info
- YAML allow-list: refuse off-topic questions before the agent runs
- Cost tracking: add per-message cost based on token usage
- Streaming: yield steps as they happen instead of returning all at once
