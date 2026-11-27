# Risk conventions

Let R be an observation-by-asset matrix of fractional arithmetic returns and w be signed exposures expressed as fractions of initial NAV. Loss L = −Rw. These are linear one-day exposure calculations. Long and short positions are allowed, cash is implicit, and neither funding nor trading costs are included.

## Covariance

Sample covariance uses a fitted sample mean and denominator N−1. Fixed diagonal shrinkage is .8S + .2diag(S); its .2 coefficient is declared, not estimated or tuned. It reduces off-diagonal sample correlations but cannot make a zero-variance asset positive variance.

EWMA weights are proportional to .94^(N−1−i), normalized to sum to one over the finite trailing window. The covariance centers on the weighted mean and divides by `1−sum(weight²)`. This is a finite-window weighted sample estimator, not an uncentered RiskMetrics recursion.

Inputs must be symmetric and positive semidefinite within a documented relative numerical tolerance (1e−10 times covariance scale). A tiny negative portfolio variance within numerical tolerance is treated as zero; substantial negative eigenvalues are rejected. Singular covariance is accepted, with an undefined condition number represented as null. No inverse covariance is required.

Portfolio volatility σ = sqrt(w′Σw). Euler contribution for asset i is w_i(Σw)_i/σ, with zero contributions at numerically zero volatility. Contributions can be negative when a position hedges portfolio risk. Gaussian VaR = −μ + z_ασ and ES = −μ + σφ(z_α)/(1−α). The study fixes μ=0; it does not forecast expected returns.

## Empirical VaR and ES

For N losses sorted in ascending order, VaR is the observation at ceil(αN), using one-based indexing. Signed risk measures are not floored at zero, so an always-profitable historical sample can have negative VaR and ES.

ES is the integral of the empirical quantile from α to 1 divided by 1−α. Define worst-tail mass M=N(1−α). Include whole observations strictly worse than the tail boundary and the fractional remaining mass at the boundary. When several observations have the same boundary loss, share this mass equally among them. Each asset's loss contribution is integrated over those same tail weights. Component ES sums to portfolio ES and does not depend on the order of tied observations.

This is different from averaging only observations strictly exceeding VaR. At 99% confidence and 252 observations, there are 2.52 effective tail observations. The fractional third loss matters, and tail estimates are intrinsically noisy.

## Forecast timing and evaluation

For an outcome at observation t, all estimates use R[t−252:t], excluding the outcome. The same fixed exposures are used in each daily observation; they describe hypothetical daily reset holdings without execution costs. This is a forecast audit rather than a compounded investment backtest.

A hit is strictly L_t > VaR_t. Kupiec tests unconditional coverage against probability 1−α. Christoffersen compares a common hit probability with a two-state first-order Markov alternative, conditional on the first hit state. Its transition table excludes the initial observation; Kupiec uses all evaluated observations. Conditional coverage adds the two statistics.

Chi-square reference distributions have one degree of freedom for coverage/independence and two for combined coverage. Boundary likelihoods use 0log(0)=0. If either previous-state class is unobserved, independence/combined inference is undefined. Sparse transitions can make even defined asymptotic p-values unreliable. A large p-value does not validate a risk model. ES is computed, but **no formal ES forecast backtest** is claimed.

Quantile loss is the mean pinball loss at α; lower values indicate better quantile forecasts on these observations, without model-selection or prospective-performance claims. All prespecified models are published.

## Stress

Named scenarios specify hypothetical fractional asset returns; unspecified assets receive zero shock. Portfolio return is the sum of signed exposure times shock. These are transparent what-if calculations, not historical calibrated probabilities, margin rules, liquidation models or worst possible losses.
