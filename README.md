# Portfolio Risk Engine

<!-- project-navigation:start -->
[Architecture](docs/ARCHITECTURE.md) · [Design choices](docs/DECISIONS.md) · [Portfolio](docs/PORTFOLIO.md) · [Demo and deployment](docs/DEPLOYMENT.md) · [Recorded demo](https://portfolio-risk-engine-a7b.pages.dev)
<!-- project-navigation:end -->

A local quantitative risk library and forecast audit. It computes one-day portfolio loss measures, attributes risk to exposures, and evaluates causal forecasts against later outcomes. No dashboard, broker connection, API key, or paid service is needed.

## Run

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m riskengine demo --output runtime/demo
```

Python 3.12+ and NumPy. The demo is deterministic, explicitly fictional data with volatility regimes. Analyze your own CSV:

```sh
python -m riskengine study --csv returns.csv --start 2019-01-01 --end 2025-12-31 --output runtime/study
```

CSV columns: `date,asset_a,asset_b,...`, strictly increasing ISO dates, finite fractional arithmetic returns (`.01` means 1%). Optional `RF` is parsed for validity and ignored; this is a loss-risk study, not an excess-return strategy. No missing-data fill. Equal exposures are the default; supply `--weights 0.6,0.4` or signed fractional NAV exposures in asset-column order. Gross exposure is bounded at 10.

Output: aggregate `evaluation.json`, readable `RESULTS.md`, and a complete local `forecast-audit.json`. User-provided source labels are recorded assertions, not independently authenticated provenance. Files stay local under ignored `runtime/`.

## What is implemented

- Sample covariance; explicitly fixed 20% diagonal shrinkage; and normalized, weighted-mean EWMA with decay .94 and effective-weight degrees-of-freedom correction. The shrinkage method is **not** a fitted Ledoit–Wolf estimator.
- Gaussian VaR/ES with zero assumed mean by default, PSD validation, Euler volatility contributions, and clear singular/zero-risk behavior.
- Historical VaR using the left-inverse empirical CDF. Historical ES integrates exactly the worst `(1-confidence)` probability mass; fractional boundary observations and ties receive explicit weights. Component ES reconciles to total ES.
- Strictly causal, rolling one-day forecasts for historical, sample Gaussian and EWMA Gaussian models; Kupiec coverage, Christoffersen independence and conditional coverage diagnostics, with undefined sparse-state cases represented as null.
- Named hypothetical asset shocks and signed exposure contributions. No nonlinear instrument or regulatory capital claims.

See [scope and fixed evaluation plan](PROJECT_SCOPE.md), [method conventions](docs/METHOD.md), and [portfolio notes](docs/PORTFOLIO.md).

## Historical evidence

All three prespecified models underestimated exception frequency in the fixed 2019–2025 evaluation. At 99% confidence there were 17.6 expected exceptions: historical simulation had 29, sample Gaussian 39, and EWMA Gaussian 45. These findings are published without retuning. [Results and limits](docs/RESULTS.md).

![Risk evidence](docs/assets/risk-evidence.png)

## Validation

Sixteen tests compare covariance to NumPy's independent estimators, Euler attribution to finite differences, Gaussian tails to a seeded simulation, empirical ES to quantile integration, and coverage likelihoods to hand-calculated references. They also check future-outcome perturbations, ties, singular matrices, malformed inputs and the complete offline CLI workflow.

## Sources and attribution

Original implementation, MIT licensed. Formula and methodological references:

- [MathWorks: VaR backtesting overview](https://www.mathworks.com/help/risk/overview-of-var-backtesting.html), including Kupiec/Christoffersen likelihood-ratio conventions.
- [MathWorks: Expected shortfall backtesting overview](https://www.mathworks.com/help/risk/overview-of-expected-shortfall-backtesting.html). This project does **not** implement a formal ES backtest; VaR exceptions do not validate ES.
- [Ledoit and Wolf (2004)](https://www.ledoit.net/Well-conditioned2004.pdf), context for covariance conditioning. This project uses a declared fixed diagonal shrinkage, not their estimated optimal shrinkage.

Historical research examples use [French ten-industry portfolios](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/det_10_ind_port.html) from the [data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html). Copyright remains with the provider; daily source data is not redistributed. Current-vintage industry research baskets are not point-in-time stock data or directly investable assets.
