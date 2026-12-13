---
title: Fixed vs. Floating-Rate Government Bond Curves
query: "For risk-free valuation of a floating-rate government bond, we need an index forward curve in addition to the discount curve, right? Whereas for risk-free valuation of a fixed-rate government bond, only the discount curve is needed."
---

This answer was compiled by reviewing ORE's curve building guide, bond valuation methodology, and Floating Leg configuration.

---

# Fixed-Rate vs. Floating-Rate Government Bond Valuation: Required Curves

**Yes, that is exact.** Your understanding is completely correct.

## Key Summary

| Bond Type | Curves Required for Risk-Free Valuation |
|-----------|-----------------------------------------|
| **Fixed-Rate Government Bond** | **Discount Curve only** |
| **Floating-Rate Government Bond** | **Discount Curve + Index Forward (Projection) Curve** |

## Detailed Explanation

### Fixed-Rate Bond

**Required curves**: 1 Discount Curve

For a fixed-rate bond, all future coupon payments are **known and fixed** in advance:

$$P = \sum_{t=1}^{T} \frac{C}{(1+r_t)^t} + \frac{F}{(1+r_T)^T}$$

where:
- $C$: fixed coupon (known)
- $F$: face value / principal (known)
- $r_t$: discount rate (supplied by the discount curve)

**Result**: The discount curve alone is sufficient to discount all cash flows.

### Floating-Rate Bond

**Required curves**: Discount Curve + Index Projection Curve (2 curves)

For a floating-rate bond, future coupon payments are **not yet fixed** and depend on a reference index:

$$P = \sum_{t=1}^{T} \frac{C_t(\text{Index}_t)}{(1+r_t)^t} + \frac{F}{(1+r_T)^T}$$

where:
- $C_t(\text{Index}_t)$: coupon = index + spread (unknown in advance)
- $\text{Index}_t$: future index fixing (must be supplied by a projection curve)
- $r_t$: discount rate (supplied by the discount curve)

**Result**: An additional **Index Projection (Forward) Curve** is required to project future coupons.

## ORE Configuration

### Setup in curveconfig.xml

#### 1. For a Fixed-Rate Bond (Discount Curve Only)

```xml
<CurveConfiguration>
  <!-- Only the discount curve is needed -->
  <Curve id="KRW-DISC" currency="KRW" type="Discount">
    <Segments>
      <Segment type="Simple">
        <PillarChoice>Deposit</PillarChoice>
        <Quotes>
          <Quote>
            <Tenor>1Y</Tenor>
            <Rate>0.035</Rate>
          </Quote>
          <Quote>
            <Tenor>5Y</Tenor>
            <Rate>0.036</Rate>
          </Quote>
          <Quote>
            <Tenor>10Y</Tenor>
            <Rate>0.037</Rate>
          </Quote>
        </Quotes>
      </Segment>
    </Segments>
  </Curve>
</CurveConfiguration>
```

#### 2. For a Floating-Rate Bond (Discount Curve + Index Curve)

```xml
<CurveConfiguration>
  <!-- 1) Discount curve (for discounting cash flows) -->
  <Curve id="KRW-DISC" currency="KRW" type="Discount">
    <Segments>
      <Segment type="Simple">
        <PillarChoice>Deposit</PillarChoice>
        <Quotes>
          <Quote>
            <Tenor>1Y</Tenor>
            <Rate>0.035</Rate>
          </Quote>
          <Quote>
            <Tenor>5Y</Tenor>
            <Rate>0.036</Rate>
          </Quote>
          <Quote>
            <Tenor>10Y</Tenor>
            <Rate>0.037</Rate>
          </Quote>
        </Quotes>
      </Segment>
    </Segments>
  </Curve>

  <!-- 2) Index projection curve (for projecting future coupons) -->
  <Curve id="KRW-CD91" currency="KRW" type="Index">
    <Segments>
      <Segment type="Simple">
        <PillarChoice>Deposit</PillarChoice>
        <ProjectionCurve>KRW-DISC</ProjectionCurve> <!-- Reference to discount curve -->
        <Quotes>
          <Quote>
            <Tenor>3M</Tenor>
            <Rate>0.034</Rate>
          </Quote>
          <Quote>
            <Tenor>6M</Tenor>
            <Rate>0.035</Rate>
          </Quote>
          <Quote>
            <Tenor>1Y</Tenor>
            <Rate>0.036</Rate>
          </Quote>
        </Quotes>
      </Segment>
    </Segments>
  </Curve>
</CurveConfiguration>
```

## Why Are Two Curves Needed?

### Theoretical Background

Valuing a floating-rate bond requires two distinct term structures:

| Curve | Role | Provides |
|-------|------|----------|
| **Discount Curve** | Time-value discounting | Discount factors $P(0,t)$ at each payment date |
| **Index Projection Curve** | Projecting future rates | Forward rates $f(0,t_1,t_2)$ for each accrual period |

### Example: KRW CD91-Linked Floating-Rate Government Bond

```
Maturity: 3Y, quarterly reset
Coupon = CD91 + 10bp spread
```

**Calculations required during valuation:**

1. **Expected CD91 reset rate in 1 year**: Look up $F_{CD91}(1Y, 1Y+3M)$ from the index projection curve
2. **Coupon calculation**: $Coupon = F_{CD91} + 0.0010$
3. **Cash flow discounting**: Discount using $P(0, 1Y+3M)$ from the discount curve

## Terminology Summary

| Term | Meaning | ORE Terminology |
|------|---------|-----------------|
| Index Forward Curve | Curve used to project future index rates | **Projection Curve** or **Index Curve** |
| Discount Curve | Curve used to discount cash flows | **Discount Curve** |
| Yield Curve | General interest rate term structure | **Yield Curve** (typically used as the discount curve) |

## Practical Tips

### 1. Relationship Between Curves
```xml
<Segment type="Simple">
  <ProjectionCurve>KRW-DISC</ProjectionCurve>  <!-- References discount curve -->
</Segment>
```

An index projection curve is typically bootstrapped by referencing the discount curve.

### 2. ProjectionCurve Parameter by Segment Type

As explained in [[concepts/curve-building]]:

| Segment | Uses `ProjectionCurve` |
|---------|------------------------|
| **Simple** | ✅ Yes (for IBOR index projection) |
| **Tenor Basis** | ✅ Yes (for Receive/Pay legs respectively) |
| **FittedBond** | ✅ Yes (`IborIndexCurves`) |
| **Direct** | ❌ No |
| **Zero Spread** | ❌ No |

### 3. Definition in todaysmarket.xml

```xml
<Market>
  <Curves>
    <Curve>Yield/KRW-DISC</Curve>        <!-- Discount curve -->
    <IndexCurve>KRW-CD91/KRW-CD91</IndexCurve>  <!-- Index curve -->
  </Curves>
</Market>
```

## Summary

| Question | Answer |
|----------|--------|
| Risk-free valuation of fixed-rate government bonds | **Discount curve only** ✅ |
| Risk-free valuation of floating-rate government bonds | **Discount curve + Index projection curve** ✅ |
| Role of the index projection curve | Calculate future floating coupons (provides forward rates) |
| Role of the discount curve | Discount all cash flows for the time value of money |

## Related Documents

- [[concepts/curve-building]] — Curve building methodology (`Simple` segment, `ProjectionCurve`)
- [[explorations/bond-valuation-methods]] — Bond valuation methods
- [[summaries/products]] — Floating Leg Data section (pages 385-392)
