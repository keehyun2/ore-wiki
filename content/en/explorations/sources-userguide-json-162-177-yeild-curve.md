---
title: Yield Curve Configuration Summary
query: "Please summarize the yield curve sections on pages 162-177 of sources/userguide.json."
---

## Summary of Yield Curves (`curveconfig.xml`, Pages 162–177)

`curveconfig.xml` is the single configuration file in ORE used to define the various term structures required for portfolio pricing. In addition to **Yield Curves**, it defines default curves, inflation curves, equity forward price curves, and various volatility structures. (p.162)

### 5.7.1 Yield Curves — Top-Level XML Elements

Each `YieldCurve` node consists of the following top-level elements (p.162):

| Element | Description |
|---------|-------------|
| **CurveId** | Unique identifier for the yield curve |
| **CurveDescription** | Description of the curve (optional) |
| **Currency** | Currency of the curve |
| **DiscountCurve** | `CurveId` of the curve used for discounting during bootstrapping; if left blank, the curve discounts itself |
| **Segments** | Child node containing the segments that construct the curve |
| **InterpolationVariable** (optional) | Variable to interpolate: `Discount` (default), `Zero`, or `Forward` (p.164, Table 17) |
| **InterpolationMethod** (optional) | Interpolation method: `LogLinear` (default), etc. (see Table 18) |
| **MixedInterpolationCutoff** (optional) | Number of intervals using the first method in mixed interpolation; default is 1 |
| **YieldCurveDayCounter** (optional) | Internal day count convention; default is `A365` |
| **Tolerance** (optional) | Root-finding tolerance for bootstrapping; default is 1.0×10⁻¹². Using `BootstrapConfig.Accuracy` is recommended |
| **Extrapolation** (optional) | Enable/disable extrapolation (`True`/`False`); default is `True` |
| **ExtrapolationMethod** (optional) | Extrapolation method: `ContinuousForward` (constant instantaneous forward rate beyond the last pillar) or `DiscreteForward` (p.163) |
| **ExcludeT0FromInterpolation** (optional) | Excludes $t_0$ from interpolation. When set to `True`, interpolation is performed only across market pillar dates; default is `False` (p.164) |
| **BootstrapConfig** (optional) | Detailed settings for iterative bootstrapping (Section 5.7.20) |

### Segments Node — Segment Types

The `Segments` node defines the zero rates, discount factors, or market instruments that build the yield curve, supporting the following segment types:

#### 1. **Direct Segment** (p.165)
- **Type**: `Zero` or `Discount`
- Directly specifies zero rates or discount factors; no bootstrapping required
- `Quotes` references quotes from `market.txt` and supports wildcards (`*`)
- `Conventions` references a node ID in `conventions.xml`

#### 2. **Simple Segment** (p.165-166)
- **Type**: `Deposit`, `FRA`, `Future`, `OIS`, `Swap`, `BMA Basis Swap`
- Holds quotes for market instruments (deposits, FRAs, futures, OIS, swaps) and bootstraps a discount curve
- **ProjectionCurve** (optional): Curve ID used for floating-rate projection; defaults to the curve itself if omitted
- **PillarChoice**: `MaturityDate`, `LastRelevantDate` (default), `NoPillar`, `StartDate`, etc.
- **DuplicatePillarPolicy**: Policy for handling duplicate pillar dates (`KeepLast` (default), `KeepFirst`, `KeepAll`, `ThrowError`)
- **Priority** (integer): Segment priority; lower values indicate higher priority; default is 0
- **MinDistance**: Minimum separation in days between segments (default is 1)

#### 3. **Average OIS Segment** (p.167)
- **Type**: `Average OIS`
- Holds quotes for Average OIS swaps
- Each quote is a **CompositeQuote** consisting of a `RateQuote` (vanilla IRS) + `SpreadQuote` (OIS–LIBOR basis spread)

#### 4. **Tenor Basis Segment** (p.167-168)
- **Type**: `Tenor Basis Swap` or `Tenor Basis Two Swaps`
- Holds quotes for tenor basis swaps
- **ProjectionCurveReceive** (projection for the shorter-tenor receive leg) + **ProjectionCurvePay** (projection for the pay leg); at least one is required

#### 5. **Cross Currency Segment** (p.168-170)
- **Type**: `FX Forward`, `Cross Currency Basis Swap`, `Cross Currency Fix Float Swap`
- Holds quotes for FX forwards or cross-currency basis swaps
- **DiscountCurve**: Curve ID used for discounting the counter currency
- **SpotRate**: FX spot rate quote ID
- For cross-currency basis swaps, **ProjectionCurveDomestic** and **ProjectionCurveForeign** may optionally be added

#### 6. **Zero Spread Segment** (p.170)
- **Type**: `Zero Spread`
- Expresses a curve as a **spread** over a reference yield curve
- **ReferenceCurve**: Reference curve ID
- Quote format example: `ZERO/YIELD_SPREAD/EUR/BANK_EUR_LEND/A365/2Y`

#### 7. **Fitted Bond Segment** (p.170-172)
- **Type**: `FittedBond`
- Builds a curve by **fitting to liquid bond prices**
- **IborIndexCurves**: Maps Ibor indices required by the bonds to their projection curves
- **ExtrapolateFlat**: Applies flat extrapolation before the first and after the last bond maturity
- Supports `NelsonSiegel`, `Svensson`, and `ExponentialSplines` as **InterpolationMethod**
- `BootstrapConfig` supports configuring `Accuracy`, `GlobalAccuracy`, `DontThrow`, and `MaxAttempts` (p.171)

#### 8. **Bond Yield Shifted Segment** (p.172-173)
- **Type**: `Bond Yield Shifted`
- **Curve shifted based on bond yields**
- **ReferenceCurve**: Base curve used for spread calculation
- Shifts the reference curve by the average spread between each bond's YTM and the reference curve at the bond's duration; useful when few liquid bonds are available
- Can be constructed with even a single liquid bond (more stable than Nelson-Siegel fitting)

#### 9. **Yield Plus Default Segment** (p.173-174)
- **Type**: `Yield Plus Default`
- Builds an all-in discount curve from a **reference curve + (weighted) default curves**
- Requires **ReferenceCurve**, a list of **DefaultCurves**, and **Weights**
- Combines curves at the instantaneous forward rate level
- Resulting discount factor: $P(0,t) = \prod_i S_i(t)^{(1-R_i)w_i}$ (p.174)

#### 10. **Weighted Average Segment** (p.174-175)
- **Type**: `Weighted Average`
- Builds a new curve as a **weighted average of the instantaneous forward rates** of two reference curves
- Useful for constructing non-standard Ibor projection curves (e.g., projecting 2M from 1M and 3M curves)
- Discount factor: $P(0,t) = P_1(0,t)^{w_1} \cdot P_2(0,t)^{w_2}$

#### 11. **Ibor Fallback Segment** (p.175)
- **Type**: `Ibor Fallback`
- Builds an Ibor index projection curve from **RFR (risk-free rate) + spread**
- Specifies **RfrCurve**, **RfrIndex**, and **Spread**; if `Spread` is omitted, it is read from the ibor fallback configuration

#### 12. **Discount Ratio Segment** (p.176-177)
- **Type**: `Discount Ratio`
- Computes discount factors from three input curves (base, numerator, denominator):
  $P(0,t) = P_b(0,t) \cdot P_n(0,t) / P_d(0,t)$
- Primary use case: constructing **"CCY1-IN-CCY2" discount curves** (discounting cash flows denominated in `CCY1` and collateralized in `CCY2`)
- Configured with **BaseCurve** = `CCY2-IN-CCY2`, **NumeratorCurve** = `CCY1-IN-BASE`, and **DenominatorCurve** = `CCY2-IN-BASE` (p.176-177)

### 5.7.2 Default Curves from CDS (p.177)

Default curves are bootstrapped from CDS market instruments (par spreads or upfront prices) and recovery rate quotes. Key elements:
- **Type**: `SpreadCDS` (uses `MidPointCdsEngine`), `Price`, or `ConvSpreadCDS` (uses `IsdaCdsEngine`)
- **DiscountCurve**: Reference to the yield curve used for discounting cash flows during bootstrapping (format: `Yield/Currency/curve_name`)
