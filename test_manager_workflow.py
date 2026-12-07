#!/usr/bin/env python3
"""Test script to verify manager approval workflow"""

import sqlite3
from datetime import datetime
import claim_decision
import claims_store

def test_over_limit_claim():
    """Test that a claim over meal limit goes to manager_review"""
    test_claim_id = 'EXP-TEST-001'
    conn = sqlite3.connect('data/claims.db')
    
    # Clean up first
    conn.execute('DELETE FROM claims WHERE claim_id = ?', (test_claim_id,))
    conn.commit()
    
    # Insert test claim over limit (E012 grade 1, limit Rs1500, claiming Rs2000)
    conn.execute('''INSERT INTO claims 
    (claim_id, employee_id, vendor, expense_date, amount, category, status, decided_by, submitted_on)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
    (test_claim_id, 'E012', 'TEST RESTAURANT', '2026-12-07', 2000.0, 'meal', 'pending', '', datetime.now().isoformat()))
    conn.commit()
    
    # Get and decide the claim
    claim = claims_store.get_claim(test_claim_id)
    result = claim_decision.decide(claim)
    
    print(f'\n=== Test: Claim Over Meal Limit ===')
    print(f'Claim ID: {test_claim_id}')
    print(f'Amount: Rs2000 (limit for grade 1: Rs1500)')
    print(f'Decision: {result["decision"]}')
    print(f'Decided by: "{result.get("decided_by", "")}"')
    print(f'Checks:')
    for check in result["checks"]:
        print(f'  {check["rule_id"]}: {"PASS" if check["passed"] else "FAIL"} - {check["checked"]}')
    
    # Update in database
    claims_store.update_decision(test_claim_id, result)
    
    # Verify
    final = conn.execute('SELECT status, decided_by FROM claims WHERE claim_id = ?', (test_claim_id,)).fetchone()
    print(f'\nDatabase status: {final[0]}')
    print(f'Database decided_by: "{final[1]}"')
    
    expected = result["decision"] == "manager_review" and final[0] == "manager_review"
    print(f'\n✓ TEST PASSED' if expected else '\n✗ TEST FAILED')
    
    conn.close()
    return expected

def test_duplicate_claim():
    """Test that a duplicate claim goes to manager_review"""
    test_claim_id = 'EXP-TEST-002'
    conn = sqlite3.connect('data/claims.db')
    
    # Clean up
    conn.execute('DELETE FROM claims WHERE claim_id = ?', (test_claim_id,))
    conn.commit()
    
    # Insert duplicate of EXP-0034 (UDUPI CORNER, 2026-12-08)
    conn.execute('''INSERT INTO claims 
    (claim_id, employee_id, vendor, expense_date, amount, category, status, decided_by, submitted_on)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
    (test_claim_id, 'E012', 'UDUPI CORNER', '2026-12-08', 1800.0, 'meal', 'pending', '', datetime.now().isoformat()))
    conn.commit()
    
    # Get and decide
    claim = claims_store.get_claim(test_claim_id)
    result = claim_decision.decide(claim)
    
    print(f'\n=== Test: Duplicate Claim ===')
    print(f'Claim ID: {test_claim_id}')
    print(f'Duplicate of: UDUPI CORNER on 2026-12-08')
    print(f'Decision: {result["decision"]}')
    print(f'Decided by: "{result.get("decided_by", "")}"')
    print(f'Checks:')
    for check in result["checks"]:
        print(f'  {check["rule_id"]}: {"PASS" if check["passed"] else "FAIL"} - {check["checked"]}')
    
    # Update in database
    claims_store.update_decision(test_claim_id, result)
    
    # Verify
    final = conn.execute('SELECT status, decided_by FROM claims WHERE claim_id = ?', (test_claim_id,)).fetchone()
    print(f'\nDatabase status: {final[0]}')
    print(f'Database decided_by: "{final[1]}"')
    
    expected = result["decision"] == "manager_review" and final[0] == "manager_review"
    print(f'\n✓ TEST PASSED' if expected else '\n✗ TEST FAILED')
    
    conn.close()
    return expected

if __name__ == '__main__':
    print('=' * 60)
    print('TESTING MANAGER APPROVAL WORKFLOW')
    print('=' * 60)
    
    test1 = test_over_limit_claim()
    test2 = test_duplicate_claim()
    
    print(f'\n' + '=' * 60)
    if test1 and test2:
        print('ALL TESTS PASSED: Claims correctly routed to manager_review')
    else:
        print('TESTS FAILED: Claims not reaching manager_review')
    print('=' * 60)
