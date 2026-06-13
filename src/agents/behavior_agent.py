import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from src.database import get_user_transactions, get_user_profile

class BehaviorAnalysisAgent:
    def analyze(self, user_id):
        profile = get_user_profile(user_id)
        df_tx = get_user_transactions(user_id)
        
        if profile is None or df_tx.empty:
            return {"error": "User data insufficient for analysis."}

        credits = df_tx[df_tx['type'] == 'CREDIT']
        debits = df_tx[df_tx['type'] == 'DEBIT']

        total_inflow = credits['amount'].sum()
        total_outflow = debits['amount'].sum()

        category_spending = debits.groupby('category')['amount'].sum()
        top_category = category_spending.idxmax() if not category_spending.empty else "None"
        top_category_amount = category_spending.max() if not category_spending.empty else 0.0

        savings_rate = (total_inflow - total_outflow) / total_inflow if total_inflow > 0 else 0.0
        
        flags = []
        if profile['avg_balance'] > 500000.0:
            flags.append("HIGH_IDLE_BALANCE")
        if savings_rate < 0.15 and profile['occupation'] != 'Student':
            flags.append("LOW_SAVINGS_RATE")
        if profile['digital_adoption_score'] <= 3:
            flags.append("LOW_DIGITAL_ADOPTION")
            
        return {
            "user_id": user_id,
            "name": profile['name'],
            "occupation": profile['occupation'],
            "avg_balance": profile['avg_balance'],
            "preferred_language": profile['preferred_language'],
            "total_inflow": round(total_inflow, 2),
            "total_outflow": round(total_outflow, 2),
            "savings_rate_pct": round(savings_rate * 100, 2),
            "top_spending_category": top_category,
            "top_category_volume": round(top_category_amount, 2),
            "behavioral_flags": flags
        }

if __name__ == "__main__":
    analyzer = BehaviorAnalysisAgent()
    print("\n--- TESTING STUDENT (101) ---")
    print(analyzer.analyze(101))