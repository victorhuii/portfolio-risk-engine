# Portfolio Risk Engine

**Repository:** https://github.com/victorhuii/portfolio-risk-engine  
**Role:** Original numerical risk calculations, causal forecast evaluation, and independent validation.  
**Stack:** Python, NumPy, GitHub Actions. CLI first, no paid services.

## Website description

A portfolio risk engine that calculates and explains one-day loss estimates, then tests forecasts against later outcomes. It combines exact fractional-tail expected shortfall, covariance models, component risk attribution, hypothetical stresses, and rolling VaR diagnostics. The historical study documents model failures rather than presenting risk estimates as guarantees.

![Observed exceptions and risk attribution](assets/risk-evidence.png)

[Scalable image for your portfolio](assets/risk-evidence.svg). This figure shows measured outputs, not an interface mockup.

## Engineering substance

- Historical ES integrates exactly the worst probability mass, including fractional observations and symmetric allocation across ties; component ES reconciles to portfolio ES.
- Sample, fixed diagonal shrinkage and normalized EWMA covariance handle singular/zero-risk cases explicitly; invalid indefinite covariance is rejected.
- Gaussian loss estimates and Euler volatility attribution support signed linear exposures, checked with simulation and finite-difference references.
- Causal rolling forecasts exclude the outcome from training. Likelihood-ratio coverage and independence diagnostics handle zero hits and unobserved transition states honestly.
- Sixteen automated tests cover numerical references, future-data perturbations, malformed inputs, tied losses, and the complete offline CLI workflow.

## Measured study

The evaluation plan and implementation were committed before examining these results. Fixed equal exposures to ten French industry research portfolios were evaluated over 1,760 daily outcomes from January 2019 through December 2025. Each model used only the prior 252 observations. Confidence was 99%; Gaussian mean was zero and EWMA decay was .94.

There were 17.6 expected exceptions. Historical simulation had 29, sample Gaussian 39, and EWMA Gaussian 45. Each model's coverage and combined conditional-coverage diagnostics rejected at the conventional 5% asymptotic threshold on these observations. These are descriptive historical model failures, not a forecast of future performance or a universal model ranking. Sparse-tail asymptotic inference remains limited.

The latest historical ES was 4.718% of NAV, based on only 2.52 effective tail observations. This illustrates the difference between a precise algorithm and an uncertain estimate. Expected-shortfall forecasts are not formally backtested in this release.

## Resume bullets

- Built a portfolio risk engine with exact fractional-tail expected shortfall, signed component attribution, three covariance estimators, and causal one-day risk forecasts.
- Validated numerical outputs against independent covariance, simulation, integration, and finite-difference references; evaluated 1,760 historical outcomes with explicit coverage and independence diagnostics.

## Demo

```sh
python -m riskengine demo --output runtime/demo
python -m riskengine study --csv returns.csv --output runtime/study
```

Use fractional arithmetic returns and signed NAV exposures. The demo is fictional. Official-source historical inputs are local and not redistributed; the published study includes aggregate outputs and source hashes.

## Limits and attribution

Original MIT-licensed code. The [French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) retains ownership of its data; research baskets are current-vintage and not directly investable. The project does not model liquidity, nonlinear derivatives, funding, execution, regulatory capital, or live trading. Equal exposures represent hypothetical daily reset positions without costs, not a claimed investment product.

Read [method conventions](METHOD.md), [full results](RESULTS.md), [aggregate evidence](evaluation.json), and [source archive provenance](source-provenance.json). An intentionally fixed shrinkage coefficient is not presented as an estimated Ledoit–Wolf method.
