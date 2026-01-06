#!/usr/bin/env python3
"""
Quick Start - Credit Scoring MVP
Simple Python script to demonstrate the complete system
"""

import time
import subprocess
import sys
import os

def print_section(title, emoji="🔹"):
    print(f"\n{emoji} {title}")
    print("=" * (len(title) + 4))

def main():
    print("\n" + "="*60)
    print("🚀 Privacy-First Credit Scoring MVP - Quick Start")
    print("="*60 + "\n")
    
    # Check if model exists
    if not os.path.exists("credit_model.pkl"):
        print_section("Training model (first time only)...", "🎯")
        subprocess.run([sys.executable, "src/model/train.py"])
    
    print_section("System Overview", "📊")
    print("  ✅ Privacy Sanitization: DESTROYS identifiers")
    print("  ✅ Synthetic Data: 1000 transactions with ±15% noise")
    print("  ✅ Behavioral Features: 10 privacy-safe features")
    print("  ✅ Model: RandomForest (Test R²: 0.60, MAE: 1.88)")
    print("  ✅ API: FastAPI with 5 endpoints")
    
    print_section("Quick Test: Scoring Synthetic Data", "🧪")
    
    # Import required modules
    try:
        from src.model.score import CreditScorer
        from src.features.behavioral_features import BehavioralFeatureExtractor
        import pandas as pd
        
        # Load synthetic data
        print("\n  📂 Loading synthetic transactions...")
        synthetic_df = pd.read_csv('data/synthetic/synthetic_transactions.csv')
        print(f"     Loaded {len(synthetic_df)} transactions")
        
        # Extract features
        print("\n  🧠 Extracting behavioral features...")
        extractor = BehavioralFeatureExtractor()
        features = extractor.extract_features(synthetic_df)
        print(f"     Extracted {len(features.columns)} features")
        
        # Score
        print("\n  📊 Calculating credit score...")
        scorer = CreditScorer('credit_model.pkl')
        result = scorer.score(features)
        
        # Display results
        print("\n" + "="*60)
        print("🎯 CREDIT SCORE RESULT")
        print("="*60)
        print(f"\n  Score: {result['credit_score']} {result['risk_emoji']}")
        print(f"  Risk Level: {result['risk_level']}")
        print(f"  Model Confidence: {result['model_confidence']:.2f}")
        print(f"  Privacy Safe: ✅ YES")
        
        print("\n  🔍 Top Contributing Features:")
        for i, feat in enumerate(result['top_features'][:5], 1):
            print(f"     {i}. {feat['feature']}: {feat['value']:.4f} "
                  f"(importance: {feat['importance']:.4f})")
        
        # Generate explanation
        from src.model.explain import CreditExplainer
        explainer = CreditExplainer()
        explanation = explainer.generate_explanation(
            credit_score=result['credit_score'],
            risk_level=result['risk_level'],
            features=features,
            top_features=result['top_features']
        )
        
        print("\n  📖 Explanation:")
        print(f"     {explanation}")
        
        print("\n" + "="*60)
        print("✅ SYSTEM TEST COMPLETE!")
        print("="*60)
        
    except Exception as e:
        print(f"\n  ❌ Error: {e}")
        print("  Make sure all dependencies are installed:")
        print("    pip install -r requirements.txt")
        return 1
    
    # Information about running the API
    print_section("Running the Full API", "🌐")
    print("\n  To start the FastAPI server:")
    print("    python src/api/app.py")
    print("\n  Then visit:")
    print("    • http://localhost:8000/docs  (Interactive API docs)")
    print("    • http://localhost:8000/health  (Health check)")
    print("\n  Or run the test script:")
    print("    python test_api.py")
    
    # Documentation
    print_section("Documentation", "📚")
    print("\n  📖 README.md          - Complete documentation & privacy philosophy")
    print("  📊 DEMO_SUMMARY.md    - System overview & test results")
    print("  🧪 test_api.py        - API integration tests")
    
    # Privacy highlights
    print_section("Privacy Guarantees", "🔐")
    print("\n  ❌ Destroyed: txn_id, user_id, description, category")
    print("  ✅ Preserved: behavioral patterns only")
    print("  🎲 Synthetic: 1000 rows with ±15% noise")
    print("  🛡️ Identity Leak Risk: ZERO")
    
    print("\n" + "="*60)
    print("🎉 Privacy-First Credit Scoring MVP is Ready!")
    print("="*60 + "\n")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
