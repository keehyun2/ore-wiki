---
title: ore-wiki
---

# Knowledge Base Index

## Glossary
- [[glossary]] — Technical terminology from ORE financial engineering documentation (Curve Building, Risk Analytics, Pricing Models, Bond Valuation, XVA, Monte Carlo, Market Data)

## Documents
- [[summaries/userguide]] (pageindex) — The ORE User Guide dated 30 January 2026 provides a comprehensive overview of the Open Source Risk Engine, detailing its data flow, building process, over 80 examples across multiple risk analytics (XVA, SIMM, AMC, credit risk, performance), and full parameterisation including market data, conventions, and simulation configuration.

## Concepts
- [[concepts/market-risk-analytics]] — Market risk analytics in ORE: sensitivity analysis, VaR, stress testing, and P&L explain
- [[concepts/xva-valuation-adjustments]] — XVA valuation adjustments for derivatives, including CVA, DVA, FVA, COLVA, and MVA
- [[concepts/monte-carlo-simulation]] — Monte Carlo simulation in ORE for risk analytics, exposure, and XVA
- [[concepts/curve-building]] — Methods for building yield curves, default curves, and FX/inflation/equity curves
- [[concepts/pricing-models]] — Pricing models including Black, SABR, LGM, and Hull-White
- [[concepts/trade-components]] — Reusable XML components used for defining financial products
- [[concepts/scripted-trades]] — Custom payoff products built with the scripting framework

## Explorations
- [[explorations/fixing-history-vnibor-allow-values]] — Registering VNIBOR fixing history: using a Generic Index
- [[explorations/sources-userguide-json-162-177-yeild-curve]] — Summary of ORE Yield Curves (`curveconfig.xml`): pages 162–177
- [[explorations/bond-valuation-methods]] — Bond valuation methods: DCF, yield curve construction, and product-specific valuation approaches
- [[explorations/vnd-bond-market-data-requirements]] — Market data requirements for VND bond valuation: yield curves, credit curves, FX curves, volatilities, and fixings
- [[explorations/creditcurveid-bond-valuation]] — `CreditCurveId` and credit risk valuation: risk-free vs. credit-inclusive valuation, and Yield Plus Default curves
- [[explorations/fixed-vs-floating-rate-bond-curves]] — Differences between fixed-rate and floating-rate government bond valuation: fixed-rate requires only a discount curve, while floating-rate requires both a discount curve and an index projection curve
