# Engineering rules

Read PROJECT_SCOPE.md. Favor financial sign/timing correctness, numerical references, reproducible evidence and clear limits over frontend work.

- Loss is negative exposure-weighted fractional return. Signed VaR/ES are not floored at zero.
- Historical ES integrates the top (1-confidence) empirical loss mass, including fractional boundary observations; tied losses share tail weight symmetrically.
- Covariance inputs and dimensions must be finite and validated. No silent missing-data fill or negative-eigenvalue repair.
- Daily forecasts use observations strictly before their realized outcome. Fixed exposures describe hypothetical daily reset holdings without execution cost.
- Exceedance is strict loss > VaR; zero-transition boundary cases must return undefined independence inference rather than fake significance.
- No regulatory approval, formal ES backtest, prospective validation, live trading, paid API, or invented real data claims.
- Preserve provider attribution, keep raw data ignored, publish only aggregate/downsampled evidence.
- Run mathematical/causality/input checks and CLI workflow. Use simple lowercase feature commits and push after milestones.
