"""
Formula-Based Credit Scoring
Deterministic credit score calculation based on transaction patterns.
Range: 300-900
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple


class FormulaScorer:
    """
    Calculates credit scores using deterministic formulas.
    
    Score = 300 + weighted sum of 5 components:
    - Cash Flow Stability (30%)
    - Spending Discipline (25%)
    - Balance Survival Strength (25%)
    - Savings & Retention (10%)
    - Shock Absorption (10%)
    
    Each component normalized to [0, 100]
    """
    
    def __init__(self):
        self.weights = {
            'cash_flow_stability': 0.30,
            'spending_discipline': 0.25,
            'balance_survival': 0.25,
            'savings_retention': 0.10,
            'shock_absorption': 0.10
        }
    
    def score(self, df: pd.DataFrame) -> Dict:
        """
        Calculate credit score from transaction data.
        
        Args:
            df: DataFrame with columns: txn_id, type, category, amount, balance
            
        Returns:
            Dictionary with credit score and component breakdown
        """
        # Ensure txn_id order (temporal sequence)
        df = df.sort_values('txn_id').reset_index(drop=True)
        
        # Calculate each component
        cash_flow = self._cash_flow_stability(df)
        spending = self._spending_discipline(df)
        balance_survival = self._balance_survival_strength(df)
        savings = self._savings_retention(df)
        shock = self._shock_absorption(df)
        
        # Calculate weighted score
        # Each component is 0-100, weighted sum also 0-100
        weighted_sum = (
            cash_flow['score'] * self.weights['cash_flow_stability'] +
            spending['score'] * self.weights['spending_discipline'] +
            balance_survival['score'] * self.weights['balance_survival'] +
            savings['score'] * self.weights['savings_retention'] +
            shock['score'] * self.weights['shock_absorption']
        )
        
        # Map 0-100 weighted sum to 300-900 score
        # 0 → 300, 100 → 900
        total_score = 300 + (weighted_sum * 6.0)
        
        # Clamp to valid range
        total_score = max(300, min(900, int(total_score)))
        
        return {
            'credit_score': total_score,
            'components': {
                'cash_flow_stability': cash_flow,
                'spending_discipline': spending,
                'balance_survival': balance_survival,
                'savings_retention': savings,
                'shock_absorption': shock
            }
        }
    
    def _cash_flow_stability(self, df: pd.DataFrame) -> Dict:
        """
        Component 1: Cash Flow Stability (30%)
        
        Measures consistency of income timing and amounts.
        """
        credits = df[df['type'].str.upper() == 'CREDIT'].copy()
        
        if len(credits) < 3:
            # Too few credits - low score
            return {
                'score': 30,
                'raw_value': 0,
                'explanation': 'Insufficient credit history (< 3 transactions)'
            }
        
        # Calculate gaps between credits
        credit_gaps = credits.index.to_series().diff().dropna()
        
        if len(credit_gaps) < 2:
            return {'score': 30, 'raw_value': 0, 'explanation': 'Insufficient gap data'}
        
        # Gap coefficient of variation
        gap_cv = credit_gaps.std() / credit_gaps.mean() if credit_gaps.mean() > 0 else 1.5
        
        # Amount coefficient of variation
        amount_cv = credits['amount'].std() / credits['amount'].mean() if credits['amount'].mean() > 0 else 1.5
        
        # Combined volatility (lower is better)
        # Scale: CV of 0 = 100, CV of 1 = 50, CV of 2+ = 0
        combined_cv = (gap_cv + amount_cv) / 2.0
        score = max(0, min(100, 100 * (1 - combined_cv)))
        
        return {
            'score': score,
            'raw_value': combined_cv,
            'explanation': f'Income regularity. Gap CV: {gap_cv:.2f}, Amount CV: {amount_cv:.2f}'
        }
    
    def _spending_discipline(self, df: pd.DataFrame) -> Dict:
        """
        Component 2: Spending Discipline (25%)
        
        Measures consistency and focus of spending patterns.
        """
        debits = df[df['type'].str.upper() == 'DEBIT'].copy()
        
        if len(debits) < 3:
            # Too few debits - neutral score
            return {
                'score': 50,
                'raw_value': 0,
                'explanation': 'Insufficient spending history (< 3 transactions)'
            }
        
        # Expense volatility (CV of amounts)
        expense_volatility = debits['amount'].std() / debits['amount'].mean() if debits['amount'].mean() > 0 else 1.5
        
        # Category spread (lower is better - focused spending)
        if 'category' in debits.columns:
            unique_categories = debits['category'].nunique()
            category_spread = min(1.0, unique_categories / max(5, len(debits) * 0.3))
        else:
            category_spread = 0.5  # Neutral if no category data
        
        # Combined discipline metric
        # CV of 0 + spread of 0 = 100, CV of 1.5 + spread of 1 = 0
        combined_metric = (expense_volatility + category_spread) / 2.5
        outflow = debits['amount'].sum()
        inflow = df.loc[df['type'].str.upper() == 'CREDIT', 'amount'].sum()
        uncovered = max(0, 1 - inflow / outflow) if outflow > 0 else 0
        score = max(0, min(100, 100 * (1 - combined_metric) - 25 * uncovered))
        
        return {
            'score': score,
            'raw_value': combined_metric,
            'explanation': f'Spending consistency. Volatility: {expense_volatility:.2f}, Category spread: {category_spread:.2f}, Outflow above observed inflow: {uncovered:.0%}'
        }
    
    def _balance_survival_strength(self, df: pd.DataFrame) -> Dict:
        """
        Component 3: Balance Survival Strength (25%)
        
        Measures ability to maintain positive balance and trend.
        """
        if 'balance' not in df.columns or len(df) < 2:
            return {
                'score': 50,
                'raw_value': 0,
                'explanation': 'Insufficient balance data'
            }
        
        min_balance = df['balance'].min()
        max_balance = df['balance'].max()
        avg_balance = df['balance'].mean()
        median_balance = df['balance'].median()
        
        # 1. Floor ratio (how low did balance get relative to median)
        # Heavily penalize negative balances
        if median_balance > 0:
            floor_ratio = max(-2, min(1, min_balance / median_balance))
        else:
            floor_ratio = -2  # Very bad if median is negative
        
        # 2. Near-zero/negative penalty
        if median_balance > 0:
            threshold = 0.2 * median_balance
            near_zero_count = (df['balance'] < threshold).sum()
            near_zero_penalty = near_zero_count / len(df)
        else:
            near_zero_penalty = 1.0
        
        # Count negative balance occurrences (severe penalty)
        negative_count = (df['balance'] < 0).sum()
        negative_penalty = (negative_count / len(df)) * 2.0  # Double penalty
        
        # 3. Balance trend (normalized)
        x = np.arange(len(df))
        if len(x) > 1 and avg_balance != 0:
            trend_slope = np.polyfit(x, df['balance'], 1)[0]
            # Normalize: positive trend is good, negative is bad
            balance_trend = np.tanh(trend_slope / (abs(avg_balance) + 1))
        else:
            balance_trend = 0
        
        # Combined score
        # floor_ratio: -2 to 1 → scale to 0-60
        floor_score = max(0, (floor_ratio + 2) * 20)
        
        # near_zero_penalty: 0 to 1 → subtract 0-25
        penalty_score = -(near_zero_penalty * 25)
        
        # negative_penalty: 0 to 2 → subtract 0-30
        negative_score = -(negative_penalty * 15)
        
        # trend: -1 to 1 → add -15 to +15
        trend_score = balance_trend * 15
        
        # Base score starts at 20
        score = max(0, min(100, 20 + floor_score + penalty_score + negative_score + trend_score))
        
        return {
            'score': score,
            'raw_value': floor_ratio,
            'explanation': f'Balance health. Min: {min_balance:.0f}, Floor ratio: {floor_ratio:.2f}, Near-zero: {near_zero_penalty:.1%}, Negative: {negative_penalty:.1%}, Trend: {balance_trend:.3f}'
        }
    
    def _savings_retention(self, df: pd.DataFrame) -> Dict:
        """
        Component 4: Savings & Retention (10%)
        
        Measures ability to save and retain money.
        """
        if 'balance' not in df.columns or len(df) < 2:
            return {
                'score': 50,
                'raw_value': 0,
                'explanation': 'Insufficient data for savings calculation'
            }
        
        credits = df[df['type'].str.upper() == 'CREDIT']
        
        if len(credits) == 0:
            return {
                'score': 20,
                'raw_value': 0,
                'explanation': 'No income detected'
            }
        
        # Total income
        total_credits = credits['amount'].sum()
        
        # Ending vs starting balance
        starting_balance = df['balance'].iloc[0]
        ending_balance = df['balance'].iloc[-1]
        net_savings = ending_balance - starting_balance
        
        # Retention ratio (how much of income was retained)
        if total_credits > 0:
            retention_ratio = max(0, net_savings / total_credits)
        else:
            retention_ratio = 0
        
        # Balance growth percentage
        if abs(starting_balance) > 0:
            balance_growth_pct = (ending_balance - starting_balance) / abs(starting_balance)
        else:
            balance_growth_pct = 1.0 if ending_balance > 0 else 0
        
        # Score calculation
        # Retention: 0-1 → 0-70 points
        retention_score = min(70, retention_ratio * 100)
        
        # Growth: -1 to 2+ → 0-30 points
        growth_score = max(0, min(30, (balance_growth_pct + 1) * 15))
        
        score = max(0, min(100, retention_score + growth_score))
        
        return {
            'score': score,
            'raw_value': retention_ratio,
            'explanation': f'Savings ability. Retained: {retention_ratio:.1%} of income, Balance growth: {balance_growth_pct:+.1%}'
        }
    
    def _shock_absorption(self, df: pd.DataFrame) -> Dict:
        """
        Component 5: Shock Absorption (10%)
        
        Measures ability to recover from large expenses.
        """
        debits = df[df['type'].str.upper() == 'DEBIT'].copy()
        
        if len(debits) < 5:
            return {
                'score': 70,
                'raw_value': 0,
                'explanation': 'Insufficient spending data for shock analysis'
            }
        
        mean_debit = debits['amount'].mean()
        
        # Identify shock events (>3x mean debit)
        shock_threshold = 3 * mean_debit
        shocks = debits[debits['amount'] > shock_threshold]
        
        if len(shocks) == 0:
            # No shocks detected - excellent
            return {
                'score': 100,
                'raw_value': 0,
                'explanation': 'No major spending shocks detected'
            }
        
        # For each shock, measure recovery time
        recovery_times = []
        
        for shock_idx in shocks.index:
            if shock_idx not in df.index:
                continue
                
            # Get balance before shock
            pre_shock_balance = df.loc[shock_idx, 'balance'] + shocks.loc[shock_idx, 'amount']
            
            # Find when balance recovers
            future_df = df[df.index > shock_idx]
            recovered = future_df[future_df['balance'] >= pre_shock_balance]
            
            if len(recovered) > 0:
                recovery_txns = recovered.index[0] - shock_idx
                recovery_times.append(recovery_txns)
            else:
                # Never recovered
                recovery_times.append(len(df) - shock_idx)
        
        if len(recovery_times) == 0:
            mean_recovery = 0
        else:
            mean_recovery = np.mean(recovery_times)
        
        # Normalize recovery time (assuming 50 txns is very bad)
        score = max(0, min(100, 100 - (mean_recovery / 50) * 100))
        
        # Penalize multiple shocks
        if len(shocks) > 2:
            score *= 0.8
        
        return {
            'score': score,
            'raw_value': mean_recovery,
            'explanation': f'Recovery ability. Shocks: {len(shocks)}, Avg recovery: {mean_recovery:.1f} txns'
        }


def calculate_credit_score(df: pd.DataFrame) -> Dict:
    """
    Convenience function to calculate credit score.
    
    Args:
        df: Transaction DataFrame
        
    Returns:
        Dictionary with score and breakdown
    """
    scorer = FormulaScorer()
    return scorer.score(df)
