# Risk forecast evaluation

2019-01-02 through 2025-12-31 · 1760 one-day outcomes · 99% confidence.

| Model | Exceptions | Expected | Kupiec p | Independence p | Conditional coverage p |
| --- | ---: | ---: | ---: | ---: | ---: |
| historical | 29 | 17.60 | 0.01249 | 0.0009799 | 0.0001931 |
| sample_gaussian | 39 | 17.60 | 9.926e-06 | 0.01067 | 2.211e-06 |
| ewma_gaussian | 45 | 17.60 | 4.057e-08 | 0.03106 | 2.815e-08 |

P-values use asymptotic likelihood-ratio reference distributions. They can be unreliable with sparse exceptions. Non-rejection is not evidence of a valid model. Expected-shortfall forecasts are reported, but no formal ES backtest is implemented.

## Latest one-day snapshot

| Estimator | VaR | Expected shortfall |
| --- | ---: | ---: |
| sample | 2.494% | 2.857% |
| diagonal_shrinkage | 2.289% | 2.622% |
| ewma | 1.307% | 1.497% |
| historical | 3.270% | 4.718% |

## Limits

- Current-vintage historical returns cannot establish point-in-time or live model quality.
- Linear asset exposures only; nonlinear products, funding, liquidity and execution costs are not modeled.
- Gaussian tails are an assumption; historical tails are limited to observed window mass.
- 99% tails in a 252-day window have only 2.52 effective observations.
- VaR coverage diagnostics do not validate expected shortfall and may have low power with rare exceptions.
- No model was selected or tuned based on evaluation-period coverage; all three prespecified models are reported.

See `evaluation.json` for policy, source identity, exposures, transition counts, attribution and hypothetical stress scenarios.
