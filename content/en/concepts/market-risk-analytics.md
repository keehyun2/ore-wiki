---
title: Market Risk Analytics
sources: [summaries/userguide.md]
brief: "Market risk analytics in ORE: sensitivities, VaR, stress testing, and P&L explain."
---

# Market Risk Analytics

ORE's market risk analytics module provides a comprehensive set of tools for quantifying portfolio exposure to changes in market risk factors. Detailed in the "Market Risk" section of [[summaries/userguide]], it covers the core analytical workflows used daily by risk management practitioners at financial institutions.

## Core Capabilities

ORE supports the following market risk analytics:

### Sensitivity Analysis
- **First- and Second-Order Derivatives**: Computes delta, vega, gamma, and cross-gamma across a wide range of market data, including discount curves, index curves, FX spot/volatility, swaption vega, credit curves, equities, and inflation.
- **Par Domain Conversion**: Uses a Jacobian transformation to convert zero-rate sensitivities into par sensitivities such as swap rate sensitivities. ([[glossary#par-domain-conversion|Par Sensitivity]])
- **Pricing with Smile**: Supports both ATM-only and full-surface market configurations to compute sensitivities that capture option volatility smile effects.

### Parametric VaR
- Computes Delta-Gamma Normal VaR using sensitivities (delta, gamma, cross-gamma) and an external covariance matrix as inputs.
- Breaks down results by portfolio, risk class, and risk type.
- Supports 95% and 99% quantiles, with an option for Monte Carlo VaR as well.

### Correlation Analysis
- Computes correlations between risk factors based on an external scenario matrix.

### Stress Testing
- **Raw Domain**: Applies predefined scenarios (e.g., parallel rate shifts, curve twists) to the portfolio and outputs base NPV, shifted NPV, and NPV differences.
- **Par Domain**: An extended framework that applies rate shifts directly in the par-rate domain without manually modifying input market data.
- **Stressed Sensitivity Analysis**: Recomputes sensitivities under stress scenarios via the `SENSITIVITY_STRESS` analytic type.

### Historical Simulation VaR
- Computes VaR using externally supplied historical market scenarios.
- Supports configurable output formats, trade- and portfolio-level granularity, risk-factor breakdowns, quantiles, observation periods, and MPOR settings.

### P&L and P&L Explain
- Computes single-period P&L and decomposes it into contributions from sensitivities and market moves.
- Uses a par-sensitivity-based explainer to present results more intuitively.

## Configuration Files

Market risk analytics are configured through the following XML files:

- **`ore.xml`**: Enables analytic types and specifies parameters (e.g., `sensitivity`, `parametricVar`, `stress`)
- **`sensitivity.xml`**: Defines target market components, shift types (absolute/relative), shift sizes, shift schemes (forward/backward/central), and par-domain conversion settings
- **`stressconfig.xml`**: Defines market-component shifts for each individual stress scenario

## Examples (Examples Section)

The ORE User Guide includes the following market risk examples:

- **Sensitivity Analysis Example**: First- and second-order sensitivity analysis on a portfolio of swaps, FX options, swaptions, caps/floors, bonds, equities, inflation swaps, and CDS
- **Pricing with Smile Example**: Compares ATM-only vs. full-surface configurations for a portfolio of equity call options, receiver swaptions, and FX call options
- **Parametric VaR Example**: Delta-Gamma Normal VaR calculation using sensitivity outputs and an external covariance matrix
- **Stress Testing Example**: Applies `parallel_rates` and `twist` scenarios
- **Historical Simulation VaR Example**: VaR calculation based on an external scenario file
- **P&L Explain Example**: P&L attribution breakdown for a portfolio of two single-leg swaps

## Related Concepts

- [[glossary#var-value-at-risk|VaR]] (Parametric VaR, Historical Simulation VaR)
- [[glossary#sensitivity-analysis|Sensitivity Analysis]] (Sensitivity calculation methods)
- [[glossary#stress-testing|Stress Testing]] (Stress scenario configuration)
- [[glossary#pl-explain|P&L Explain]] (P&L attribution analysis)
- ORE Configuration (XML-based configuration system)

## Practical Value

By unifying sensitivities, VaR, stress testing, and P&L explain within a single framework, ORE's market risk analytics enable risk managers to evaluate diverse portfolio risks using a consistent methodology. Advanced capabilities such as par-domain conversion and stressed sensitivity analysis are particularly valuable for regulatory reporting and risk-limit monitoring.
