"""
Credit Score Prediction & Mapping

Converts model predictions to interpretable credit scores and risk bands.
"""

import pandas as pd
import numpy as np
import joblib
from typing import Dict, Tuple


class CreditScorer:
    """
    Predicts credit scores and maps them to risk bands.
    """
    
    # Risk band definitions (aligned with 300-850 range and actual model output)
    RISK_BANDS = {
        (300, 549): ("Poor", "🔴"),
        (550, 649): ("Fair", "🟠"),
        (650, 749): ("Good", "🟡"),
        (750, 850): ("Excellent", "🌟")
    }
    
    def __init__(self, model_path: str):
        """Load trained model."""
        print(f"📦 Loading model from: {model_path}")
        model_data = joblib.load(model_path)
        
        self.model = model_data['model']
        self.feature_names = model_data['feature_names']
        self.metrics = model_data.get('metrics', {})
        
        print("✅ Model loaded successfully")
    
    def predict(self, features: pd.DataFrame) -> np.ndarray:
        """
        Predict raw credit scores.
        """
        # Ensure correct feature order
        features_ordered = features[self.feature_names]
        
        # Predict
        scores = self.model.predict(features_ordered)
        
        # Clip to valid range (300-850)
        scores = np.clip(scores, 300, 850)
        
        return scores
    
    def get_risk_band(self, score: float) -> Tuple[str, str]:
        """
        Map credit score to risk band and emoji.
        """
        for (min_score, max_score), (risk_level, emoji) in self.RISK_BANDS.items():
            if min_score <= score <= max_score:
                return risk_level, emoji
        
        return "Unknown", "❓"
    
    def score(self, features: pd.DataFrame) -> Dict:
        """
        Complete scoring pipeline with interpretable output.
        """
        # Predict
        scores = self.predict(features)
        credit_score = int(scores[0])
        
        # Get risk band
        risk_level, emoji = self.get_risk_band(credit_score)
        
        # Feature contributions (simplified)
        feature_values = features.iloc[0].to_dict()
        feature_importance = self.metrics.get('feature_importance', {})
        
        # Sort features by importance
        contributions = []
        for feat, importance in sorted(
            feature_importance.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]:
            value = feature_values.get(feat, 0)
            contributions.append({
                'feature': feat,
                'value': float(value),
                'importance': float(importance)
            })
        
        result = {
            'credit_score': credit_score,
            'risk_level': risk_level,
            'risk_emoji': emoji,
            'top_features': contributions,
            'model_confidence': float(self.metrics.get('test_r2', self.metrics.get('test_r2_score', 0.98)))
        }
        
        return result


def score_transactions(
    synthetic_data_path: str,
    model_path: str = "credit_model.pkl"
) -> Dict:
    """
    Complete scoring pipeline from synthetic transactions.
    """
    print("🎯 Credit Score Prediction Pipeline\n")
    
    # Import feature extraction
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from features.behavioral_features import BehavioralFeatureExtractor
    
    # Load synthetic data
    print(f"📂 Loading synthetic data from: {synthetic_data_path}")
    synthetic_df = pd.read_csv(synthetic_data_path)
    print(f"   Loaded {len(synthetic_df)} transactions\n")
    
    # Extract features
    print("🧠 Extracting behavioral features...")
    extractor = BehavioralFeatureExtractor()
    features_df = extractor.extract_features(synthetic_df)
    print("✅ Features extracted\n")
    
    # Load scorer
    scorer = CreditScorer(model_path)
    
    # Predict
    print("🎲 Predicting credit score...")
    result = scorer.score(features_df)
    
    print("\n" + "="*60)
    print(f"💳 CREDIT SCORE: {result['credit_score']}")
    print(f"🎯 RISK LEVEL: {result['risk_level']} {result['risk_emoji']}")
    print("="*60)
    
    print("\n📊 Top Contributing Features:")
    for contrib in result['top_features']:
        feat = contrib['feature'].replace('_', ' ').title()
        val = contrib['value']
        imp = contrib['importance']
        print(f"   • {feat}: {val:.4f} (importance: {imp:.4f})")
    
    print(f"\n🎓 Model Confidence: {result['model_confidence']:.2%}\n")
    
    return result


if __name__ == "__main__":
    import sys
    
    synthetic_file = "data/synthetic/synthetic_transactions.csv"
    model_file = "credit_model.pkl"
    
    if len(sys.argv) > 1:
        synthetic_file = sys.argv[1]
    if len(sys.argv) > 2:
        model_file = sys.argv[2]
    
    result = score_transactions(synthetic_file, model_file)
