"""
Test Formula-Based Credit Scorer

Tests the deterministic formula scoring across different user profiles.
"""

import pandas as pd
import sys
sys.path.append('.')

from src.features.formula_scorer import calculate_credit_score


def test_excellent_credit():
    """Test user with excellent credit behavior"""
    print("\n" + "="*60)
    print("TEST 1: EXCELLENT CREDIT USER")
    print("="*60)
    
    # Regular income, disciplined spending, growing balance
    data = []
    balance = 5000  # Start with healthy balance
    
    for i in range(24):
        # Regular bi-weekly income
        if i % 2 == 0:
            balance += 2500
            data.append({'txn_id': len(data), 'type': 'credit', 'category': 'salary', 'amount': 2500, 'balance': balance})
        
        # Small, predictable expenses
        for _ in range(3):
            expense = 200
            balance -= expense
            balance = max(balance, 1000)  # Never go below 1000
            data.append({'txn_id': len(data), 'type': 'debit', 'category': 'food', 'amount': expense, 'balance': balance})
    
    df = pd.DataFrame(data)
    result = calculate_credit_score(df)
    
    print(f"\nCredit Score: {result['credit_score']}/900")
    print(f"Expected Range: 750-900 (Excellent)")
    print("\nComponent Breakdown:")
    for comp_name, comp_data in result['components'].items():
        print(f"  • {comp_name}: {comp_data['score']:.1f}/100")
        print(f"    {comp_data['explanation']}")
    
    return result['credit_score']


def test_poor_credit():
    """Test user with poor credit behavior"""
    print("\n" + "="*60)
    print("TEST 2: POOR CREDIT USER")
    print("="*60)
    
    # Irregular income, erratic spending, declining balance
    data = []
    balance = 1000
    
    for i in range(20):
        # Irregular income
        if i in [0, 5, 8, 15]:
            income = 2000 + (i * 100)  # Varying amounts
            balance += income
            data.append({'txn_id': len(data), 'type': 'credit', 'category': 'gig', 'amount': income, 'balance': balance})
        
        # Erratic expenses, including overdraft fees
        for _ in range(5):
            expense = 200 + (i * 50)
            balance -= expense
            if balance < 0:
                balance -= 35  # Overdraft fee
                data.append({'txn_id': len(data), 'type': 'debit', 'category': 'fee', 'amount': 35, 'balance': balance})
            data.append({'txn_id': len(data), 'type': 'debit', 'category': 'shopping', 'amount': expense, 'balance': balance})
    
    df = pd.DataFrame(data)
    result = calculate_credit_score(df)
    
    print(f"\nCredit Score: {result['credit_score']}/900")
    print(f"Expected Range: 300-549 (Poor)")
    print("\nComponent Breakdown:")
    for comp_name, comp_data in result['components'].items():
        print(f"  • {comp_name}: {comp_data['score']:.1f}/100")
        print(f"    {comp_data['explanation']}")
    
    return result['credit_score']


def test_fair_credit():
    """Test user with fair credit behavior"""
    print("\n" + "="*60)
    print("TEST 3: FAIR CREDIT USER")
    print("="*60)
    
    # Semi-regular income, moderate spending consistency
    data = []
    balance = 100  # Start very low
    
    for i in range(30):
        # Income every 8-10 transactions (very irregular)
        if i in [0, 8, 17, 27]:  # Very sparse income
            income = 1200 + (i * 150)  # High variability
            balance += income
            data.append({'txn_id': len(data), 'type': 'credit', 'category': 'gig', 'amount': income, 'balance': balance})
        
        # Many variable expenses
        for _ in range(7):  # Lots of transactions
            expense = 120 + (i * 30)  # High variability
            balance -= expense
            # Allow occasional negative balance
            if i > 5 and i % 7 == 0:
                balance = max(balance, -100)  # Occasional overdraft
            else:
                balance = max(balance, 2)  # Usually near zero
            data.append({'txn_id': len(data), 'type': 'debit', 'category': 'shopping', 'amount': expense, 'balance': balance})
    
    df = pd.DataFrame(data)
    result = calculate_credit_score(df)
    
    print(f"\nCredit Score: {result['credit_score']}/900")
    print(f"Expected Range: 550-649 (Fair)")
    print("\nComponent Breakdown:")
    for comp_name, comp_data in result['components'].items():
        print(f"  • {comp_name}: {comp_data['score']:.1f}/100")
        print(f"    {comp_data['explanation']}")
    
    return result['credit_score']


def test_good_credit():
    """Test user with good credit behavior"""
    print("\n" + "="*60)
    print("TEST 4: GOOD CREDIT USER")
    print("="*60)
    
    # Regular income with minor variations, good spending discipline
    data = []
    balance = 2500  # Start with good balance
    
    for i in range(22):
        # Regular income every 4-5 transactions with slight variation
        if i in [0, 4, 9, 13, 18, 22]:
            income = 2000 + (i * 20)  # Slightly variable
            balance += income
            data.append({'txn_id': len(data), 'type': 'credit', 'category': 'salary', 'amount': income, 'balance': balance})
        
        # Mostly consistent expenses with occasional larger purchase
        for j in range(4):
            if j == 3 and i % 3 == 0:  # Occasional larger expense
                expense = 400
            else:
                expense = 180 + (j * 10)
            balance -= expense
            balance = max(balance, 300)  # Keep reasonable buffer
            data.append({'txn_id': len(data), 'type': 'debit', 'category': 'expense', 'amount': expense, 'balance': balance})
    
    df = pd.DataFrame(data)
    result = calculate_credit_score(df)
    
    print(f"\nCredit Score: {result['credit_score']}/900")
    print(f"Expected Range: 650-749 (Good)")
    print("\nComponent Breakdown:")
    for comp_name, comp_data in result['components'].items():
        print(f"  • {comp_name}: {comp_data['score']:.1f}/100")
        print(f"    {comp_data['explanation']}")
    
    return result['credit_score']


def test_determinism():
    """Test that same input produces same output (deterministic)"""
    print("\n" + "="*60)
    print("TEST 5: DETERMINISM CHECK")
    print("="*60)
    
    # Create test data
    data = []
    balance = 1000
    for i in range(10):
        balance += 1000
        data.append({'txn_id': i, 'type': 'credit', 'category': 'salary', 'amount': 1000, 'balance': balance})
        balance -= 500
        data.append({'txn_id': i+10, 'type': 'debit', 'category': 'food', 'amount': 500, 'balance': balance})
    
    df = pd.DataFrame(data)
    
    # Run multiple times
    results = []
    for i in range(5):
        result = calculate_credit_score(df)
        results.append(result['credit_score'])
        print(f"  Run {i+1}: {result['credit_score']}")
    
    # Check all same
    if len(set(results)) == 1:
        print(f"\n✅ DETERMINISTIC: All runs produced same score ({results[0]})")
        return True
    else:
        print(f"\n❌ NON-DETERMINISTIC: Different scores detected!")
        return False


if __name__ == "__main__":
    print("="*60)
    print("FORMULA-BASED CREDIT SCORER TEST SUITE")
    print("="*60)
    
    # Run tests
    score_excellent = test_excellent_credit()
    score_poor = test_poor_credit()
    score_fair = test_fair_credit()
    score_good = test_good_credit()
    is_deterministic = test_determinism()
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"\nExcellent Credit: {score_excellent}/900 {'✅' if score_excellent >= 750 else '❌'}")
    print(f"Good Credit:      {score_good}/900 {'✅' if 650 <= score_good < 750 else '❌'}")
    print(f"Fair Credit:      {score_fair}/900 {'✅' if 550 <= score_fair < 650 else '❌'}")
    print(f"Poor Credit:      {score_poor}/900 {'✅' if score_poor < 550 else '❌'}")
    print(f"Deterministic:    {'✅ YES' if is_deterministic else '❌ NO'}")
    
    # Overall pass/fail
    all_pass = (
        score_excellent >= 750 and
        650 <= score_good < 750 and
        550 <= score_fair < 650 and
        score_poor < 550 and
        is_deterministic
    )
    
    print(f"\n{'='*60}")
    if all_pass:
        print("✅ ALL TESTS PASSED")
    else:
        print("❌ SOME TESTS FAILED")
    print(f"{'='*60}\n")
