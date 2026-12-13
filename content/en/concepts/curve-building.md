---
title: Curve Building
sources: [summaries/products.md]
brief: How to build term structures in ORE, including yield curves, default curves, and FX, inflation, and equity curves.
---

# Curve Building

ORE builds the various **term structures** required for portfolio pricing via `curveconfig.xml`. This page explains the concepts behind curve building and how it is implemented in ORE.

## Curve Types

ORE supports the following curve types:

| Curve Type | Description | Primary Use |
|------------|-------------|-------------|
| **Yield Curves** | Term structures of discount factors and zero rates | Pricing bonds, swaps, and other interest rate derivatives |
| **FX Curves** | Term structures of spot and forward exchange rates | Pricing FX derivatives |
| **Inflation Curves** | Term structures of CPI and YoY inflation indices | Pricing inflation derivatives |
| **Equity Curves** | Term structures of equity prices and dividend yields | Pricing equity derivatives |
| **Default Curves** | Term structures of hazard rates and recovery rates | Pricing CDS and credit derivatives |
| **Commodity Curves** | Term structures of forward/futures prices | Pricing commodity derivatives |
| **Volatility Structures** | Volatility surfaces for each asset class | Pricing options |

## Yield Curve Building (p.631-634)

### Bootstrapping Methodology

Yield curves are constructed by bootstrapping zero rates from the market prices of liquid instruments:

1. **Input Instruments**: Deposits, FRAs, Futures, Swaps, OIS
2. **Zero Rate Estimation**: Implying zero rates from market quotes at each maturity pillar
3. **Interpolation**: Forming a continuous curve (`LogLinear`, `Linear`, `Cubic`, etc.)
4. **Extrapolation**: Extending the curve beyond the last pillar (`ContinuousForward`, `DiscreteForward`)

### Curve Segment Types

While covered in detail in [[explorations/sources-userguide-json-162-177-yeild-curve]], the main segment types are:

| Segment | Description | Key Parameters |
|---------|-------------|----------------|
| **Direct** | Directly specifies zero rates or discount factors | `Quotes`, `Conventions` |
| **Simple** | Standard instruments such as deposits, FRAs, futures, and swaps | `ProjectionCurve`, `PillarChoice` |
| **Average OIS** | Average OIS swaps | `CompositeQuote` (Rate + Spread) |
| **Tenor Basis** | Tenor basis swaps | `ProjectionCurveReceive`/`Pay` |
| **Cross Currency** | FX forwards and cross-currency basis swaps | `DiscountCurve`, `SpotRate` |
| **Zero Spread** | Spread over a reference curve | `ReferenceCurve` |
| **FittedBond** | Fitted to bond market prices | `IborIndexCurves`, `InterpolationMethod` |
| **Bond Yield Shifted** | Shifted based on bond YTM | `ReferenceCurve` |
| **Yield Plus Default** | Reference curve combined with default curves | `ReferenceCurve`, `DefaultCurves`, `Weights` |
| **Weighted Average** | Weighted sum of two curves | Weight parameters |

### Interpolation and Extrapolation

- **InterpolationVariable**: `Discount` (default), `Zero`, `Forward`
- **InterpolationMethod**: `LogLinear` (default), `Linear`, `Cubic`, `LogCubic`
- **Extrapolation**: Enabled via `True` (default)
- **ExtrapolationMethod**: `ContinuousForward`, `DiscreteForward`

## Default Curve Building (p.636)

Default curves are bootstrapped from CDS market instruments (par spreads or upfront prices) and recovery rates:

- **Type**: `SpreadCDS` (`MidPointCdsEngine`), `Price`, or `ConvSpreadCDS` (`IsdaCdsEngine`)
- **DiscountCurve**: Yield curve used to discount cash flows
- **RecoveryRate**: Assumed recovery rate (typically 40%)

## FX Curve Building (p.634)

FX curves are built based on Covered Interest Rate Parity:

- **FX Spot Curve**: Provides spot exchange rates
- **FX Forward Curve**: Built from FX swaps and forward points
- **Cross-Currency Basis Swaps**: Reflects the basis spread between two currencies

## Inflation Curve Building (p.635)

Inflation curves are built from inflation swaps and inflation-linked bonds:

- **CPI Curve**: For zero-coupon inflation
- **YY Curve**: For year-on-year inflation
- **Seasonality Adjustment**: Captures seasonal patterns in inflation indices

## Equity Curve Building (p.635)

Equity curves are constructed from equity spot prices and dividend yield information:

- **Equity Spot Curve**: Current spot and forward prices
- **Dividend Yield Curve**: Implied from option prices, dividend futures, and dividend swaps

## Commodity Curve Building (p.636)

Commodity curves are constructed from futures and swap prices:

- **Forward Price Curve**: Futures/forward prices across maturities
- **Seasonality Adjustment**: Captures seasonal patterns in energy, agriculture, and other commodities

## Volatility Structures (p.636-638)

Volatility surfaces are built from option market prices for each asset class:

| Asset Class | Model Options |
|-------------|---------------|
| **Interest Rates** | Black, SABR (Caps/Floors, Swaptions) |
| **FX** | Black, Vanna-Volga, SABR |
| **Inflation** | Black, SABR |
| **Equity** | Black, Local Volatility, Stochastic Volatility |
| **Commodity** | Black, other models |

## Related Concepts

- [[explorations/sources-userguide-json-162-177-yeild-curve]] — Detailed guide to yield curve configuration
- [[glossary#bond-valuation|Bond Valuation]] — Using curves in bond valuation
- [[summaries/products]] — Full product catalog
- [[summaries/userguide]] — ORE configuration and usage

## Practical Considerations

1. **Consistency**: Use consistent conventions across all curves within the same currency.
2. **Stability**: Configure appropriate bootstrap convergence tolerances.
3. **Validation**: Verify that the constructed curves accurately reprice the input market instruments.
4. **Liquidity**: Prioritize liquid market instruments as curve pillars.
