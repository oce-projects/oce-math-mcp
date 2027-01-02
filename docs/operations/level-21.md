# Level 21: finance: loans, bonds, options, cost of capital, appraisal

[All the levels](README.md). Generated page.

## `finance`

### `loan_schedule`

Loan or mortgage: monthly payment, instalment, interest, amortization schedule.

In short: principal, rate, years, periods_per_year (12), method french, italian or bullet, fees (APR)

Keys: fees, method (french|italian|bullet), periods_per_year, principal, rate, years

```json
{"operation": "loan_schedule", "params": {"principal": 1000, "rate": 0.04, "years": 2, "periods_per_year": 4, "method": "bullet"}}
```

### `bond`

Bond price, yield, duration.

In short: face, coupon_rate, years, frequency (2), yield_rate or price (duration, convexity)

Keys: coupon_rate, face, frequency, price, years, yield_rate

```json
{"operation": "bond", "params": {"face": 1000, "coupon_rate": 0.06, "years": 7, "frequency": 2, "yield_rate": 0.07201}}
```

### `cost_of_capital`

Cost of capital, WACC, CAPM.

In short: rf, beta or beta_unlevered, market_return or market_premium, equity, debt, cost_of_debt, tax_rate

Keys: beta, beta_unlevered, cost_of_debt, debt, equity, market_premium, market_return, rf, tax_rate

```json
{"operation": "cost_of_capital", "params": {"rf": 0.03, "beta": 1.2, "market_return": 0.08, "equity": 600, "debt": 400, "cost_of_debt": 0.05, "tax_rate": 0.25}}
```

### `black_scholes`

Option price, Black-Scholes, greeks.

In short: spot, strike, time (years), rate, dividend_yield, kind call or put, volatility or price (implied volatility)

Keys: dividend_yield, kind (call|put), price, rate, spot, strike, time, volatility

```json
{"operation": "black_scholes", "params": {"spot": 100, "strike": 95, "time": 1, "rate": 0.05, "volatility": 0.3, "dividend_yield": 0.02, "kind": "put"}}
```

### `depreciation`

Depreciation of an asset by year.

In short: cost, salvage, life, method straight_line, declining_balance (factor) or sum_of_years

Keys: cost, factor, life, method (straight_line|declining_balance|sum_of_years), salvage

```json
{"operation": "depreciation", "params": {"cost": 10000, "salvage": 0, "life": 10, "method": "declining_balance", "factor": 1.5}}
```

### `break_even`

Break-even point, units to sell to cover the costs.

In short: fixed_costs, price, variable_cost, target_profit, expected_units

Keys: expected_units, fixed_costs, price, target_profit, variable_cost

```json
{"operation": "break_even", "params": {"fixed_costs": 50000, "price": 25, "variable_cost": 15, "target_profit": 10000, "expected_units": 8000}}
```

### `investment_appraisal`

Investment: NPV, IRR, payback from cash flows.

In short: cash_flows from period 0, rate, reinvestment_rate

Keys: cash_flows, rate, reinvestment_rate

```json
{"operation": "investment_appraisal", "params": {"cash_flows": [-100000, 10000, 10000, 10000, 10000, 10000, 10000, 10000, 10000, 10000, 10000, 10000, 10000], "rate": 0.1}}
```

### `rates_annuities`

Interest rates, annuity, future value of savings, compound interest.

In short: mode convert, real_rate, annuity or perpetuity. One-line pmt, npv, irr: math_eval

Keys: due, growth, inflation, mode (convert|real_rate|annuity|perpetuity), payment, periods, periods_per_year, rate, to (effective|nominal)

```json
{"operation": "rates_annuities", "params": {"mode": "annuity", "payment": 100, "rate": 0.05, "periods": 10, "growth": 0.02}}
```

### `portfolio_risk`

Portfolio return, volatility, Sharpe, value at risk.

In short: weights or optimise least_risk or best_ratio, returns, volatilities, correlations or history, value, confidence, days: risk, value at risk

Keys: confidence, correlations, days, history, optimise (none|least_risk|best_ratio), returns, risk_free, value, volatilities, weights

```json
{"operation": "portfolio_risk", "params": {"weights": [0.6, 0.4], "returns": [0.07, 0.03], "volatilities": [0.16, 0.06], "correlations": [[1, 0.1], [0.1, 1]], "value": 50000, "days": 21}}
```

### `scenario_simulation`

Monte Carlo simulation of a business scenario.

In short: start, mean_return, volatility, years, contribution or withdrawal, target, inflation, seed: range of results

Keys: contribution, inflation, mean_return, paths, seed, start, target, volatility, withdrawal, years

```json
{"operation": "scenario_simulation", "params": {"start": 10000, "mean_return": 0.05, "volatility": 0.12, "years": 20, "contribution": 3600, "target": 100000, "inflation": 0.02}}
```

### `property_return`

Return of a rented property, yield, cash flow.

In short: price, purchase_costs, works, yearly_rent, vacancy, yearly_costs, tax_rate, loan, loan_rate, loan_years, years, growth, income; comparables [[price, m2, factor], ...]

Keys: comparables, growth, income, loan, loan_rate, loan_years, price, purchase_costs, sale_costs, tax_rate, vacancy, works, yearly_costs, yearly_rent, years

```json
{"operation": "property_return", "params": {"price": 150000, "purchase_costs": 12000, "yearly_rent": 8400, "vacancy": 0.05, "yearly_costs": 1500, "tax_rate": 0.21, "loan": 100000, "loan_rate": 0.035, "loan_years": 20, "years": 10, "growth": 0.01, "income": 2600, "comparables": [[210000, 95, 1], [185000, 80, 0.95]]}}
```

### `company_value`

Value of a company, discounted cash flow.

In short: cash_flows, wacc, terminal_growth or exit_multiple with last_ebitda, net_debt, shares; or receipts, payments, cash_start

Keys: cash_flows, cash_start, exit_multiple, last_ebitda, net_debt, payments, receipts, shares, terminal_growth, wacc

```json
{"operation": "company_value", "params": {"cash_flows": [90000, 95000, 100000], "wacc": 0.09, "net_debt": 200000, "shares": 10000}}
```
