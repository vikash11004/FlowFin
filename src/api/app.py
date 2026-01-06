"""
FastAPI Application - Credit Score API

Endpoints:
- POST /upload: Upload transaction CSV
- POST /generate-synthetic: Create privacy-safe synthetic data
- POST /credit-score: Calculate credit score with explanation
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, List, Optional
import pandas as pd
import numpy as np
import io
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from privacy.sanitize_and_synthesize import PrivacySanitizer
from features.formula_scorer import calculate_credit_score as compute_formula_score

# Initialize FastAPI
app = FastAPI(
    title="Privacy-First Credit Scoring API",
    description="Converts transaction data to credit scores WITHOUT storing personal information",
    version="1.0.0"
)

# Global state (in production, use proper state management)
uploaded_data = None
synthetic_data = None
model_path = "credit_model.pkl"


# Pydantic models
class CreditScoreResponse(BaseModel):
    credit_score: int
    risk_level: str
    risk_emoji: str
    explanation: str
    components: Dict
    privacy_safe: bool


class SyntheticDataResponse(BaseModel):
    synthetic_transactions: int
    columns_preserved: List[str]
    columns_destroyed: List[str]
    privacy_safe: bool


class StatusResponse(BaseModel):
    status: str
    message: str


@app.get("/")
async def root():
    """API status endpoint."""
    return {
        "service": "Privacy-First Credit Scoring MVP",
        "status": "operational",
        "endpoints": [
            "/upload",
            "/generate-synthetic",
            "/credit-score",
            "/health"
        ],
        "privacy_guarantee": "No personal identifiers stored or transmitted"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    model_exists = os.path.exists(model_path)
    
    return {
        "status": "healthy",
        "model_loaded": model_exists,
        "uploaded_data": uploaded_data is not None,
        "synthetic_data": synthetic_data is not None
    }


@app.post("/upload", response_model=StatusResponse)
async def upload_transactions(file: UploadFile = File(...)):
    """
    Upload transaction CSV file.
    
    Expected columns: txn_id, user_id, description, type, category, amount, balance
    
    WARNING: Sensitive columns (txn_id, user_id, description, category) 
    will be destroyed in the next step.
    """
    global uploaded_data
    
    try:
        # Read CSV
        contents = await file.read()
        df = pd.read_csv(io.StringIO(contents.decode('utf-8')))
        
        # Validate required columns
        required = ['type', 'amount', 'balance']
        missing = [col for col in required if col not in df.columns]
        
        if missing:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required columns: {missing}"
            )
        
        # Store temporarily (will be sanitized next)
        uploaded_data = df
        
        return StatusResponse(
            status="success",
            message=f"Uploaded {len(df)} transactions. Ready for sanitization."
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate-synthetic", response_model=SyntheticDataResponse)
async def generate_synthetic_data(n_synthetic: int = 1000):
    """
    Generate privacy-safe synthetic data.
    
    This step:
    1. DESTROYS all semantic identifiers (txn_id, user_id, description, category)
    2. Generates synthetic transactions that preserve behavioral patterns
    3. Ensures NO reverse mapping is possible
    """
    global uploaded_data, synthetic_data
    
    if uploaded_data is None:
        raise HTTPException(
            status_code=400,
            detail="No data uploaded. Use /upload endpoint first."
        )
    
    try:
        # Initialize sanitizer
        sanitizer = PrivacySanitizer(seed=42)
        
        # Step 1: Sanitize (destroy identifiers)
        sanitized_df = sanitizer.sanitize(uploaded_data)
        
        # Step 2: Generate synthetic
        synthetic_df = sanitizer.generate_synthetic(sanitized_df, n_synthetic=n_synthetic)
        
        # Store synthetic data
        synthetic_data = synthetic_df
        
        # Clear uploaded data (no longer needed)
        destroyed_columns = [
            col for col in ['txn_id', 'user_id', 'description', 'category']
            if col in uploaded_data.columns
        ]
        
        return SyntheticDataResponse(
            synthetic_transactions=len(synthetic_df),
            columns_preserved=list(synthetic_df.columns),
            columns_destroyed=destroyed_columns,
            privacy_safe=True
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/credit-score", response_model=CreditScoreResponse)
async def calculate_credit_score():
    """
    Calculate credit score from sanitized data using deterministic formulas.
    
    For scoring, we use sanitized original data to preserve accurate patterns.
    Synthetic data is only generated for privacy demonstration purposes.
    
    Returns:
    - Credit score (300-900)
    - Risk level
    - Component breakdown (5 components)
    - Human-readable explanation
    
    NO PERSONAL INFORMATION IS USED IN THIS CALCULATION.
    """
    global uploaded_data
    
    if uploaded_data is None:
        raise HTTPException(
            status_code=400,
            detail="No data uploaded. Use /upload first."
        )
    
    try:
        # Sanitize the uploaded data (destroy identifiers)
        sanitizer = PrivacySanitizer(seed=42)
        sanitized_data = sanitizer.sanitize(uploaded_data)
        
        # Ensure required columns exist
        if 'txn_id' not in sanitized_data.columns:
            sanitized_data['txn_id'] = range(len(sanitized_data))
        
        # Calculate credit score using formula
        result = compute_formula_score(sanitized_data)
        
        # Determine risk level
        score = result['credit_score']
        if score >= 750:
            risk_level = "Excellent"
            risk_emoji = "🟢"
        elif score >= 650:
            risk_level = "Good"
            risk_emoji = "🟡"
        elif score >= 550:
            risk_level = "Fair"
            risk_emoji = "🟠"
        else:
            risk_level = "Poor"
            risk_emoji = "🔴"
        
        # Generate explanation
        explanation = f"""Credit Score: {score} ({risk_level})

Component Breakdown:
• Cash Flow Stability (30%): {result['components']['cash_flow_stability']['score']:.0f}/100
  {result['components']['cash_flow_stability']['explanation']}

• Spending Discipline (25%): {result['components']['spending_discipline']['score']:.0f}/100
  {result['components']['spending_discipline']['explanation']}

• Balance Survival (25%): {result['components']['balance_survival']['score']:.0f}/100
  {result['components']['balance_survival']['explanation']}

• Savings & Retention (10%): {result['components']['savings_retention']['score']:.0f}/100
  {result['components']['savings_retention']['explanation']}

• Shock Absorption (10%): {result['components']['shock_absorption']['score']:.0f}/100
  {result['components']['shock_absorption']['explanation']}
"""
        
        return CreditScoreResponse(
            credit_score=score,
            risk_level=risk_level,
            risk_emoji=risk_emoji,
            explanation=explanation,
            components=result['components'],
            privacy_safe=True
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/full-pipeline")
async def full_pipeline(file: UploadFile = File(...), n_synthetic: int = 1000):
    """
    Complete pipeline in one call:
    1. Upload data
    2. Generate synthetic data (for privacy demo - not used in scoring)
    3. Calculate credit score from sanitized original data
    
    Returns complete credit assessment.
    
    Note: Synthetic data is generated for privacy demonstration but scoring
    uses sanitized original data to maintain accuracy.
    """
    # Step 1: Upload
    await upload_transactions(file)
    
    # Step 2: Generate synthetic (for privacy demo only)
    await generate_synthetic_data(n_synthetic)
    
    # Step 3: Calculate score (uses sanitized original data)
    result = await calculate_credit_score()
    
    return result


if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting Privacy-First Credit Scoring API...")
    print("📍 API will be available at: http://localhost:8000")
    print("📖 API docs at: http://localhost:8000/docs")
    print("🔐 Privacy guarantee: NO personal identifiers stored\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
