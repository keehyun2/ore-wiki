---
title: Scripted Trades
sources: [summaries/products.md]
brief: Defining custom-payoff products using ORE's scripted trade framework.
---

# Scripted Trades

ORE's scripted trade framework provides a flexible way to implement **custom payoffs** beyond standard built-in trade types. Using a dedicated scripting language, you can define complex and bespoke derivatives.

## Overview

Scripted trades are particularly useful for:
- Complex payoffs that cannot be expressed with standard product types
- Bespoke structured products
- Hybrid instruments combining multiple asset classes
- Path-dependent products

## General Structure (p.492-492)

Scripted trades use `ScriptedTradeData` as the trade payload container:

| Element | Description |
|---------|-------------|
| **ScriptedPayoffData** | Payoff script (`TradeType`, `ProductTag`, `Script`) |
| **NumberData** | Numeric variables |
| **IndexData** | Index variables |
| **CurrencyData** | Currency variables |
| **DayCounterData** | Day-count convention variables |
| **EventData** | Event variables |

### ScriptedPayoffData

```xml
<ScriptedTradeData>
  <ScriptedPayoffData>
    <TradeType>ScriptedTrade</TradeType>
    <ProductTag>MyCustomProduct</ProductTag>
    <Script>...</Script>
  </ScriptedPayoffData>
  <NumberData>...</NumberData>
  <IndexData>...</IndexData>
  <CurrencyData>...</CurrencyData>
  <DayCounterData>...</DayCounterData>
  <EventData>...</EventData>
</ScriptedTradeData>
```

## Data Types (p.493-500)

### Event

Defines event types and associated parameters.

| Element | Description |
|---------|-------------|
| **Type** | Event type (`Fixing`, `BarrierDetection`, `AverageObservation`, etc.) |
| **Dates** | Specific dates or date range |
| **Level** | Level for barrier or averaging events |
| **Barrier** | Barrier type |
| **Observation** | Observation type |
| **Condition** | Event trigger condition |

### Number

Defines numeric variables.

| Element | Description |
|---------|-------------|
| **Name** | Variable name |
| **Value** | Numeric value |
| **OptionalValue** | Optional value |

### Index

Defines index variables.

| Element | Description |
|---------|-------------|
| **Name** | Variable name |
| **Type** | Index type (`FX`, `IR`, `Equity`, `Inflation`, `Commodity`, `Credit`) |
| **IndexName** | Specific index name |

### Currency

Defines currency variables.

| Element | Description |
|---------|-------------|
| **Name** | Variable name |
| **CurrencyCode** | ISO currency code (e.g., `USD`, `EUR`) |

### Daycounter

Defines day-count convention variables.

| Element | Description |
|---------|-------------|
| **Name** | Variable name |
| **Daycounter** | Day-count convention (`A360`, `A365`, `ACT`, etc.) |

## Compact XML Format (p.498-500)

You can simplify the XML by declaring variables inline directly inside the script:

| Syntax | Description |
|--------|-------------|
| `#N(var_name)` | Declares variable name only |
| `#N(var_name,value)` | Declares variable name and value |
| `#I(index_type,index_name)` | Declares an index |
| `#C(currency_code)` | Declares a currency |

```xml
<!-- Standard format -->
<NumberData>
  <Number name="strike">
    <Value>100</Value>
  </Number>
</NumberData>

<!-- Compact format -->
<Script>#N(strike,100) * max(#I(Equity,Apple) - #C(USD), 0)</Script>
```

## Payoff Scripting Language (p.501-512)

### Operators

| Operator | Description |
|----------|-------------|
| `+`, `-`, `*`, `/`, `^` | Arithmetic operators |
| `==`, `!=`, `<`, `>`, `<=`, `>=` | Comparison operators |
| `and`, `or`, `!`, `?` | Logical operators |
| `let` | Assignment |

### Functions

**Mathematical Functions**:
- `abs`, `exp`, `log`, `pow`, `sqrt`, `normal`
- `max`, `min`, `sign`, `floor`, `ceil`, `round`

**Date/Time Functions**:
- `time`, `day`, `month`, `year`, `weekday`
- `daysbetween`, `isbusinessday`, `advance`

**Financial Functions**:
- `npv` — Net present value
- `cashflows` — Cash flows
- `performance` — Return / performance
- `payoff` — Payoff evaluation
- `discount` — Discount factor
- `forward` — Forward price
- `fwdBondYield` — Forward bond yield

**Volatility Functions**:
- `atmVolatility`, `capVolatility`, `swaptionVolatility`
- `fxVolatility`, `equityVolatility`, `commodityVolatility`
- `histvolatility`, `histpercentile`

**Option Pricing Functions**:
- `capFloorPrice`, `swaptionPrice`
- `fxOptionPrice`

**Other Functions**:
- `fixings` — Fixing data
- `histfixing`, `histvalue` — Historical data
- `prob` — Default probability
- `calibrate` — Model calibration
- `di`, `du`, `da`, `dp`, `dc` — Greek calculations

## Examples

### Simple Call Option

```xml
<ScriptedTradeData>
  <ScriptedPayoffData>
    <Script>#N(notional,1000000) * max(#I(Equity,SPX) - #N(strike,4000), 0)</Script>
  </ScriptedPayoffData>
</ScriptedTradeData>
```

### Barrier Option

```xml
<ScriptedTradeData>
  <ScriptedPayoffData>
    <Script>
      if(#I(Equity,SPX) > #N(barrier,4500),
         #N(payoff,100),
         0)
    </Script>
  </ScriptedPayoffData>
  <EventData>
    <Event name="barrierCheck">
      <Type>BarrierDetection</Type>
      <Dates>
        <StartDate>2024-01-01</StartDate>
        <EndDate>2024-12-31</EndDate>
      </Dates>
      <Level>#N(barrier,4500)</Level>
      <Barrier>DownIn</Barrier>
    </Event>
  </EventData>
</ScriptedTradeData>
```

### Asian Option

```xml
<ScriptedTradeData>
  <ScriptedPayoffData>
    <Script>
      #N(notional,1000000) * max(average(#I(Equity,SPX)) - #N(strike,4000), 0)
    </Script>
  </ScriptedPayoffData>
  <EventData>
    <Event name="averageObservation">
      <Type>AverageObservation</Type>
      <Dates>
        <StartDate>2024-01-01</StartDate>
      <EndDate>2024-12-31</EndDate>
      </Dates>
      <Frequency>Daily</Frequency>
    </Event>
  </EventData>
</ScriptedTradeData>
```

## Pricing Methods

Scripted trades support the following pricing methods:
- **Monte Carlo**: For complex path-dependent instruments
- **Finite Difference**: PDE-based numerical methods
- **Analytical**: Closed-form solutions for simple payoffs

## Settlement Currency

Scripted trades require an explicit settlement currency (p.500-500):

1. **Specify via FX Index**: Convert currencies using an FX index
2. **Use a Currency Variable**: Using the `#C(currency_code)` syntax
3. **Specify Inline in Expressions**: Using currency conversion functions

## Supported Scripted Products

ORE supports the following script-based products (p.358-363):

| Product | Description |
|---------|-------------|
| **Generic Scripted Products** | Fully customized payoffs |
| **Flexi Swap** | Swaps with flexible notional schedules |
| **Balance Guaranteed Swap** | Balance-guaranteed swaps |

## Related Concepts

- [[summaries/products]] — Full product catalog and scripted products section
- [[concepts/pricing-models]] — Pricing models and numerical methods
- [[concepts/trade-components]] — Core trade building blocks

## Best Practices

1. **Simplicity**: Break complex payoff logic into intermediate variables.
2. **Testing**: Validate simple cases first before adding complexity.
3. **Documentation**: Add comments to explain non-trivial script logic.
4. **Performance**: Minimize redundant calculations inside the script.
5. **Verification**: Validate results using scenario analysis.
