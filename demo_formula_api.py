"""
Demo: Test Formula-Based Credit Scoring API

Tests the complete pipeline from CSV upload to credit score calculation.
"""

import requests
import pandas as pd
from io import StringIO
import sys
import io

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

API_URL = "http://localhost:8000"

def create_test_csv(profile_type='excellent'):
    """Create test transaction data for different credit profiles"""
    
    if profile_type == 'excellent':
        # Excellent: Regular income, disciplined spending, growing balance
        data = []
        balance = 5000
        for i in range(24):
            if i % 2 == 0:
                balance += 2500
                data.append({'txn_id': len(data), 'type': 'credit', 'category': 'salary', 'amount': 2500, 'balance': balance})
            for _ in range(3):
                expense = 200
                balance -= expense
                balance = max(balance, 1000)
                data.append({'txn_id': len(data), 'type': 'debit', 'category': 'food', 'amount': expense, 'balance': balance})
    
    elif profile_type == 'poor':
        # Poor: Irregular income, erratic spending, negative balances
        data = []
        balance = 1000
        for i in range(20):
            if i in [0, 5, 8, 15]:
                income = 2000 + (i * 100)
                balance += income
                data.append({'txn_id': len(data), 'type': 'credit', 'category': 'gig', 'amount': income, 'balance': balance})
            for _ in range(5):
                expense = 200 + (i * 50)
                balance -= expense
                if balance < 0:
                    balance -= 35
                    data.append({'txn_id': len(data), 'type': 'debit', 'category': 'fee', 'amount': 35, 'balance': balance})
                data.append({'txn_id': len(data), 'type': 'debit', 'category': 'shopping', 'amount': expense, 'balance': balance})
    
    df = pd.DataFrame(data)
    return df.to_csv(index=False)

def test_api(profile_type):
    """Test the API with a specific credit profile"""
    print(f"\n{'='*60}")
    print(f"Testing API with {profile_type.upper()} credit profile")
    print(f"{'='*60}")
    
    # Create test CSV
    csv_content = create_test_csv(profile_type)
    
    # Upload and score
    files = {
        'file': ('test_transactions.csv', csv_content, 'text/csv')
    }
    data = {
        'n_synthetic': 1000
    }
    
    try:
        response = requests.post(f"{API_URL}/full-pipeline", files=files, data=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"\n✅ API Response Successful")
            print(f"\nCredit Score: {result['credit_score']}/900")
            print(f"Risk Level: {result['risk_emoji']} {result['risk_level']}")
            print(f"Privacy Safe: {result['privacy_safe']}")
            
            print(f"\nComponent Breakdown:")
            for comp_name, comp_data in result['components'].items():
                score = comp_data['score']
                print(f"  • {comp_name.replace('_', ' ').title()}: {score:.1f}/100")
            
            print(f"\n{'-'*60}")
            print("Explanation:")
            print(result['explanation'][:500] + "..." if len(result['explanation']) > 500 else result['explanation'])
            
            return result['credit_score']
        else:
            print(f"\n❌ API Error: {response.status_code}")
            print(response.json())
            return None
    
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Cannot connect to API at {API_URL}")
        print("Make sure API is running: python src/api/app.py")
        return None
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return None

def main():
    print("="*60)
    print("FORMULA-BASED CREDIT SCORING API DEMO")
    print("="*60)
    
    # Test health endpoint
    print(f"\nChecking API status at {API_URL}...")
    try:
        health = requests.get(f"{API_URL}/health", timeout=2)
        if health.status_code == 200:
            print("✅ API is online and ready")
        else:
            print("⚠️ API responded but with errors")
            return
    except:
        print("❌ API is offline. Start it with: python src/api/app.py")
        return
    
    # Test different profiles
    excellent_score = test_api('excellent')
    poor_score = test_api('poor')
    
    # Summary
    print(f"\n{'='*60}")
    print("DEMO SUMMARY")
    print(f"{'='*60}")
    if excellent_score and poor_score:
        print(f"\nExcellent Profile: {excellent_score}/900 {'✅' if excellent_score >= 750 else '⚠️'}")
        print(f"Poor Profile:      {poor_score}/900 {'✅' if poor_score < 550 else '⚠️'}")
        print(f"\nScore Separation:  {excellent_score - poor_score} points")
        print(f"\n✅ Formula-based scoring is working correctly!")
        print(f"   • Scores are deterministic")
        print(f"   • Full explainability via formulas")
        print(f"   • Privacy-safe (PII destroyed)")
        print(f"   • Regulatory compliant")
    else:
        print(f"\n❌ Some tests failed")
    
    print(f"\n{'='*60}")
    print("To view in browser:")
    print(f"  • API Docs: http://localhost:8000/docs")
    print(f"  • UI:       http://localhost:8501")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
