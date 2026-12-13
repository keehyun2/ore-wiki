---
title: Pricing Models
sources: [summaries/products.md]
brief: "Option and derivative pricing models in ORE: Black, SABR, LGM, Hull-White, and more."
---

# Pricing Models

ORE provides appropriate pricing models for a wide variety of derivative products. This page summarizes the main pricing models supported in ORE and their key characteristics.

## Model Overview

ORE selects models based on product type and payoff characteristics:

| Model | Primary Use | Asset Classes |
|-------|-------------|---------------|
| **Black** | European options, caps/floors, swaptions | Rates, FX, Equity, Commodity |
| **Shifted Black** | Cases where lognormal assumptions do not hold (e.g., negative rates) | Rates, FX |
| **SABR** | Volatility smile modeling | Rates, FX, Inflation |
| **LGM (Linear Gauss Markov)** | Bermudan/American swaptions, callable bonds | Rates |
| **Hull-White** | Bermudan/American options | Rates |
| **Barone-Adesi Whaley** | American option approximation | FX, Equity |
| **Bachelier** | Options under a normal distribution assumption | Rates (negative rates) |
| **LTSR (Linear Terminal Swap Rate)** | Swaption pricing | Rates |
| **Brigo-Mercurio** | CMS spread options | Rates |

## Detailed Model Descriptions

### Black Model (p.297)

**Assumptions**: Lognormal distribution, constant volatility

**Key Characteristics**:
- Standard model for European options
- Applied to caps/floors, swaptions, FX options, and equity options
- Does not directly model volatility smile (uses a single volatility input)

**Applicable Products**:
- European swaptions
- Caps/floors
- European FX options
- European equity options

### SABR Model (Stochastic Alpha Beta Rho)

**Assumptions**: Stochastic volatility, lognormal/CEV backbone

**Key Parameters**:
- **Alpha**: ATM volatility level
- **Beta**: Elasticity parameter (0 to 1; 0.5 corresponds to CEV)
- **Rho**: Correlation between volatility and the underlying asset
- **Nu**: Volatility of volatility

**Advantages**:
- Captures volatility smile dynamics
- Maintains volatility consistency across strikes and maturities
- Well suited for fitting market volatility surfaces

**Applicable Products**:
- Cap/floor volatility surfaces
- Swaption volatility surfaces
- FX volatility surfaces
- Inflation caps/floors

### LGM Model (Linear Gauss Markov)

**Assumptions**: Linear Gaussian Markov process

**Key Characteristics**:
- One-factor linear short-rate model
- Admits analytical solutions for standard instruments
- Prices American and Bermudan options via tree or grid methods

**Key Parameters**:
- **Mean Reversion**: Speed of mean reversion
- **Volatility**: Model volatility
- **Calibration**: Calibrated to market swaption prices

**Applicable Products**:
- Bermudan swaptions
- American swaptions
- Callable bonds
- Callable swaps

### Hull-White Model

**Assumptions**: Extended Vasicek model (time-dependent parameters)

**Key Characteristics**:
- Mean-reverting stochastic process
- Time-dependent volatility and mean reversion
- Solved numerically via trees or finite-difference methods

**Applicable Products**:
- Bermudan options
- American options
- Callable bonds

### Barone-Adesi Whaley (BAW) Approximation

**Assumptions**: Lognormal distribution

**Key Characteristics**:
- Analytical approximation for American options
- Fast computation
- High approximation accuracy

**Applicable Products**:
- American FX options
- American equity options

### Bachelier Model

**Assumptions**: Normal distribution (allows negative interest rates)

**Key Characteristics**:
- Suitable for negative interest rate environments
- Normal distribution assumption

**Applicable Products**:
- Options in negative-rate environments
- Interest rate options (e.g., EUR markets)

### LTSR Model (Linear Terminal Swap Rate)

**Assumptions**: Linear model of the terminal swap rate

**Key Characteristics**:
- Specialized for swaption pricing
- Similar to Brigo-Mercurio but with a simplified structure

**Applicable Products**:
- European swaptions

### Brigo-Mercurio Model (Bivariate Swap Rate)

**Assumptions**: Bivariate model of two swap rates

**Key Characteristics**:
- Designed for CMS spread option pricing
- Models the correlation between two swap rate indices

**Applicable Products**:
- CMS spread options

## Numerical Methods

Numerical methods used to implement pricing models:

| Method | Description | Primary Use |
|--------|-------------|-------------|
| **Analytical Formula** | Closed-form solution | European options, caps/floors |
| **Tree** | Binomial/trinomial trees | American/Bermudan options |
| **Finite Difference** | Numerical PDE solver | Complex options, barrier options |
| **Monte Carlo** | Path simulation | Complex and path-dependent derivatives |

## Model Selection Guide

```mermaid
graph TD
    A[Option Type] --> B{European?}
    B -->|Yes| C{Volatility Smile?}
    B -->|No| D{American?}
    C -->|Yes| E[SABR]
    C -->|No| F[Black]
    D -->|Yes| G{Asset Class?}
    D -->|No| H[LGM/Hull-White]
    G -->|FX/Equity| I[BAW]
    G -->|Rates| H
```

## Configuration

Pricing engines are configured in `pricingengine.xml`:

```xml
<Product productType="Swaption">
  <Model>LGM</Model>
  <ModelParameters>
    <Lambda>0.01</Lambda>
    <Volatility>0.01</Volatility>
  </ModelParameters>
  <EngineParameters>
    <TimeSteps>100</TimeSteps>
    <Grid>301</Grid>
  </EngineParameters>
</Product>
```

## Related Concepts

- [[concepts/curve-building]] — Building curves used as model inputs
- [[summaries/products]] — Product-specific model applications
- [[concepts/monte-carlo-simulation]] — Monte Carlo simulation methodology
- [[summaries/userguide]] — Pricing engine configuration

## Calibration

Model parameters are calibrated to market data:

1. **Volatility Calibration**: Cap/floor and swaption market prices → SABR parameters
2. **LGM Calibration**: Swaption prices → Mean reversion and volatility
3. **Correlation Calibration**: Multi-asset instruments → Correlation matrix

## Performance Considerations

- **Analytical Models**: Fastest (Black, BAW)
- **Tree / Finite Difference**: Moderate speed (LGM, Hull-White)
- **Monte Carlo**: Slowest, but most flexible
