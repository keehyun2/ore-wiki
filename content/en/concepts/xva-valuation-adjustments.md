---
title: XVA Valuation Adjustments
sources: [summaries/userguide.md]
brief: XVA covers derivative valuation adjustments including CVA, DVA, FVA, COLVA, and MVA.
---

# XVA Valuation Adjustments

**XVA** (X-Value Adjustment) refers to the family of valuation adjustments applied to the fair value of OTC derivative portfolios. ORE computes these adjustments via Monte Carlo simulation, covering Credit Valuation Adjustment (CVA), Debit Valuation Adjustment (DVA), Funding Valuation Adjustment (FVA), Collateral Valuation Adjustment (COLVA), and Margin Valuation Adjustment (MVA), among others.

## Key XVA Components

- **CVA (Credit Valuation Adjustment)**: Adjusts valuation for counterparty credit risk, reflecting expected losses if the counterparty defaults.
- **DVA (Debit Valuation Adjustment)**: Adjusts valuation for own credit risk, reflecting the benefit from own default.
- **FVA (Funding Valuation Adjustment)**: Accounts for the cost or benefit of funding uncollateralized exposures.
- **COLVA (Collateral Valuation Adjustment)**: Captures the cost or benefit arising from Credit Support Annex (CSA) collateral agreements.
- **MVA (Margin Valuation Adjustment)**: Reflects the cost of posting initial margin.
- **KVA (Capital Valuation Adjustment)**: Accounts for the cost of holding regulatory capital.

## XVA Workflow in ORE

ORE computes XVA in three main stages:

1. **NPV Cube Generation**: Runs a Monte Carlo simulation to evaluate the NPV of all trades across future simulation dates and scenarios.
2. **Netting-Set Aggregation and Collateral Modeling**: Models collateral balances according to CSA terms (thresholds, minimum transfer amounts, MPoR, etc.) and computes net exposures.
3. **XVA Calculation**: Combines aggregated exposures with credit curves, funding curves, and collateral parameters to compute each valuation adjustment.

ORE can reuse a pre-generated NPV cube to evaluate multiple XVA scenarios without regenerating the cube.

## XVA Risk Analytics

ORE also supports measuring the risk of XVA itself:

- **XVA Stress Testing**: Measures changes in XVA under market stress scenarios.
- **XVA P&L Explain**: Attributes changes in XVA between two valuation dates to underlying market moves.
- **XVA Sensitivities**: Computes XVA sensitivities to market risk factors using bump-and-revalue.
- **CVA Capital**: Calculates SA-CVA and BA-CVA regulatory capital charges.

## Related Concepts

- Exposure Simulation — The exposure simulation foundation underlying XVA calculations
- [[glossary#mva-margin-valuation-adjustment|Initial Margin]] — Initial margin concepts related to MVA
- [[glossary#colva-collateral-valuation-adjustment|Collateral]] — Collateral modeling and CSA terms
- [[glossary#amc-american-monte-carlo|AMC]] — Using American Monte Carlo for XVA calculations
- [[summaries/userguide]] — Detailed summary of the ORE User Guide

## Performance Optimization

ORE supports Algorithmic Differentiation (AAD) and GPU parallelization to accelerate XVA sensitivity calculations. In a single-swap CVA sensitivity benchmark, AAD reduced runtime from 48 seconds (bump-and-revalue) to 2 seconds.
