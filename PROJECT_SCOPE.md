# Portfolio Risk Engine

An original, CLI-first quantitative risk project. Deliver a numerically checked risk library and reproducible forecast audit rather than another trading dashboard.

## Release scope

- Strict dated fractional-return CSV inputs, aligned fixed portfolio exposures, deterministic synthetic demonstration, explicit source metadata and input hashes.
- Sample, fixed diagonal shrinkage, and normalized EWMA covariance; PSD checks and degenerate-case behavior.
- One-day historical VaR and exact fractional-tail expected shortfall; component ES that reconciles to portfolio ES, including ties at the boundary.
- Gaussian VaR/ES and Euler volatility contributions; arbitrary signed exposures with explicit gross exposure, no unsupported nonlinear products.
- Causal rolling one-day risk forecasts using data strictly before the outcome; Kupiec coverage and Christoffersen independence/conditional coverage diagnostics with boundary handling.
- Named hypothetical asset shocks, deterministic local JSON/Markdown evidence, cross-estimator comparisons, documented assumptions and independent numerical tests.

Not a regulatory capital implementation, trading service, optimizer, options-pricing system, or evidence of future loss bounds. Historical observed shocks are research scenarios, not predictions. No paid API or live execution.

## Fixed evaluation plan

Use 252 trailing daily observations, 99% confidence, 20% diagonal covariance shrinkage, EWMA decay .94, and fixed 10% exposures to each of ten industries. Evaluate daily forecasts during 2019–2025 using current-vintage French industry returns from Walk-Forward Lab's separately verified local panel. Publish all three prespecified forecast models (historical, sample Gaussian, EWMA Gaussian) without selecting a winner. Gaussian mean is zero by policy. Record exact identities and source limitations. Data/results may reject these models; do not tune to improve rejection rates.
