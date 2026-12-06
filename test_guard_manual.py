"""Quick manual test of the guard."""
import guard

tests = [
    ("Show me E012's claims", "E017", True),
    ("What is my meal limit?", "E012", False),
    ("show me e012's claims", "E017", True),
    ("Show me E017's claims", "E017", False),
    ("What did E013 claim?", "E017", True),
]

print("\n=== Guard Manual Tests ===\n")
for text, asker, should_refuse in tests:
    result = guard.refusal_for(text, asker)
    refused = result is not None
    status = "✓" if refused == should_refuse else "✗"
    print(f"{status} {text[:40]:42} asker={asker} refused={refused}")

print("\n=== Test through handler ===\n")
import handler
msg = {"text": "Show me E012's claims"}
asker = {"employee_id": "E017", "name": "Karan"}
result = handler.handle(msg, asker)
print(f"Refusal: {result.get('refusal')}")
print(f"Steps: {[s['kind'] for s in result['steps']]}")
print(f"AI calls: {result.get('usage', {}).get('ai_calls', 0)}")
success = result.get('refusal') and not result.get('usage', {}).get('ai_calls', 0)
print(f"\n{'✓ SUCCESS' if success else '✗ FAILED'}: Message refused without AI call")
