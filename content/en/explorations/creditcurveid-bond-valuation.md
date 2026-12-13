---
title: Credit Risk and Bond Valuation
query: "Please explain CreditCurveId. When valuing a fixed-rate bond, I left CreditCurveId blank—this seems to mean risk-free valuation. How can I include credit risk in the valuation?"
---

This answer was compiled by reviewing ORE's bond valuation methodology, curve building guide, and CreditCurve configuration.

---

# CreditCurveId and Bond Credit Risk Valuation

## What is CreditCurveId?

**CreditCurveId** is the **identifier of a credit/default curve** used in ORE to incorporate credit risk when valuing bond products.

### Core Concepts

| Concept | Description |
|---------|-------------|
| **CreditCurveId** | Unique ID of the credit curve (defined in `curveconfig.xml`) |
| **Credit Curve** | Term structure of the issuer's default probabilities (hazard rates) and recovery rate |
| **Credit Spread** | Additional yield required to compensate for credit risk |

## Blank CreditCurveId = Risk-Free Valuation

**Yes, that is correct.** Leaving `CreditCurveId` blank values the bond using only the **risk-free discount curve**, without reflecting credit risk.

### Valuation Comparison

| CreditCurveId | Valuation Method | Result |
|---------------|------------------|--------|
| **Blank (omitted)** | Uses only the risk-free discount curve | Price excluding credit risk |
| **Specified** | Risk-free curve + credit curve | Price including credit risk |

## How to Include Credit Risk in Valuation

There are three main approaches to incorporating credit risk when valuing a fixed-rate bond:

### Method 1: Specify CreditCurveId on the Bond Product

Specify `CreditCurveId` directly in the Bond XML definition:

```xml
<Trade id="BOND_001">
  <TradeType>Bond</TradeType>
  <Envelope>
    <Counterparty>CPTY_A</Counterparty>
    <NettingSetId>NS_1</NettingSetId>
  </Envelope>
  <BondData>
    <IssuerId>ISSUER_CORP_A</IssuerId>
    <CreditCurveId>Corp_A_Curve</CreditCurveId>  <!-- Specify credit curve -->
    <Settlement>Physical</Settlement>
    <Currency>USD</Currency>
    <Notional>1000000</Notional>
    <MaturityDate>2030-12-31</MaturityDate>
    <Coupons>
      <Coupon>
        <Rate>0.05</Rate>
        <Tenor>1Y</Tenor>
      </Coupon>
    </Coupons>
  </BondData>
</Trade>
```

### Method 2: Use a Yield Plus Default Curve Segment

Embed credit risk directly into the discount curve using the **Yield Plus Default** segment described in [[concepts/curve-building]].

#### curveconfig.xml Configuration

```xml
<CurveConfiguration>
  <Curve id="USD-CORP-DISC" currency="USD" type="Discount">
    <Segments>
      <!-- Reference curve + default curve -->
      <Segment type="YieldPlusDefault">
        <ReferenceCurve>USD-RFR-DISC</ReferenceCurve>  <!-- Risk-free reference curve -->
        <DefaultCurves>
          <DefaultCurve>
            <CurveId>Corp_A_Default</CurveId>         <!-- Default curve -->
            <Weight>1.0</Weight>
            <RecoveryRate>0.40</RecoveryRate>          <!-- 40% recovery rate -->
          </DefaultCurve>
        </DefaultCurves>
      </Segment>
    </Segments>
  </Curve>
</CurveConfiguration>
```

#### Formula

The discount factor is computed as:

$$P(0,t) = \prod_i S_i(t)^{(1-R_i)w_i}$$

where:
- $S_i(t)$: survival probability from default curve $i$
- $R_i$: recovery rate
- $w_i$: weight

### Method 3: Use a Bond Yield Shifted Curve

Build a curve that reflects credit spreads based on the YTM (Yield to Maturity) of liquid bonds:

```xml
<Segment type="BondYieldShifted">
  <ReferenceCurve>USD-RFR-DISC</ReferenceCurve>
  <Bonds>
    <Bond>
      <Name>US_CORP_A_2030</Name>
      <Price>98.5</Price>           <!-- Market price -->
      <YTM>0.0525</YTM>             <!-- YTM (including credit spread) -->
    </Bond>
  </Bonds>
</Segment>
```

## Building Credit Curves (Default Curves)

Credit curves are bootstrapped from CDS market data as described in [[concepts/curve-building]]:

### Credit Curve Configuration

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| **Type** | `SpreadCDS`, `Price`, `ConvSpreadCDS` | `SpreadCDS` |
| **DiscountCurve** | Yield curve used for discounting | Currency risk-free curve |
| **RecoveryRate** | Recovery rate | 40% (typical) |

```xml
<Curve id="Corp_A_Default" currency="USD" type="Credit">
  <Segments>
    <Segment type="SpreadCDS">
      <DiscountCurve>USD-RFR-DISC</DiscountCurve>
      <RecoveryRate>0.40</RecoveryRate>
      <Quotes>
        <Quote>
          <Tenor>1Y</Tenor>
          <ParSpread>0.0050</ParSpread>  <!-- 50bp CDS spread -->
        </Quote>
        <Quote>
          <Tenor>5Y</Tenor>
          <ParSpread>0.0080</ParSpread>  <!-- 80bp -->
        </Quote>
        <Quote>
          <Tenor>10Y</Tenor>
          <ParSpread>0.0120</ParSpread> <!-- 120bp -->
        </Quote>
      </Quotes>
    </Segment>
  </Segments>
</Curve>
```

## Comparison of Methods

| Method | Pros | Cons | When to Use |
|--------|------|------|-------------|
| **Direct CreditCurveId** | Allows applying credit risk individually per bond | Requires specifying an ID on each bond | Specific issuer bonds |
| **Yield Plus Default** | Embeds credit risk directly in the discount curve | More complex curve setup | Issuer groups / sectors |
| **Bond Yield Shifted** | Directly reflects market bond prices | Requires liquid bonds | When sufficient bond market data is available |

## Practical Considerations

### 1. Data Requirements
- **CDS Data**: CDS par spreads across tenors
- **Recovery Rate**: Typically 40%, adjusted according to market conditions
- **Issuer Metadata**: Credit rating, industry sector

### 2. Configuration File Overview

```
File Structure:
├── portfolio.xml          (Specifies CreditCurveId on the Trade)
├── curveconfig.xml        (Defines the credit curve)
└── todaysmarket.xml       (Maps market data and curves)
```

### 3. Verification Methods
To verify that credit risk is properly reflected:

1. **Compare Risk-Free vs. Credit-Adjusted Price**
2. **Spread Sensitivity Analysis**: Check CreditCurve sensitivities in `sensitivity.xml`
3. **Market Price Repricing**: Verify that the constructed curve reproduces observed market bond prices

## Summary

| Question | Answer |
|----------|--------|
| Blank CreditCurveId = risk-free? | **Yes**, credit risk is excluded |
| How to include credit risk | (1) Specify `CreditCurveId`, (2) `Yield Plus Default` curve, (3) `Bond Yield Shifted` curve |
| Recommended approach | Depends on data availability: (1) if CDS data is available, (3) if liquid bonds are available |

## Related Documents

- [[concepts/curve-building]] — Curve building methodology (`Yield Plus Default` section)
- [[explorations/bond-valuation-methods]] — Bond valuation methods
- [[summaries/products]] — Bond Products section (`CreditCurveId` details)
