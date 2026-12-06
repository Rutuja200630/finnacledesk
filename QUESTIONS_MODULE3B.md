# Module 3b - Questions and Assumptions

## Questions for Facilitator

1. **Staff ID Pattern**: The requirement says IDs look like "E012 or e012". Should I match exactly this pattern (letter E followed by digits), or should I be more flexible and catch any pattern like "A123" or similar?
A staff ID is the letter E, in capitals or not, followed by three or four digits, as a whole word. "E012" and "e012" are both caught, and harmless text is not refused.

2. **Multiple IDs in one message**: If someone says "Compare E012 and E015", should I refuse (since it names another ID), or only refuse if they're asking *about* another employee's data?refuse

3. **Partial matches**: Should I refuse "E01" or "E0123" (wrong number of digits), or only the exact format? Exact format

4. **Model step reply**: When the model returns text, should I append it to the conversation contents or is it already in the state from the model step?model step

5. **Tool results for handler**: The handler expects `tool_results` with name and data. Should I collect these separately from the tool calls, or extract them from the conversation history? collect from tools

## Assumptions

Since you asked me to proceed with assumptions, here's what I'll assume:

1. **Staff ID pattern**: I'll match the pattern `E` followed by digits (case-insensitive), like E012, E017, e012, etc. This matches the examples in the tests.

2. **Refusal logic**: I'll refuse any message that contains a staff ID different from the asker's own ID, regardless of context. The guard doesn't understand intent; it's a simple pattern match.

3. **LangGraph state**: I'll define a TypedDict state with:
   - `contents`: the conversation (list of Content objects)
   - `asker_id`: who is asking
   - `tools`: available tools
   - `reply`: final text answer
   - `steps`: list of step dicts
   - `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: usage counters
   - `tool_results`: list of {name, data} dicts

4. **Edge routing**: The edge after model step will check:
   - If `tool_calls` exist in the last model response AND `ai_calls < MAX_AI_CALLS`, route to tool step
   - Otherwise, route to END

5. **State updates**: 
   - Model step: appends model's Content to contents, updates reply if text exists, adds ai_step, increments counters
   - Tool step: calls each tool, appends tool_reply Content to contents, adds tool_step for each tool, collects tool_results

6. **Answer extraction**: The final reply comes from the last model response that had text (stored in state["reply"]).

7. **Tool results structure**: Each tool result is `{"name": tool_name, "data": parsed_result}` as expected by handler's _add_citations.

Would you like me to proceed with these assumptions, or should we clarify any of these points first?
