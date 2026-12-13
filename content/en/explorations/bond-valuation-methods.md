---
title: Bond Valuation Methods
query: "Please explain how Bond products are valued."
---

This answer was compiled by reviewing the Bond Derivatives and Cash Products sections of the ORE Product Catalogue as well as the Yield Curves configuration methodology.

---

# Bond Valuation Methods (ORE)

In ORE, Bond valuation is fundamentally based on **Discounted Cash Flow (DCF)** analysis, combining curve building with appropriate pricing models tailored to each product type.

## Core Valuation Principle: Discounted Cash Flow (DCF)

### Yield Curve-Based Pricing
The baseline price of a bond is calculated by discounting future cash flows (coupon payments + principal redemption) using discount rates:

```
Price = Σ(Cash Flow / Discount Factor)
```

The required **Discount Factors** are derived from the yield curves constructed via `curveconfig.xml`, as described in [[explorations/sources-userguide-json-162-177-yeild-curve]].

## Yield Curve Construction Methods

### 1. Basic Structure of Yield Curves (p.162-163)

In `curveconfig.xml`, a yield curve consists of the following elements:

| Element | Description |
|---------|-------------|
| **CurveId** | Unique identifier for the curve |
| **Currency** | Currency of the curve |
| **DiscountCurve** | Reference to the curve used for discounting |
| **Segments** | Segments that make up the curve |
| **InterpolationVariable** | Interpolation variable: `Discount`, `Zero`, `Forward` |
| **InterpolationMethod** | Interpolation method: `LogLinear`, etc. |

### 2. Bond-Specific Curve Segments

#### FittedBond Segment (p.170-172)
- Constructs a curve by **fitting to liquid bond prices**
- `IborIndexCurves`: Maps the Ibor indices required by the bonds to their projection curves
- `ExtrapolateFlat`: Applies flat extrapolation before the first and after the last bond maturity
- Interpolation methods: `NelsonSiegel`, `Svensson`, `ExponentialSplines`

#### Bond Yield Shifted Segment (p.172-173)
- **Curve adjusted based on bond yields**
- `ReferenceCurve`: Base curve used for spread calculation
- Adjusts the reference curve by the average spread between each bond's YTM and the reference curve at the bond's duration
- Useful when few liquid bonds are available (can be constructed with even a single liquid bond)

#### Yield Plus Default Segment (p.173-174)
- Builds an all-in discount curve from a **reference curve + default curves**
- Requires `ReferenceCurve`, `DefaultCurves`, and `Weights`
- Combines curves at the instantaneous forward rate level
- Resulting discount factor: $P(0,t) = \prod_i S_i(t)^{(1-R_i)w_i}$

## Valuation Methods by Bond Product Type

### 1. Standard Bond and Bond Position (p.284, p.608-624)
- **Standard bond valuation**: Discounted cash flow analysis using a yield curve and credit spread
- Supports various coupon types (fixed, floating, perpetual, etc.)
- See the Bond Products section in [[summaries/products]]

### 2. Forward Bond (p.284)
- **Forward bond valuation**: Uses forward pricing methodology
- Accounts for the future delivery date and forward price

### 3. Bond Option (p.284)
- Uses the **Black model or Hull-White model**
- Model selection depends on the option type and underlying asset characteristics
- Values embedded option features of callable/puttable bonds

### 4. Bond Total Return Swap (TRS) (p.284)
- Valued based on **bond price + funding cost**
- Exchanges the total return of a bond against a floating-rate funding leg

### 5. Convertible Bond (p.284, p.608-624)
- Complex model **combining equity and credit characteristics**
- Uses Finite Difference or Monte Carlo methods
- Values the embedded conversion option

### 6. Callable Bond (p.284, p.608-624)
- Uses an **Option-Adjusted Spread (OAS) model**
- Interest rate tree-based valuation
- Captures the issuer's right to redeem the bond early

## Product Characteristics and Valuation Considerations

| Product Type | Key Valuation Inputs | Reference |
|--------------|----------------------|-----------|
| **Bond** | Yield curve, credit spread, coupon schedule | [[summaries/products]] p.100-156 |
| **Bond Forward** | Forward price, delivery date, discount curve | [[summaries/products]] p.284 |
| **Bond Option** | Volatility, interest rate model (Black/Hull-White) | [[summaries/products]] p.284 |
| **Convertible Bond** | Equity price, conversion ratio, credit risk | [[summaries/products]] p.284 |
| **Callable Bond** | Call option right, OAS, interest rate tree | [[summaries/products]] p.284 |
| **Bond TRS** | Bond performance, funding cost | [[summaries/products]] p.284 |
| **Bond Repo** | Collateral, haircut, repo rate | [[summaries/products]] p.284 |

## Core of Curve Construction: Bootstrapping Methodology

### Bootstrapping Process
1. Infer zero rates from the prices of market instruments (deposits, FRAs, futures, swaps)
2. Build the curve using market quotes across maturities
3. Connect pillars using interpolation
4. Extend the curve beyond the last pillar using extrapolation

### Interpolation Variable Selection
- **Discount** (default): Interpolates discount factors directly
- **Zero**: Interpolates zero rates
- **Forward**: Interpolates forward rates

### Interpolation Methods
- **LogLinear** (default): Linear interpolation of the log of discount factors
- **Linear**: Linear interpolation
- **Cubic**: Cubic interpolation

## Practical Considerations

1. **Incorporating Credit Risk**: Reflect credit spreads via default curves and recovery rates
2. **Liquidity Adjustment**: Capture market liquidity by fitting to liquid bond prices
3. **Curve Smoothing**: Use parametric curve models such as Nelson-Siegel or Svensson
4. **Schedule Generation**: Apply the appropriate market conventions for each currency and product

## References

- [[summaries/products]] — Bond Products section (p.100-156) and Bond Derivatives pricing (p.598-605)
- [[summaries/products]] — Cash Products pricing (p.608-624)
- [[explorations/sources-userguide-json-162-177-yeild-curve]] — Detailed yield curve configuration
- [[summaries/userguide]] — General ORE usage and configuration reference
