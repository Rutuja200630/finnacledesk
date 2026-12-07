#!/usr/bin/env python3
"""File a test claim over meal limit to demonstrate manager approval"""

import sqlite3
from datetime import datetime
import claim_decision
import claims_store

# File a claim over the meal limit for grade 1 (limit Rs1500)
test_claim_id = 'EXP-TEST-OVERLIMIT'
employee_id = 'E012'  # Rohan, grade 1
amount = 2000.0  # Over the Rs1500 limit

print(f'Filing test claim {test_claim_id} for {employee_id}')
print(f'Amount: Rs{amount} (grade 1 limit: Rs1500)')

# Prepare waiting claim
waiting_claim = {
    'vendor': 'TEST EXPENSIVE RESTAURANT',
    'expense_date': '2026-12-07',
    'amount': amount,
    'category': 'meal',
    'printed_text': '',
    'instructions_found': ''
}

# Save as waiting
claims_store.save_waiting_claim(employee_id, waiting_claim)

# Get it back
waiting = claims_store.get_waiting_claim(employee_id)
if not waiting:
    print('ERROR: Could not save waiting claim')
    exit(1)

print(f'Waiting claim saved: {waiting["vendor"]}, Rs{waiting["amount"]}')

# Now file it (this calls decide())
result = claim_decision.decide({
    'employee_id': employee_id,
    'grade': '1',
    'vendor': waiting['vendor'],
    'expense_date': waiting['expense_date'],
    'amount': waiting['amount']
}, 
{'meal_limit': {'1': 1500.0, '2': 2000.0, '3': 2500.0}, 'max_age_days': 30},
claims_store.get_claims_for(employee_id),
datetime.now().date())

print(f'\nDecision result:')
print(f'  Decision: {result["decision"]}')
print(f'  Decided by: "{result.get("decided_by", "")}"')
print(f'  Checks:')
for check in result["checks"]:
    status = "PASS" if check["passed"] else "FAIL"
    print(f'    {check["rule_id"]}: {status} - {check["checked"]}')

# Save the decided claim
claim_id = claims_store.save_decided_claim(waiting, result)
print(f'\nClaim saved as {claim_id}')

# Verify in database
conn = sqlite3.connect(claims_store.db_path())
row = conn.execute('SELECT status, decided_by FROM claims WHERE claim_id = ?', (claim_id,)).fetchone()
print(f'Database status: {row[0]}, decided_by: "{row[1]}"')
conn.close()

if row[0] == 'manager_review':
    print(f'\n✓ SUCCESS: Claim {claim_id} is waiting for manager approval')
else:
    print(f'\n✗ FAILED: Claim has status "{row[0]}" instead of "manager_review"')
