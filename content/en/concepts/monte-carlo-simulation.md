---
title: Monte Carlo Simulation
sources: [summaries/userguide.md]
brief: Monte Carlo simulation in ORE for risk analytics, exposure, and XVA.
---

# Monte Carlo Simulation in ORE

ORE uses Monte Carlo simulation as its core engine for portfolio valuation, exposure projection, XVA calculation, and market risk analytics. The simulation framework is documented in detail in [[summaries/userguide]].

## Simulation Components

Monte Carlo simulation is configured in `simulation.xml` and consists of three main blocks:

### Parameters
- **Grid**: Simulation time grid (e.g., 1M, 3M, 6M, 1Y, ...)
- **TimeStepsPerYear**: Minimum number of time steps per year for discretizing stochastic processes
- **Calendar**: Calendar used for date adjustments
- **DayCounter**: Day-count convention for date-to-time conversion
- **Sequence**: Random number generator type (`SobolBrownianBridge`, `Sobol`, `PseudoRandom`, etc.)
- **Seed**: Random number seed
- **Samples**: Number of Monte Carlo paths (default: 1,000)
- **Ordering**: Variate ordering (`Steps`, `Paths`, `Sobol`, etc.)
- **DirectionIntegers**: Direction integers for Sobol generators
- **CloseOutLag / MporMode**: Margin Period of Risk (MPoR) settings (`StickyDate` or `ActualDate`)

### CrossAssetModel
Model configuration:
- **LGM (Linear Gauss Markov)**: Interest rate model for each currency
- **FX**: Exchange rate model relative to the base currency (`CrossCcyLGM`)
- **Equity**: Equity model (`CrossAssetLGM`)
- **Inflation**: Inflation model (`DodgsonKainth` or `JarrowYildirim`)
- **Commodity**: Commodity model (`CommoditySchwartz`)
- **Correlation**: Instantaneous correlations between risk factors

### Market
Transforms simulated risk factors into yield curves and volatility surfaces. Key settings include:
- **Currencies**: Specifies all currencies included in the model and portfolio
- **Volatility Simulation**: ATM-only (preserving the full smile) or full-surface/smile simulation
- **Smile Dynamics**: `StickyStrike`, `StickyMoneyness`, `StickySABR`
- **CurveAlgebra**: Defines linked curves such as spread operations
- **Day-count, interpolation, and extrapolation conventions**

## Simulation Types and Usage

### Classic Simulation vs. American Monte Carlo (AMC)
- **Classic Simulation**: Computes the NPV of every trade at every future grid date to build an NPV cube.
- **AMC**: Generates exposures for early-exercisable products (such as Bermudan swaptions and multi-leg options) using regression-based conditional expectation estimates.

When using AMC, setting LGM mean reversion to 0 and using higher-order regression polynomials helps align AMC results with classic simulation. Related concept: [[glossary#amc-american-monte-carlo|AMC]]

### Measure Selection
Peak exposure (PFE) depends on the choice of simulation measure (LGM, Bank Account, T-Forward), whereas Expected Positive Exposure (EPE) is measure-independent. For long-dated simulations (e.g., 50-year swaps), applying a shift transformation (T-Forward measure) improves numerical stability.

### Scenario Generation
The `scenarioGeneration` analytic exports the underlying scenarios of the simulation market and computes distribution statistics. Related concept: [[glossary#scenario-generation|Scenario Generation]]

## Performance Optimization

ORE supports the following techniques to accelerate simulation workloads:
- **Multithreading**: Parallel exposure simulation via the `nThreads` parameter
- **AAD (Algorithmic Differentiation)**: Accelerates sensitivity computation (e.g., CVA sensitivities reduced from 48 seconds with bump-and-revalue to 2 seconds with AAD)
- **GPU Parallelization**: Under active development to provide further acceleration alongside AAD

Related concepts: [[glossary#sensitivity-analysis|Sensitivity Analysis]], [[glossary#xva-x-value-adjustment|XVA]]

## Key Applications

Monte Carlo simulation serves as the foundation for:
- **Exposure Calculation**: EPE, ENE, PFE, and Basel exposure metrics
- **Valuation Adjustments (XVA)**: CVA, DVA, FVA, COLVA, MVA, and KVA
- **Dynamic Initial Margin (DIM) and Dynamic SIMM**: Generating sensitivities within AMC simulations
- **Credit Portfolio Modeling**: Integrating credit default, rating migrations, and derivative P&L

## Conclusion

ORE's Monte Carlo simulation framework is a comprehensive risk analytics engine combining flexibility and performance. It supports multiple asset classes, models, and market configurations, while leveraging AMC, AAD, and GPU acceleration for scalability and accuracy.
