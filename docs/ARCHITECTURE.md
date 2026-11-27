# Architecture

Covariance estimates, exact empirical expected shortfall, risk attribution, and causal VaR forecast diagnostics.

## Data flow

```mermaid
flowchart TD
    n0["Strict dated fractional returns"]
    n1["Fixed signed exposure policy"]
    n2["Covariance and empirical tail estimators"]
    n3["Past-only one-step forecasts"]
    n4["Coverage diagnostics and component risk"]
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
```

## Source map

- [riskengine/data.py](../riskengine/data.py)
- [riskengine/core.py](../riskengine/core.py)
- [riskengine/backtests.py](../riskengine/backtests.py)
- [riskengine/study.py](../riskengine/study.py)

## Evidence and boundaries

Numerical references and historical coverage failures are reported together. Linear hypothetical exposures; no nonlinear instruments, funding, liquidity or formal ES backtest.

See [setup and recorded results](../README.md), [design choices](DECISIONS.md), and [portfolio notes](PORTFOLIO.md).
