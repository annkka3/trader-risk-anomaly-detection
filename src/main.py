import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT/'data/trader_performance.csv')

# Interpretable rule-based suspicious score 0-100
score = (
    np.clip((df['win_rate'] - 0.65) / 0.30, 0, 1) * 20 +
    np.clip((df['max_drawdown_pct'] - 18) / 35, 0, 1) * 15 +
    np.clip((df['payout_amount'] - 3000) / 18000, 0, 1) * 20 +
    np.clip((df['accounts_per_ip'] - 2) / 10, 0, 1) * 20 +
    np.clip((1.5 - df['avg_hold_time_hours']) / 1.5, 0, 1) * 10 +
    np.clip((df['news_trade_share'] - .4) / .5, 0, 1) * 15
)
df['suspicious_score'] = np.round(score, 1)
df['risk_tier'] = pd.cut(df['suspicious_score'], bins=[-1,35,65,100], labels=['low','medium','high'])

summary = df.groupby('risk_tier', observed=True).agg(
    traders=('trader_id','count'),
    avg_win_rate=('win_rate','mean'),
    avg_drawdown=('max_drawdown_pct','mean'),
    total_payout=('payout_amount','sum'),
    avg_accounts_per_ip=('accounts_per_ip','mean')
).reset_index()

(ROOT/'results').mkdir(exist_ok=True)
df.sort_values('suspicious_score', ascending=False).to_csv(ROOT/'results/trader_risk_scores.csv', index=False)
summary.to_csv(ROOT/'results/risk_tier_summary.csv', index=False)

plt.figure(figsize=(8,4))
plt.hist(df['suspicious_score'], bins=30)
plt.title('Distribution of suspicious scores')
plt.xlabel('Suspicious score')
plt.ylabel('Number of traders')
plt.tight_layout()
plt.savefig(ROOT/'results/suspicious_score_distribution.png', dpi=160)

plt.figure(figsize=(6,4))
plt.scatter(df['max_drawdown_pct'], df['payout_amount'], alpha=.5)
plt.title('Drawdown vs payout amount')
plt.xlabel('Max drawdown, %')
plt.ylabel('Payout amount')
plt.tight_layout()
plt.savefig(ROOT/'results/drawdown_vs_payout.png', dpi=160)

print(summary.to_string(index=False))
