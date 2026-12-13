---
title: VND Bond Market Data Requirements
query: "What market data is required to value a basic VND bond product?"
---

This answer was compiled by reviewing ORE's bond valuation methodology, curve building guide, and market data configuration.

> **Key Assumption — The VND curve is derived as FX-implied rather than bootstrapped directly.**
> Because the VND interest rate derivatives market is thin, it is difficult to reliably source OIS, swap, IBOR, or deposit rates from the market. Therefore, the baseline approach in this document is to **(1) first bootstrap a USD discount curve from the liquid USD market**, and **(2) imply the VND discount curve from USD/VND FX spot and forward quotes** (based on Covered Interest Rate Parity). All sections below build on this assumption.

---

# Market Data Required for VND Bond Valuation

To value VND (Vietnamese Dong) bond products in ORE, the following market data is required:

## 1. Yield Curves

### (Prerequisite) USD Discount Curve (Base Curve)
This is the **base currency curve** serving as the starting point for deriving the VND curve. Because the USD market is highly liquid, standard bootstrapping can be applied.

- **Purpose**: Used as the counter-currency discount curve (`DiscountCurve`) when deriving the FX-implied VND curve
- **Components (USD market instruments)**:
  - USD OIS rates (SOFR-based, recommended)
  - USD swap rates
  - USD deposit / futures rates (short end)

### VND Discount Curve (FX-Implied)
- **Purpose**: Provides zero rates / discount factors for discounting VND cash flows
- **Method**: Implies VND zero rates from the USD discount curve + USD/VND FX spot and forwards via **Covered Interest Rate Parity (CIP)**
  - Relationship: $F = S \cdot \dfrac{1 + r_{VND}\,t}{1 + r_{USD}\,t}$
  - Given the USD curve ($r_{USD}$), FX spot ($S$), and FX forwards ($F$), VND zero rates ($r_{VND}$) are backed out for each maturity
- **ORE Implementation**: Uses the **Cross Currency (`FX Forward`)** curve segment type
  - `DiscountCurve` = USD discount curve ID
  - `SpotRate` = USD/VND FX spot quote
  - `Quotes` = USD/VND FX forward point quotes

> **Note**: VND deposit, VNIBOR, VND swap, and VND OIS rates are **not used as direct bootstrapping inputs** due to market illiquidity. Only when sufficient liquid VND government bonds are available can `FittedBond` or `Bond Yield Shifted` (listed under alternative methods below) be used for secondary cross-checking.

### Index Curves
- **Purpose**: Provides rate projections for floating-rate indices
- **Primary Index**: VNIBOR (Vietnam Interbank Offered Rate)

> **Limitations of a VNIBOR Projection Curve**: Because there is virtually no VNIBOR swap market from which to bootstrap a curve, **building a separate projection curve is difficult.** In practice, teams either (a) reuse the VND discount curve directly as the projection curve, or (b) approximate it by applying a historical fixing average or fixed spread.

> **Registering VNIBOR**: Because VNIBOR is not in ORE's default allowable values list, it must be registered in the **Generic Index** format (`GENERIC-VNIBOR`) as explained in [[explorations/fixing-history-vnibor-allow-values]]. This is required for coupon fixings on floating-rate bonds.

### Curve Construction Methods (Segment Types)
The VND discount curve is built using **Cross Currency (`FX Forward`)** by default. Other segment types serve as secondary or alternative options:

| Segment Type | Description | VND Applicability |
|--------------|-------------|-------------------|
| **Cross Currency (FX Forward)** ★Default | Derives the curve from a USD curve + USD/VND spot/forwards | **Standard method for the VND discount curve** |
| **Zero Spread** | Spread over a reference curve | When adding a credit or country spread |
| **FittedBond** | Fits to liquid bond prices | When sufficient liquid VND government bonds exist (secondary validation) |
| **Bond Yield Shifted** | Reference curve shifted by bond YTM | When few liquid bonds exist (can be built with a single bond) |
| **Yield Plus Default** | Reference curve + default curve | When credit spreads are material |
| ~~Simple~~ | Bootstraps deposits, FRAs, swaps, OIS | **Not usable** due to lack of a liquid VND IR derivatives market |

## 2. Credit/Default Curves

### Default Curves
- **Purpose**: Captures issuer credit risk
- **Components**:
  - Hazard rate term structure
  - Recovery rate: typically 40%

### Credit Spreads
- Bootstrapped from CDS spreads or bond spreads
- Configured separately by issuer or credit rating

## 3. FX Curves

> **For VND, FX data is not merely auxiliary.** USD/VND FX spot and forward quotes are the **core inputs** for constructing the VND discount curve in [Section 1](#vnd-discount-curve-fx-implied). (They also serve the secondary purpose of FX conversion for foreign-currency-denominated bonds.)

### FX Spot and Forward Data
- **Purpose**: (a) Deriving the FX-implied VND discount curve, (b) FX conversion for bonds denominated in other currencies
- **Components**:
  - USD/VND spot exchange rate
  - USD/VND FX forward points (across maturities)
  - Cross-currency basis spreads (if needed — for USD/VND, direct basis quotes are typically hard to obtain, so spot/forwards are used as an approximation)

### Covered Interest Rate Parity (CIP) Basis
- The VND curve is derived to satisfy the theoretical CIP relationship between USD rates, VND rates, and FX spot/forwards:
- $F = S \cdot \dfrac{1 + r_{VND}\,t}{1 + r_{USD}\,t}$

## 4. Volatility Structures

### Interest Rate Volatility
- **Purpose**: Valuation of embedded options (callable/puttable features)
- **Components**:
  - Cap/Floor volatility (Black or SABR model)
  - Swaption volatility
  - Term structure and smile

### FX Volatility (for Multi-Currency Bonds)
- Volatility surface calibrated to FX option prices
- Vanna-Volga or SABR model

## 5. Fixing History (Market Data)

### Index Fixings
- **VNIBOR Fixings**: Register in `fixings.txt` as explained in [[explorations/fixing-history-vnibor-allow-values]]
```
20250203 GENERIC-VNIBOR 0.04500
20250204 GENERIC-VNIBOR 0.04550
```

### Other Required Fixings
- USD SOFR fixings (for the short end of the USD discount curve or RFR coupons)
- CPI fixings (for inflation-linked bonds)
- Fixings for VND money market/deposit instruments are not used due to the lack of a liquid market

## 6. Configuration Files

### curveconfig.xml
```xml
<CurveConfiguration>
  <!-- 1) USD base discount curve (bootstrapped from the liquid USD market) -->
  <Curve id="USD-DISC" currency="USD" type="Discount">
    <Segments>
      <!-- USD Deposit / SOFR OIS / USD Swap segments -->
    </Segments>
  </Curve>

  <!-- 2) VND discount curve: FX-implied from USD curve + USD/VND spot/forwards -->
  <Curve id="VND-DISC" currency="VND" type="Discount">
    <Segments>
      <Segment>
        <Type>FX Forward</Type>            <!-- Cross Currency segment -->
        <DiscountCurve>USD-DISC</DiscountCurve>   <!-- Counter-currency (USD) discount curve -->
        <SpotRate>FX/USD/VND/SPOT</SpotRate>      <!-- USD/VND spot FX quote -->
        <Quotes>
          <Quote>FX/FWD/USDVND/1M</Quote>
          <Quote>FX/FWD/USDVND/3M</Quote>
          <!-- ... forward points across maturities ... -->
        </Quotes>
      </Segment>
    </Segments>
  </Curve>

  <!-- 3) VNIBOR projection curve: reuses VND discount curve (or spread approximation) due to lack of swap market -->
  <Curve id="VND-VNIBOR" currency="VND" type="Index">
    <!-- Since no VNIBOR swap market exists, reference VND-DISC or approximate via Zero Spread -->
  </Curve>
</CurveConfiguration>
```

### todaysmarket.xml
```xml
<Market>
  <Fixings>
    <!-- GENERIC-VNIBOR fixing data points -->
  </Fixings>
  <Curves>
    <Curve>Yield/USD-DISC</Curve>     <!-- Base currency (required to imply VND curve) -->
    <Curve>Yield/VND-DISC</Curve>
    <Curve>Yield/VND-VNIBOR</Curve>
  </Curves>
</Market>
```

## 7. Bond-Specific Additional Data

### Security Reference Data
- Bond identifiers (ISIN, CUSIP, etc.)
- Issue date, maturity date
- Coupon type (fixed / floating / perpetual)
- Coupon schedule
- Issuance terms (call/put options, etc.)

### Market Price Data (for FittedBond Secondary Validation)
> Because the default method for building the VND discount curve is FX-implied, bond price data is **not required.** It is only used when sufficient liquid VND government bonds are available to cross-check the curve using `FittedBond` or `Bond Yield Shifted` segments.
- Liquid VND government bond prices (if needed)
- Bid-ask spreads across maturities

## Summary Table

| Data Type | Requirement | Description |
|-----------|-------------|-------------|
| **USD Discount Curve (Base)** | Required | Counter-currency discount curve for deriving VND curve; bootstrapped from USD OIS/swaps |
| **USD/VND FX Spot & Forwards** | Required | Core inputs for the FX-implied VND discount curve (CIP-based) |
| **VND Discount Curve** | Required | Derived from USD curve + FX spot/forwards; used to discount cash flows |
| **Index Curve (VNIBOR)** | Conditional | Floating-rate bonds; reuses/approximates `VND-DISC` due to lack of a VNIBOR swap market |
| **Credit Curve** | Recommended | Reflects issuer credit risk |
| **IR Volatility** | Conditional | For bonds with embedded options |
| **FX Volatility** | Conditional | For multi-currency option-embedded bonds |
| **Fixing Data** | Required | Historical `GENERIC-VNIBOR` fixings |
| **Bond Reference Data** | Required | Basic issuance and schedule terms |

## Related Documents

- [[explorations/bond-valuation-methods]] — Detailed bond valuation methods
- [[concepts/curve-building]] — Curve building methodology
- [[summaries/products]] — Bond Products section
- [[explorations/fixing-history-vnibor-allow-values]] — Registering VNIBOR as a Generic Index
