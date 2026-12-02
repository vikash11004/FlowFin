> Current scoring note: spending discipline also deducts up to 25 component points in proportion to the share of spending above observed inflows. See [README](README.md) for the current application workflow.

# Formula-Based Credit Scoring System

## Overview

This system calculates credit scores using **deterministic mathematical formulas** instead of machine learning. The approach ensures full transparency, regulatory compliance, and explainability.

**Score Range:** 300-900

## Scoring Formula

```
CREDIT_SCORE = 300 + (WeightedComponentSum × 6)
```

Where `WeightedComponentSum` is calculated from 5 components, each scored 0-100.

## Components & Weights

### 1. Cash Flow Stability (30%)

**Measures:** Consistency of income timing and amounts

**Formula:**
```
gap_cv = std(credit_gaps) / mean(credit_gaps)
amount_cv = std(credit_amounts) / mean(credit_amounts)
combined_cv = (gap_cv + amount_cv) / 2
score = 100 × (1 - combined_cv)
```

**Interpretation:**
- **90-100:** Very regular income (e.g., bi-weekly salary with consistent amounts)
- **70-89:** Mostly regular with minor variations
- **50-69:** Semi-regular income (gig workers)
- **0-49:** Highly irregular income

### 2. Spending Discipline (25%)

**Measures:** Consistency and focus of spending patterns

**Formula:**
```
expense_volatility = std(debit_amounts) / mean(debit_amounts)
category_spread = unique_categories / max(5, num_debits × 0.3)
combined_metric = (expense_volatility + category_spread) / 2.5
score = 100 × (1 - combined_metric)
```

**Interpretation:**
- **90-100:** Very consistent spending habits
- **70-89:** Good spending discipline
- **50-69:** Moderate discipline
- **0-49:** Erratic spending patterns

### 3. Balance Survival Strength (25%)

**Measures:** Ability to maintain positive balance and financial health

**Formula:**
```
floor_ratio = min_balance / median_balance (clamped to [-2, 1])
near_zero_penalty = count(balance < 0.2×median) / total_transactions
negative_penalty = count(balance < 0) / total_transactions × 2
balance_trend = tanh(trend_slope / abs(avg_balance))

floor_score = (floor_ratio + 2) × 20
score = 20 + floor_score - (near_zero_penalty × 25) - (negative_penalty × 15) + (balance_trend × 15)
```

**Interpretation:**
- **80-100:** Always maintains healthy balance, positive trend
- **60-79:** Generally positive balance with good buffer
- **40-59:** Sometimes approaches zero, neutral trend
- **20-39:** Frequently low balance, declining trend
- **0-19:** Negative balances, severe financial stress

### 4. Savings & Retention (10%)

**Measures:** Ability to save and grow wealth

**Formula:**
```
net_savings = ending_balance - starting_balance
retention_ratio = max(0, net_savings / total_income)
balance_growth_pct = (ending_balance - starting_balance) / abs(starting_balance)

retention_score = min(70, retention_ratio × 100)
growth_score = max(0, min(30, (balance_growth_pct + 1) × 15))
score = retention_score + growth_score
```

**Interpretation:**
- **70-100:** Strong savings habit, growing wealth
- **50-69:** Moderate savings ability
- **30-49:** Minimal savings
- **0-29:** No savings, declining wealth

### 5. Shock Absorption (10%)

**Measures:** Recovery ability from large unexpected expenses

**Formula:**
```
shock_threshold = 3 × mean_debit
shocks = debits where amount > shock_threshold
recovery_time = avg(transactions until balance recovers to pre-shock level)

score = max(0, 100 - (recovery_time / 50) × 100)
if num_shocks > 2: score × 0.8
```

**Interpretation:**
- **90-100:** No major shocks or quick recovery
- **70-89:** Recovers from shocks within reasonable time
- **50-69:** Slow recovery from financial shocks
- **0-49:** Poor shock absorption, prolonged recovery

## Risk Bands

| Score Range | Risk Level | Description |
|-------------|------------|-------------|
| 750-900 | Excellent | Exceptional financial health |
| 650-749 | Good | Strong financial management |
| 550-649 | Fair | Acceptable credit behavior |
| 300-549 | Poor | High-risk financial patterns |

## Example Calculations

### Excellent Credit (Score: 835)
- Cash Flow: 100/100 (perfect regularity)
- Spending: 98/100 (very disciplined)
- Balance: 69/100 (healthy balance maintained)
- Savings: 74/100 (strong savings rate)
- Shock: 100/100 (no major shocks)

**Weighted Sum:** (100×0.3 + 98×0.25 + 69×0.25 + 74×0.1 + 100×0.1) = 89.15  
**Final Score:** 300 + (89.15 × 6) = **835**

### Poor Credit (Score: 548)
- Cash Flow: 66/100 (irregular income)
- Spending: 58/100 (undisciplined)
- Balance: 0/100 (negative balances)
- Savings: 0/100 (no savings)
- Shock: 72/100 (struggles with recovery)

**Weighted Sum:** (66×0.3 + 58×0.25 + 0×0.25 + 0×0.1 + 72×0.1) = 41.30  
**Final Score:** 300 + (41.30 × 6) = **548**

## Advantages Over ML

### 1. Full Explainability
Every point in the score can be traced to specific formulas and transaction patterns. No "black box" predictions.

### 2. Regulatory Compliance
Meets requirements for:
- Fair Credit Reporting Act (FCRA)
- Equal Credit Opportunity Act (ECOA)
- GDPR Article 22 (right to explanation)

### 3. Deterministic
Same input always produces same output. No model drift or training data dependency.

### 4. No Training Required
Works immediately without historical labeled data or model training.

### 5. Easy to Audit
Regulators and auditors can verify calculations manually.

### 6. Transparent Thresholds
Risk bands are clearly defined, not learned from data.

## Implementation

### API Usage

```python
from src.features.formula_scorer import calculate_credit_score
import pandas as pd

# Prepare transaction data
df = pd.DataFrame({
    'txn_id': [1, 2, 3, 4, 5],
    'type': ['credit', 'debit', 'debit', 'credit', 'debit'],
    'category': ['salary', 'food', 'rent', 'salary', 'food'],
    'amount': [5000, 50, 1500, 5000, 50],
    'balance': [5000, 4950, 3450, 8450, 8400]
})

# Calculate score
result = calculate_credit_score(df)

print(f"Credit Score: {result['credit_score']}")
print(f"Components: {result['components']}")
```

### REST API

```bash
# Upload transactions and get credit score
curl -X POST http://localhost:8000/full-pipeline \
  -F "file=@transactions.csv" \
  -F "n_synthetic=1000"
```

**Response:**
```json
{
  "credit_score": 735,
  "risk_level": "Good",
  "risk_emoji": "🟡",
  "explanation": "Component breakdown with detailed formulas...",
  "components": {
    "cash_flow_stability": {"score": 85.2, "explanation": "..."},
    "spending_discipline": {"score": 78.5, "explanation": "..."},
    ...
  },
  "privacy_safe": true
}
```

## Privacy Features

Despite being formula-based, the system maintains strong privacy:

1. **PII Destruction:** Transaction IDs, user IDs, descriptions removed
2. **Behavioral Patterns Only:** Uses aggregated metrics, not individual transactions
3. **Synthetic Data Generation:** Creates privacy-safe demo data (for testing)
4. **No Reverse Mapping:** Cannot reconstruct original transactions from score

## Testing

Run comprehensive tests:

```bash
python test_formula_scorer.py
```

Tests include:
- ✅ Excellent credit behavior (target: 750-900)
- ✅ Good credit behavior (target: 650-749)
- ✅ Fair credit behavior (target: 550-649)
- ✅ Poor credit behavior (target: 300-549)
- ✅ Determinism (same input → same output)

## Customization

To adjust formulas, edit `src/features/formula_scorer.py`:

```python
class FormulaScorer:
    def __init__(self):
        # Modify component weights
        self.weights = {
            'cash_flow_stability': 0.30,
            'spending_discipline': 0.25,
            'balance_survival': 0.25,
            'savings_retention': 0.10,
            'shock_absorption': 0.10
        }
```

## Comparison: Formula vs ML

| Aspect | Formula-Based | ML-Based |
|--------|---------------|----------|
| **Explainability** | ✅ Full transparency | ⚠️ Limited (feature importance) |
| **Regulatory** | ✅ FCRA/ECOA compliant | ❌ May violate FCRA § 615 |
| **Consistency** | ✅ Deterministic | ⚠️ Model drift possible |
| **Training** | ✅ None required | ❌ Requires labeled data |
| **Auditability** | ✅ Manual verification | ❌ Complex to audit |
| **Accuracy** | ⚠️ Good (formula-defined) | ✅ Excellent (98%+ R²) |
| **Adaptability** | ❌ Manual updates | ✅ Learns from data |

## Future Enhancements

Potential improvements while maintaining determinism:

1. **Industry-Specific Formulas:** Retail credit vs auto loans
2. **Geographic Adjustments:** Cost of living variations
3. **Time-Weighted Components:** Recent behavior weighted more
4. **Multi-Currency Support:** Forex normalization
5. **Alternative Data:** Utility payments, rent history

## References

- [FICO Credit Score Methodology](https://www.myfico.com/credit-education/whats-in-your-credit-score)
- [VantageScore Model](https://vantagescore.com/consumer/)
- [CFPB Credit Scoring Guidance](https://www.consumerfinance.gov/credit-reports-and-scores/)

---

**Version:** 1.0.0  
**Last Updated:** January 6, 2026  
**License:** MIT
