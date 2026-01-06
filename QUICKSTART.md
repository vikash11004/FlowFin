# Quick Start Guide: Formula-Based Credit Scoring

## 🚀 Start the System (2 Steps)

### Step 1: Start API
```powershell
python src/api/app.py
```
✅ API running at http://localhost:8000

### Step 2: Start UI
```powershell
.\venv\Scripts\python.exe -m streamlit run ui_app.py
```
✅ UI running at http://localhost:8501

## 📊 Test the System

### Option 1: Use Web UI
1. Open http://localhost:8501
2. Upload CSV file (or use sample data)
3. Click "Calculate Credit Score"
4. View score + 5 component breakdown

### Option 2: Run Demo Script
```powershell
python demo_formula_api.py
```
Tests both excellent and poor credit profiles.

### Option 3: Run Unit Tests
```powershell
python test_formula_scorer.py
```
Comprehensive tests across 4 credit tiers.

## 📝 CSV Format

Your transaction file should have:
```csv
txn_id,type,category,amount,balance
1,credit,salary,5000,5000
2,debit,food,50,4950
3,debit,rent,1500,3450
4,credit,salary,5000,8450
```

**Required columns:** `type`, `amount`, `balance`  
**Optional:** `txn_id`, `user_id`, `description`, `category`

## 🎯 Score Interpretation

| Score | Risk Level | Meaning |
|-------|------------|---------|
| 750-900 | 🟢 Excellent | Exceptional financial health |
| 650-749 | 🟡 Good | Strong financial management |
| 550-649 | 🟠 Fair | Acceptable credit behavior |
| 300-549 | 🔴 Poor | High-risk patterns |

## 🔍 Component Weights

- **Cash Flow Stability:** 30%
- **Spending Discipline:** 25%
- **Balance Survival:** 25%
- **Savings & Retention:** 10%
- **Shock Absorption:** 10%

## 💡 Key Features

✅ **Deterministic** - Same input always produces same output  
✅ **Explainable** - Every point traceable to formulas  
✅ **Privacy-Safe** - PII destroyed during processing  
✅ **Regulatory Compliant** - FCRA/ECOA friendly  
✅ **No Training Required** - Works immediately  

## 🛠️ Common Commands

```powershell
# Check API status
curl http://localhost:8000/health

# Stop all Python processes
Stop-Process -Name python -Force

# View API documentation
# Open http://localhost:8000/docs in browser
```

## 📚 Documentation

- **Full formulas:** `FORMULA_SCORING.md`
- **Implementation details:** `IMPLEMENTATION_SUMMARY.md`
- **Code:** `src/features/formula_scorer.py`

## ⚡ Troubleshooting

**API won't start?**
- Check if port 8000 is free
- Stop existing Python processes
- Verify venv is activated

**UI shows errors?**
- Ensure API is running first
- Check API health: http://localhost:8000/health
- Try refreshing browser

**Scores seem wrong?**
- Verify CSV has `balance` column
- Check for negative balances (heavily penalized)
- Ensure transactions are in chronological order

## 🎉 You're Ready!

Both servers running? Open http://localhost:8501 and upload your transaction data!
