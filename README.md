# Privacy-First Credit Scoring MVP

## 🎯 Core Philosophy

**"Kill semantics. Keep behavior. Ship code."**

This system calculates credit scores from transaction data WITHOUT storing or analyzing:
- ❌ Transaction descriptions (e.g., "Starbucks", "Rent to John")
- ❌ User IDs or personal identifiers
- ❌ Transaction IDs (no tracking)
- ❌ Merchant categories (e.g., "dining", "entertainment")

**What we DO analyze:**
- ✅ Behavioral patterns (income stability, spending volatility)
- ✅ Cashflow health (credits vs debits)
- ✅ Financial discipline (balance trends, savings)
- ✅ Transaction consistency (timing patterns)

## 🔐 Privacy Guarantees

### What Gets Destroyed
When you upload transaction data with columns like:
```
txn_id, user_id, description, type, category, amount, balance
```

Our sanitization pipeline **permanently removes**:
- `txn_id` → DESTROYED
- `user_id` → DESTROYED  
- `description` → DESTROYED
- `category` → DESTROYED

### What Remains
Only behavioral signals:
- `type` (credit/debit)
- `amount` (converted to behavioral buckets)
- `balance` (converted to behavioral buckets)

### Why This Works

**Traditional credit scoring:**
- "You spent $50 at Starbucks 20 times" → Infers lifestyle
- "You paid rent to John Doe" → Identifies landlord
- User_ID links all transactions → Full identity graph

**Our approach:**
- "Regular small debits with consistent timing" → Behavioral pattern
- "Large monthly debit with low volatility" → Rent-like behavior (but we don't KNOW it's rent)
- No IDs → No identity graph possible

### No Reverse Mapping

Once data is sanitized, you CANNOT:
- Identify which merchant was visited
- Link transactions back to individuals
- Infer what was purchased
- Reconstruct spending narratives

**This is irreversible by design.**

## 🚀 Quick Start (< 5 Minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Train the Model (First Time Only)
```bash
python src/model/train.py
```

This generates:
- `credit_model.pkl` (RandomForest model)
- `behavioral_features.csv` (training features)

### 3. Start API Server
```bash
python src/api/app.py
```

Server starts at: `http://localhost:8000`
API docs at: `http://localhost:8000/docs`

### 4. Test with Sample Data
```bash
# Option A: Use curl
curl -X POST "http://localhost:8000/full-pipeline" \
  -F "file=@data/raw/transactions.csv" \
  -F "n_synthetic=1000"

# Option B: Use Python
python -c "
import requests
with open('data/raw/transactions.csv', 'rb') as f:
    response = requests.post('http://localhost:8000/full-pipeline', files={'file': f})
    print(response.json())
"
```

## 📊 API Endpoints

### POST /upload
Upload transaction CSV file.
```bash
curl -X POST "http://localhost:8000/upload" -F "file=@transactions.csv"
```

### POST /generate-synthetic
Generate privacy-safe synthetic data.
```bash
curl -X POST "http://localhost:8000/generate-synthetic?n_synthetic=1000"
```

### POST /credit-score
Calculate credit score with explanation.
```bash
curl -X POST "http://localhost:8000/credit-score"
```

### POST /full-pipeline
Complete pipeline in one call.
```bash
curl -X POST "http://localhost:8000/full-pipeline" -F "file=@transactions.csv"
```

## 📁 Project Structure

```
credit_score_mvp/
├── data/
│   ├── raw/                    # Original transactions (WITH identifiers)
│   │   └── transactions.csv    # Sample: txn_id, user_id, description, etc.
│   └── synthetic/              # Generated synthetic data (NO identifiers)
│       └── synthetic_transactions.csv
│
├── src/
│   ├── privacy/
│   │   └── sanitize_and_synthesize.py  # Destroys identifiers, generates synthetic
│   │
│   ├── features/
│   │   └── behavioral_features.py      # Extracts 10 behavioral features
│   │
│   ├── model/
│   │   ├── train.py                    # Trains RandomForest credit model
│   │   ├── score.py                    # Predicts credit scores (300-900)
│   │   └── explain.py                  # Human-readable explanations
│   │
│   └── api/
│       └── app.py                      # FastAPI server
│
├── requirements.txt
├── README.md
└── credit_model.pkl                    # Trained model (generated)
```

## 🧠 How It Works

### Step 1: Privacy Sanitization
```python
# Input: transactions WITH identifiers
df = pd.read_csv('transactions.csv')
# Columns: txn_id, user_id, description, type, category, amount, balance

# Sanitize: DESTROY identifiers
sanitizer = PrivacySanitizer()
sanitized = sanitizer.sanitize(df)
# Columns: type, amount, balance (ONLY)
# ❌ txn_id, user_id, description, category → PERMANENTLY REMOVED
```

### Step 2: Synthetic Data Generation
```python
# Generate 1000 synthetic transactions with ±15% noise
synthetic_df = sanitizer.generate_synthetic(sanitized, n_synthetic=1000)
# Result: 1000 transactions preserving behavioral patterns, but NO identities
```

### Step 3: Behavioral Feature Extraction
```python
extractor = BehavioralFeatureExtractor()
features = extractor.extract_features(synthetic_df)
# Outputs 10 features:
# - income_stability (inverse of coefficient of variation)
# - expense_volatility (std/mean of debits)
# - savings_discipline (balance trend slope)
# - cashflow_health (credit/debit ratio)
# - transaction_consistency (timing regularity)
# - liquidity_stress (low balance frequency)
# - spending_aggression (large debit frequency)
# - avg_balance, total_transactions, credit_debit_ratio
```

### Step 4: Credit Scoring
```python
scorer = CreditScorer('credit_model.pkl')
result = scorer.score(features)
# Returns:
# {
#   'credit_score': 748,
#   'risk_level': 'Low Risk',
#   'risk_emoji': '🟢',
#   'top_features': [...],
#   'model_confidence': 0.85
# }
```

### Step 5: Explanation Generation
```python
explainer = CreditExplainer()
explanation = explainer.generate_explanation(
    credit_score=748,
    risk_level='Low Risk',
    features=features,
    top_features=result['top_features']
)
# Returns human-readable text:
# "Your credit score reflects good financial behavior. Consistent income 
#  patterns and predictable spending habits. Your financial profile shows 
#  growing account balance, with healthy income-to-expense ratio..."
```

## 🎯 Credit Score Ranges

| Score Range | Risk Level | Emoji | Description |
|-------------|-----------|-------|-------------|
| 800-900 | Excellent | 🌟 | Outstanding financial behavior |
| 700-799 | Low Risk | 🟢 | Strong financial patterns |
| 600-699 | Moderate Risk | 🟡 | Acceptable behavior with room for improvement |
| 500-599 | High Risk | 🟠 | Concerning patterns detected |
| 300-499 | Very High Risk | 🔴 | Significant financial challenges |

## 🔬 Behavioral Features Explained

1. **income_stability** (0-1): How consistent is income?
   - Calculated as: `1 / (1 + coefficient_of_variation)`
   - High = Predictable income (good)
   - Low = Irregular income (concerning)

2. **expense_volatility** (0-1+): How variable are expenses?
   - Calculated as: `std_dev(debits) / mean(debits)`
   - Low = Predictable spending (good)
   - High = Erratic spending (concerning)

3. **savings_discipline** (-1 to +1): Is balance growing or shrinking?
   - Calculated as: `slope of balance trend`
   - Positive = Growing savings (good)
   - Negative = Depleting funds (concerning)

4. **cashflow_health** (0-2+): Income vs expenses ratio
   - Calculated as: `total_credits / total_debits`
   - >1.5 = Strong surplus (good)
   - <1.1 = Barely breaking even (concerning)

5. **transaction_consistency** (0-1): How regular are transaction timings?
   - Calculated from: `time gaps between transactions`
   - High = Regular patterns (good)
   - Low = Irregular activity (neutral/concerning)

6. **liquidity_stress** (0-1): How often is balance low?
   - Calculated as: `frequency of balance < 20th percentile`
   - Low = Consistently liquid (good)
   - High = Frequent low-balance periods (concerning)

7. **spending_aggression** (0-1): How often are large debits made?
   - Calculated as: `frequency of debits > 80th percentile`
   - Low = Controlled spending (good)
   - High = Frequent large purchases (concerning)

## 🤔 Why This Approach?

### Traditional Credit Scoring Problems
1. **Identity Leakage**: "User_ID 12345 spent at Starbucks" → Full consumer graph
2. **Merchant Inference**: "Category: Dining" → Lifestyle profiling
3. **Transaction Tracking**: "txn_id links to previous purchases" → Surveillance
4. **Personal Identifiers**: "Name, SSN, Address" → Privacy nightmare

### Our Solution
1. **No Identifiers**: Impossible to link back to individuals
2. **No Semantics**: Cannot infer what/where/from whom
3. **Behavioral Only**: Patterns reveal creditworthiness WITHOUT surveillance
4. **Synthetic Data**: Even behavioral patterns are noise-injected (±15%)

### Why Behavioral Data ≠ Surveillance
**Surveillance:**
- "John Doe bought coffee at Starbucks on 5th Ave at 8:32 AM"
- Tracks WHO, WHAT, WHERE, WHEN
- Enables profiling, targeting, discrimination

**Our Approach:**
- "Regular small debits with low volatility"
- Analyzes HOW (behavior), not WHO/WHAT/WHERE
- Cannot reverse engineer identities or transactions

### Ethical Considerations

**This system is designed to be:**
1. **Defensible**: Can explain to regulators why privacy is preserved
2. **Minimal**: Only collects what's needed (behavioral patterns)
3. **Explainable**: Users understand WHY they got their score
4. **Non-discriminatory**: No demographics, locations, or lifestyle signals

**This system will NEVER:**
1. Store transaction descriptions
2. Link transactions to individuals
3. Infer merchant identities
4. Enable reverse lookups

## 🧪 Testing

### Unit Tests (Future)
```bash
pytest tests/
```

### Manual Testing
```bash
# 1. Generate synthetic data
python src/privacy/sanitize_and_synthesize.py

# 2. Extract features
python src/features/behavioral_features.py

# 3. Train model
python src/model/train.py

# 4. Calculate score
python src/model/score.py
```

## 🛡️ Security Considerations

1. **Data Retention**: Raw transaction data (WITH identifiers) should be deleted immediately after sanitization
2. **Model Updates**: Retrain periodically on fresh synthetic data
3. **API Security**: Add authentication (not included in MVP)
4. **Audit Logging**: Log predictions (scores) but NOT input data

## 📝 License

MIT License - Use freely, but understand privacy implications.

## 🤝 Contributing

This is an MVP. Improvements welcome:
- [ ] Add authentication to API
- [ ] Improve feature engineering
- [ ] Add model versioning
- [ ] Create dashboard UI
- [ ] Add automated tests
- [ ] Benchmark against traditional credit models

## ⚠️ Disclaimer

This is a PROTOTYPE for demonstrating privacy-preserving credit scoring. NOT intended for production use without:
1. Regulatory approval
2. Extensive testing
3. Security hardening
4. Legal review

---

**Built with privacy as the foundation, not an afterthought.**
