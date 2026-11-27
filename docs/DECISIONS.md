# Design choices

Portfolio Risk Engine — implementation rationale and tradeoffs.

| Choice | Why it fits this project | Cost or boundary |
| --- | --- | --- |
| Fractional empirical tail integration | Include exactly the worst probability mass and share tied boundary mass consistently. | Small samples still provide very few effective tail observations. |
| Declared covariance estimators | Compare sample, fixed diagonal shrinkage and normalized EWMA under explicit conventions. | Fixed shrinkage is not an estimated Ledoit-Wolf coefficient. |
| Strictly past forecast windows | Score only after a risk forecast has been formed. | VaR diagnostics do not validate expected shortfall or certify regulatory capital. |

## Evidence and scope

Numerical references and historical coverage failures are reported together. Linear hypothetical exposures; no nonlinear instruments, funding, liquidity or formal ES backtest.

Ownership: **Original implementation**. Attribution and source notices remain in the [README](../README.md).

See [architecture](ARCHITECTURE.md) and [portfolio notes](PORTFOLIO.md) for implementation details and existing evidence. This documentation update does not add a new benchmark or training run.
