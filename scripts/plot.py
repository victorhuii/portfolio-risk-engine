"""Optional figure generation: requires matplotlib; no provider daily data published."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1];report=json.loads((root/'docs/evaluation.json').read_text());models=report['evaluation']['models']
fig,axes=plt.subplots(1,2,figsize=(12,4.5),layout='constrained');names=list(models);labels=['Historical','Sample Gaussian','EWMA Gaussian']
axes[0].bar(labels,[models[k]['exceptions'] for k in names],color=['#286b67','#426795','#9a6b32'],width=.6)
axes[0].axhline(next(iter(models.values()))['expected_exceptions'],color='#555555',linestyle='--',label='Expected at 99% VaR');axes[0].set(title='2019–2025 · one-day VaR exceptions',ylabel='Observed loss > forecast VaR');axes[0].legend(frameon=False)
risk=report['latest_snapshot']['estimators']['historical'];assets=report['assets'];axes[1].barh(assets,[100*x for x in risk['components']],color='#286b67');axes[1].set(title='Latest historical ES · component attribution',xlabel='Contribution to one-day expected shortfall (% NAV)')
for ax in axes:ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.15)
fig.suptitle('Portfolio Risk Engine',fontsize=16);fig.supxlabel('Fixed equal exposures · current-vintage research baskets · historical diagnostics, not loss guarantees',fontsize=9)
fig.savefig(root/'docs/assets/risk-evidence.png',dpi=160);fig.savefig(root/'docs/assets/risk-evidence.svg')
